"""Assemble the editable georeferenced review world in Blender 4.3+."""
import argparse
from collections import Counter
import json
from math import cos, radians, sin, sqrt
from pathlib import Path
import sys

import bpy
import numpy as np
from mathutils import Quaternion, Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent / "Environment"))
import common as art
import vegetation as plants

SRC = ROOT / "Assets/Source"
ENV = SRC / "Environment"
WORLD = ROOT / "Saved/CompleteWorld"
DELIVERY = ROOT / "Geo/CompleteWorld"
DEPOT_IMAGES = {p.name: p for p in (SRC / "Materials").glob("*.png")}
DEPOT_IMAGES.update({p.name: p for p in (ENV / "Materials").glob("*.png")})
SCENE = None

TITLE = "Strančice 1:1"
BUILDING_FINISH = ("LimeWhite", "StationWhite", "QuoinLight", "Concrete",
                   "SchoolClad", "SokolGrey", "LimeWhite", "StationWhite")
ROOF_FINISH = ("RoofRed", "RoofGrey", "RoofRed", "MetalGrey",
               "RoofRed", "RoofGrey", "RoofRed", "RoofRed")



def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def collection(name, parent=None):
    value = bpy.data.collections.new(name)
    (parent or SCENE.collection).children.link(value)
    return value


def mesh(name, vertices, faces, target, material=None, *, smooth=False, uv_size=None):
    data = bpy.data.meshes.new(name)
    data.from_pydata(vertices, [], faces)
    data.update()
    obj = bpy.data.objects.new(name, data)
    target.objects.link(obj)
    if material:
        data.materials.append(material)
    if smooth:
        data.polygons.foreach_set("use_smooth", np.ones(len(data.polygons), dtype=np.bool_))
    if uv_size:
        indices = np.empty(len(data.loops), dtype=np.int32)
        data.loops.foreach_get("vertex_index", indices)
        uv = np.asarray(vertices, dtype=np.float32)[indices, :2] / uv_size
        data.uv_layers.new(name="Meters").data.foreach_set("uv", uv.ravel())
    return obj


def ue_cm(value):
    return Vector((value[0] / 100, -value[1] / 100, value[2] / 100))


def b(x, y, z):
    return Vector((x, -y, z))


def restore_image_paths(path, new_images):
    for image in new_images:
        if image.source != "FILE" or image.packed_file:
            continue
        name = Path(bpy.path.abspath(image.filepath)).name
        stable = DEPOT_IMAGES.get(name)
        if stable is None and image.filepath.startswith("//"):
            stable = (path.parent / image.filepath[2:]).resolve()
        elif stable is None:
            stable = Path(image.filepath)
        image.filepath = str(stable)
        if stable.is_file():
            image.reload()


def append_asset(path, target, translation=(0, 0, 0), yaw=0, group=None, include_rig=False):
    before = set(bpy.data.images)
    with bpy.data.libraries.load(str(path), link=False) as (source, data):
        if group is None:
            data.objects = [name for name in source.objects if "collision" not in name.lower()]
        else:
            if group not in source.collections:
                raise ValueError(f"{path}: missing collection {group}")
            data.collections = [group]
    if group:
        imported = data.collections[0]
        objs = list(imported.all_objects)
    else:
        objs = [obj for obj in data.objects if obj is not None]
    restore_image_paths(path, set(bpy.data.images) - before)
    chosen = [obj for obj in objs if obj.type in ({"MESH", "FONT", "ARMATURE", "EMPTY"} if include_rig else
                                                  {"MESH", "FONT"})]
    if not chosen:
        raise ValueError(f"No editable geometry in {path}")
    rotation = Quaternion((0, 0, 1), yaw)
    for obj in chosen:
        target.objects.link(obj)
        if obj.parent is None:
            obj.location = rotation @ obj.location + Vector(translation)
            obj.rotation_euler.z += yaw
    if group:
        bpy.data.collections.remove(imported)
    return chosen


class Terrain:
    def __init__(self, path):
        with np.load(path) as arrays:
            self.x, self.y, self.z = arrays["x"], arrays["y"], arrays["z"]

    def surface(self, ground):
        with np.load(ground) as arrays:
            palette = arrays["colors"]
        paint = bpy.data.materials.new("DMR · prach, pole a zeleň")
        paint.diffuse_color = (.18, .235, .075, 1)
        paint.use_nodes = True
        nodes, links = paint.node_tree.nodes, paint.node_tree.links
        bs = nodes.get("Principled BSDF")
        bs.inputs["Roughness"].default_value = .94
        attr = nodes.new("ShaderNodeVertexColor")
        attr.layer_name = "Landcover"
        coords = nodes.new("ShaderNodeTexCoord")
        noise = nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 1.65
        noise.inputs["Detail"].default_value = 4
        links.new(coords.outputs["Object"], noise.inputs["Vector"])
        tint = nodes.new("ShaderNodeValToRGB")
        tint.color_ramp.elements[0].position = .12
        tint.color_ramp.elements[0].color = (.54, .58, .54, 1)
        tint.color_ramp.elements[1].position = .91
        tint.color_ramp.elements[1].color = (1.21, 1.12, .98, 1)
        links.new(noise.outputs["Fac"], tint.inputs[0])
        color = nodes.new("ShaderNodeMixRGB")
        color.blend_type = "MULTIPLY"
        color.inputs[0].default_value = 1
        links.new(attr.outputs["Color"], color.inputs[1])
        links.new(tint.outputs["Color"], color.inputs[2])
        links.new(color.outputs["Color"], bs.inputs["Base Color"])
        bump = nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = .28
        bump.inputs["Distance"].default_value = .04
        links.new(noise.outputs["Fac"], bump.inputs["Height"])
        links.new(bump.outputs["Normal"], bs.inputs["Normal"])
        dz_s, dz_e = np.gradient(self.z, self.y, self.x)
        normal_vectors = np.stack((-dz_e, dz_s, np.ones_like(self.z)), axis=-1)
        normal_vectors /= np.linalg.norm(normal_vectors, axis=-1)[..., None]
        target = collection("01 · Terén DMR")
        for j0, j1 in self.ranges(self.y, (793, 1293)):
            for i0, i1 in self.ranges(self.x, (653, 1153)):
                x, y = np.meshgrid(self.x[i0:i1 + 1], -self.y[j0:j1 + 1])
                z = self.z[j0:j1 + 1, i0:i1 + 1]
                width = x.shape[1]
                faces = []
                for j in range(len(x) - 1):
                    for i in range(width - 1):
                        a = j * width + i
                        faces.extend(((a, a + width + 1, a + 1), (a, a + width, a + width + 1)))
                name = f"DMR_{i0:03d}_{j0:03d}"
                coords = np.stack((x, y, z), axis=-1).reshape(-1, 3)
                obj = mesh(name, coords, faces, target, paint, smooth=True)
                obj.data.normals_split_custom_set_from_vertices(
                    normal_vectors[j0:j1 + 1, i0:i1 + 1].reshape(-1, 3))
                color_layer = obj.data.color_attributes.new(name="Landcover", type="BYTE_COLOR", domain="POINT")
                rgba = np.ones((*z.shape, 4), dtype=np.float32)
                rgba[:, :, :3] = palette[j0:j1 + 1, i0:i1 + 1]
                color_layer.data.foreach_set("color", rgba.ravel())
                obj["source"] = "ČÚZK DMR 5G / DMP 1G + OSM landcover"
                obj["area"] = "detail" if (653 <= x[0, 0] < 1153 and 793 <= -y[0, 0] < 1293) else "wide"

    @staticmethod
    def ranges(axis, cuts):
        stops = [0, *(int(axis.searchsorted(v)) for v in cuts), len(axis) - 1]
        return [(i, min(i + 128, end)) for start, end in zip(stops, stops[1:])
                for i in range(start, end, 128)]

    def at(self, x, y):
        return float(self.sample(x, y))

    def sample(self, x, y):
        i = np.clip(self.x.searchsorted(x, side="right") - 1, 0, len(self.x) - 2)
        j = np.clip(self.y.searchsorted(y, side="right") - 1, 0, len(self.y) - 2)
        u = (x - self.x[i]) / (self.x[i + 1] - self.x[i])
        v = (y - self.y[j]) / (self.y[j + 1] - self.y[j])
        nw = self.z[j, i]
        ne, sw, se = self.z[j, i + 1], self.z[j + 1, i], self.z[j + 1, i + 1]
        return np.where(u >= v, nw + u * (ne - nw) + v * (se - ne),
                        nw + v * (sw - nw) + u * (se - sw))


def fit_road(ground, xyz, vertices, faces, kind):
    """Lift only road triangles that intersect the evaluated visual terrain."""
    if kind not in {"Asphalt", "Setts", "Walk", "Square", "Track", "Ballast"}:
        return vertices, faces, 0
    values = np.asarray(vertices, dtype=np.float64)
    values[:, 2] = np.maximum(values[:, 2], ground.sample(values[:, 0] + xyz.x, -values[:, 1] - xyz.y) + .049)
    vertices = values.tolist()
    repairs = 0
    for _ in range(5):
        triangles = np.asarray(faces, dtype=np.int32)
        centres = np.asarray(vertices, dtype=np.float64)[triangles].mean(axis=1)
        actual = ground.sample(centres[:, 0] + xyz.x, -centres[:, 1] - xyz.y)
        steep = np.nonzero(actual > centres[:, 2] - .027)[0]
        if not len(steep):
            break
        repairs += len(steep)
        for i in steep:
            face = faces[i]
            x, y, _ = centres[i]
            new_index = len(vertices)
            vertices.append((x, y, actual[i] + .105))
            faces[i] = [face[0], face[1], new_index]
            faces.extend(([face[1], face[2], new_index], [face[2], face[0], new_index]))
    values = np.asarray(vertices, dtype=np.float64)
    triangles = np.asarray(faces, dtype=np.int32)
    centres = values[triangles].mean(axis=1)
    actual = ground.sample(centres[:, 0] + xyz.x, -centres[:, 1] - xyz.y)
    clearance = np.maximum(0, actual + .033 - centres[:, 2])
    lifts = np.zeros(len(values))
    np.maximum.at(lifts, triangles.ravel(), np.repeat(clearance, 3))
    values[:, 2] += lifts
    return values.tolist(), faces, repairs



def road_edges(name, target, obj, ground, vertices, faces, xyz, kind):
    """Continue exposed paved edges down to terrain so overlays read as solid construction."""
    if kind not in {"Asphalt", "Setts", "Walk", "Square"}:
        return
    triangles = np.asarray(faces, dtype=np.int32)
    edges = np.concatenate((triangles[:, [0, 1]], triangles[:, [1, 2]], triangles[:, [2, 0]]))
    _, keys, counts = np.unique(np.sort(edges, axis=1), return_index=True, return_counts=True, axis=0)
    border = edges[keys[counts == 1]]
    if not len(border):
        return
    top = np.asarray(vertices, dtype=np.float64)[border]
    bottom = top.copy()
    bottom[:, :, 2] = ground.sample(top[:, :, 0] + xyz.x, -top[:, :, 1] - xyz.y) - .055
    full = np.stack((top[:, 1], top[:, 0], bottom[:, 0], bottom[:, 1]), axis=1).reshape(-1, 3)
    materials = {"Asphalt": "RepairDark", "Setts": "KerbEdge", "Walk": "WornConcrete", "Square": "KerbEdge"}
    quads = [(a, a + 1, a + 2, a + 3) for a in range(0, len(full), 4)]
    flank = mesh(name + " · hrana", full, quads, target, art.material(materials[kind]), uv_size=1.6)
    flank.location = obj.location
    flank["source_layer"] = "Draped edge support"


def build_roads(work, plan, ground):
    target = collection("02 · Silnice a chodníky OSM")
    street = {}
    conformed = Counter()
    rail = collection("03 · Železnice a nádraží")
    with (work / "roads.jsonl").open(encoding="utf-8") as fh:
        for entry in map(json.loads, fh):
            kind = entry["kind"]
            zone = entry["zone"]
            xyz = ue_cm(entry["origin_cm"])
            vertices = [(x, -y, z) for x, y, z in entry["vertices"]]
            faces = [face[::-1] for face in entry["faces"]]
            vertices, faces, repairs = fit_road(ground, xyz, vertices, faces, kind)
            if repairs:
                conformed[kind] += repairs
            if zone not in street:
                street[zone] = collection(zone, target)
            current = rail if kind in {"Track", "Ballast"} else street[zone]
            finish = plan["road_materials"][kind]
            obj = mesh(f"{entry['name']}_{zone}", vertices, faces, current, art.material(finish),
                       uv_size=art.TILE.get(finish, 2.4))
            obj.location = xyz
            obj["source_layer"] = kind
            road_edges(obj.name, current, obj, ground, vertices, faces, xyz, kind)
    return target, rail, dict(conformed)


def inspect_geometry(objects):
    vertices, faces = [], []
    bpy.context.view_layer.update()
    for obj in objects:
        if obj.type != "MESH":
            continue
        if not any(token in obj.name.lower() for token in ("wall", "facade", "plinth", "skirt", "base")):
            continue
        ofs = len(vertices)
        vertices.extend(obj.matrix_world @ v.co for v in obj.data.vertices)
        faces.extend(tuple(ofs + j for j in p.vertices) for p in obj.data.polygons)
    return BVHTree.FromPolygons(vertices, faces) if faces else None


def foundation(record, pivot, objects, target):
    """Bridge only perimeter gaps that can be located under an existing wall mesh."""
    wall = inspect_geometry(objects)
    vertices, faces = [], []
    gaps = []
    for ring in record["edge"]:
        for a, end in zip(ring, ring[1:]):
            px, py = (a[0] + end[0]) / 2, (a[1] + end[1]) / 2
            dz = sqrt((end[0] - a[0]) ** 2 + (end[1] - a[1]) ** 2)
            if dz < .002:
                continue
            nx, ny = (end[1] - a[1]) / dz, -(end[0] - a[0]) / dz
            base_z = min(a[2], end[2])
            top = None
            if wall:
                search = np.linspace(base_z + .045, max(base_z + .045, min(pivot.z + .19, base_z + 2.7)),
                                     21)
                for level in search:
                    hit, _, _, _ = wall.ray_cast(b(px + nx * .12, py + ny * .12, float(level)),
                                                 b(-nx, -ny, 0), .37)
                    if hit is not None:
                        top = float(level)
                        break
            if top is None or top - base_z < .14:
                continue
            gaps.append(top - base_z)
            s = len(vertices)
            inset = .021
            for x, y, z in (a, end):
                vertices.extend((b(x - nx * inset, y - ny * inset, z - .19),
                                 b(x - nx * inset, y - ny * inset, max(z - .08, top + .027))))
            faces.append((s + 1, s + 3, s + 2, s))
    if faces:
        obj = mesh(f"RÚIAN {record['id']} · doplnění soklu", vertices, faces, target,
                   art.material("DarkStone"), uv_size=2)
        obj["max_gap_m"] = max(gaps)
        obj["source"] = "DMR + ray test against the authored facade"
    return len(gaps), round(max(gaps, default=0), 3)


def massing(record, target):
    geom = art.Geometry()
    origin = b(*record["edge"][0][0])
    eaves, variant = record["eaves"], record["variant"]
    roof_profile = record["profile"]

    def high(x, y):
        if not roof_profile:
            return eaves
        cx, cy, dx, dy, extent, rise = roof_profile
        return eaves + max(0, 1 - abs((x - cx) * dx + (y - cy) * dy) / extent) * rise

    for ring in record["edge"]:
        for a, end in zip(ring, ring[1:]):
            pos = [b(*a), b(*end), b(*end[:2], high(*end[:2])), b(*a[:2], high(*a[:2]))]
            pos[0].z -= .18
            pos[1].z -= .18
            geom.face("Walls", [p - origin for p in reversed(pos)], BUILDING_FINISH[variant])
    for tri in record["roof"]:
        geom.face("Roof", [b(x, y, eaves + z) - origin for x, y, z in reversed(tri)], ROOF_FINISH[variant])
    if record["centre"]:
        for ring in record["axes"]:
            for a, end in zip(ring, ring[1:]):
                dx, dy = end[0] - a[0], end[1] - a[1]
                length = sqrt(dx * dx + dy * dy)
                if length < 3.4:
                    continue
                normal = b(dy / length, -dx / length, 0)
                tangent = b(dx / length, dy / length, 0)
                panes = min(9, max(1, round(length / 3.4)))
                for i in range(panes):
                    t = (i + .5) / panes
                    location = b(a[0] + t * dx, a[1] + t * dy, a[2] * (1 - t) + end[2] * t) - origin
                    for floor in range(min(record["storeys"], 4)):
                        at = location + Vector((0, 0, 1.55 + floor * 2.65))
                        if at.z + origin.z + .75 >= eaves:
                            continue
                        geom.box("Frames", at + normal * .035, (1.17, .06, 1.20), "LimeWhite", tangent)
                        geom.box("Window glass", at + normal * .074, (.97, .035, 1.00), "GlassDark", tangent)
                        geom.box("Sills", at + normal * .076 + Vector((0, 0, -.62)),
                                 (1.28, .16, .08), "Concrete", tangent)
    batch = []
    for obj in geom.build():
        obj.location = origin
        obj["ruian_id"] = record["ruian_id"]
        obj.name = f"RÚIAN {record['id']} · {obj.name}"
        for owner in list(obj.users_collection):
            owner.objects.unlink(obj)
        target.objects.link(obj)
        batch.append(obj)
    return batch


def build_architecture(plan):
    target = collection("04 · Zástavba RÚIAN")
    landmarks = collection("Veřejné stavby a náměstí", target)
    homes = collection("12 domů z V0.4.2", target)
    centre = collection("Centrum · doplněné fasády", target)
    wide = collection("Okolí · odvozené pláště", target)
    foundation_log = []
    detailed = {}
    stamps = {}
    for folder in sorted((SRC / "Landmarks").iterdir()):
        info = read(folder / "asset.json")
        key = str(info["ruian_id"])
        pivot = ue_cm(info["anchor_ue_cm"])
        path = folder / info["blend"]
        layer = collection(path.stem, landmarks)
        objs = append_asset(path, layer, pivot)
        detailed[key] = (pivot, layer, objs)
        stamps[key] = {"asset": str(path.relative_to(ROOT)), "anchor_ue_cm": info["anchor_ue_cm"]}
    metadata = read(ENV / "Residential/asset_catalog.json")
    path = ENV / "Residential" / metadata["edit_file"]
    display = ue_cm(metadata["edit_origin_ue_cm"])
    for row in metadata["houses"]:
        group = Path(row["file"]).stem.removeprefix("House_")
        key = row["id"].partition("_")[0]
        layer = collection(group, homes)
        objs = append_asset(path, layer, display, group=group)
        detailed[key] = (ue_cm(row["anchor_ue_cm"]), layer, objs)
        stamps[key] = {"asset": str(path.relative_to(ROOT)), "anchor_ue_cm": row["anchor_ue_cm"]}
    for item in plan["buildings"]:
        key = item["ruian_id"]
        if item["detail_asset"]:
            pivot, layer, objs = detailed[key]
            for obj in objs:
                obj["ruian_id"] = key
            segments, gap = foundation(item, pivot, objs, layer)
            foundation_log.append({"id": key, "patched_segments": segments, "max_patch_m": gap})
        else:
            massing(item, centre if item["centre"] else wide)
    return foundation_log, stamps


def asset_at(group, source, target, position, yaw=0, display=False):
    previous = set(bpy.data.images)
    with bpy.data.libraries.load(str(source), link=False) as (contents, data):
        assert group in contents.collections, (group, source)
        data.collections = [group]
    restore_image_paths(source, set(bpy.data.images) - previous)
    template = data.collections[0]
    offset = next(iter(template.objects)).location.copy() if display else Vector((0, 0, 0))
    template.instance_offset = offset
    empty = bpy.data.objects.new(group, None)
    empty.empty_display_type = "PLAIN_AXES"
    empty.empty_display_size = .22
    target.objects.link(empty)
    empty.instance_type = "COLLECTION"
    empty.instance_collection = template
    empty.location = position
    empty.rotation_euler.z = yaw
    return empty


def infrastructure(ground, street, rail):
    folder = ENV / "Infrastructure"
    catalog = read(folder / "asset_catalog.json")
    furniture = collection("05 · Mobiliář")
    station_assets = list(catalog["fbx"])
    track = None
    for entry in station_assets:
        origin = list(entry["anchor_ue_cm"])
        if origin[2] is None:
            origin[2] = entry["preview_ue_z_cm"]
        parent = street if entry["role"] == "road artwork" else rail
        group = collection(Path(entry["edit_file"]).stem, parent)
        parts = append_asset(folder / entry["edit_file"], group, ue_cm(origin))
        if entry["edit_file"] == "Station_Track.blend":
            track = next(o for o in parts if "polished tread" in o.name)
    kit = folder / catalog["kit_edit_file"]
    for entry in catalog["station_candidates"]:
        x, y, _ = entry["position_ue_cm"]
        obj = asset_at(entry["asset"], kit, rail, ue_cm((x, y, entry["preview_z_cm"])),
                       radians(-entry["yaw_ue_deg"]), display=True)
        obj["confidence"] = entry["verification"]
    for entry in catalog["road_accessory_instances"]:
        p = entry["position_m"]
        obj = asset_at(entry["asset"], kit, furniture, b(*p), display=True)
        nx, ny, nz = entry["surface_normal_ue"]
        obj.rotation_mode = "QUATERNION"
        obj.rotation_quaternion = (Vector((nx, -ny, nz)).to_track_quat("Z", "Y") @
                                   Quaternion((0, 0, 1), radians(-entry["yaw_ue_deg"])))
        obj["confidence"] = "Approximate placement from the V0.4.2 route study"
    municipal = SRC / "Furniture/Strancice_Furniture.blend"
    for name, x, y, yaw, lift in [
        ("Bench_Courtyard", 946.5, 974.6, 12, .04), ("Bench_Courtyard", 942.3, 965.1, 101, .04),
        ("Square_ConcretePlanter", 945.2, 970.8, 79, .04), ("Sokolska_ConeLamp", 936.4, 967.4, 0, .04),
        ("Square_Bollard", 948.1, 966.5, 0, .04), ("Municipal_BikeStand", 892.2, 891.7, 0, .03),
    ]:
        obj = asset_at(name, municipal, furniture, b(x, y, ground.at(x, y) + lift), radians(yaw), display=True)
        obj["confidence"] = "Illustrative public furniture placement"
    return track


def build_greenery(plan, target):
    models = {}
    use = Counter()
    for x, y, z, name, scale, yaw, confidence, height in plan["vegetation"]:
        near = confidence in {"mapped", "candidate"} or (x - 914) ** 2 + (y - 925) ** 2 < 125 ** 2
        lod = 0 if near else 1
        if name not in plants.TREES and name not in plants.UNDERGROWTH:
            name = "Javor_Domed"
        key = name, lod
        if key not in models:
            model = bpy.data.collections.new(f"Vzor · {name} LOD{lod}")
            geometry = plants.tree(name, lod) if name in plants.TREES else plants.plants(name)
            maxz = 0
            for member in geometry.build():
                model.objects.link(member)
                for owner in list(member.users_collection):
                    if owner != model:
                        owner.objects.unlink(member)
                maxz = max(maxz, *(v[2] for v in member.bound_box))
            models[key] = model, maxz
        model, nominal = models[key]
        if height and nominal:
            scale = min(1.75, max(.42, height / nominal))
        obj = bpy.data.objects.new(name, None)
        target.objects.link(obj)
        obj.instance_type = "COLLECTION"
        obj.instance_collection = model
        obj.empty_display_size = .13
        obj.location = b(x, y, z - .014)
        obj.rotation_euler.z = yaw
        obj.scale = (scale, scale, scale)
        obj["source"] = confidence
        use[f"{name}/LOD{lod}"] += 1
    return dict(use)


def build_water(items):
    water = bpy.data.materials.new("Voda · tlumený odraz")
    water.use_nodes = True
    water.diffuse_color = (.041, .081, .079, 1)
    bs = water.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (.029, .065, .058, 1)
    bs.inputs["Roughness"].default_value = .22
    target = collection("07 · Vodní plochy OSM")
    for title, z, triangles in items:
        points = [(x, -y, z) for tri in triangles for x, y in tri[::-1]]
        obj = mesh(title, points, [list(range(i, i + 3)) for i in range(0, len(points), 3)], target, water)
        obj["height_status"] = "Approximate horizontal visual water level"


def vehicles(ground, track, plan):
    target = collection("08 · Vozidla")
    train = collection("Vltava · čelní vůz", target)
    car = collection("Lípa 1.6 · exteriér a kabina", target)
    bpy.context.view_layer.update()
    x, y, yaw = plan["train"]
    local = track.matrix_world.inverted()
    z = []
    side = Vector((-sin(yaw), cos(yaw), 0))
    for sign in (-1, 1):
        p = b(x, y, 80) + side * (.7535 * sign)
        hit, q, _, _ = track.ray_cast(local @ p, Vector((0, 0, -1)))
        if hit:
            z.append((track.matrix_world @ q).z)
    if len(z) != 2:
        raise ValueError("Both Vltava rails must be found in the authored station geometry")
    at = b(x, y, sum(z) / len(z))
    append_asset(ENV / "Vehicles/EMU_Vltava/EMU_Vltava_Headcar.blend", train, at, yaw)
    # Choose the existing test-loop position and align to the nearest actual surface below the wheels.
    x, y, yaw = plan["car"]
    position = b(x, y, ground.at(x, y) + .13)
    bpy.context.view_layer.update()
    origins = [position + Quaternion((0, 0, 1), yaw) @ Vector((x, y, 2)) for x in (-1.29, 1.29) for y in (-.79, .79)]
    hits = []
    for origin in origins:
        hit, at, _, _, obj, _ = SCENE.ray_cast(bpy.context.evaluated_depsgraph_get(), origin, (0, 0, -1), distance=4)
        if hit and ("source_layer" in obj or obj.name.startswith("DMR")):
            hits.append(at)
    if len(hits) == 4:
        forward = ((hits[2] + hits[3]) - (hits[0] + hits[1])).normalized()
        right = ((hits[1] + hits[3]) - (hits[0] + hits[2])).normalized()
        rotation = forward.to_track_quat("X", "Z")
        normal = forward.cross(right).normalized()
        if normal.z < 0:
            normal *= -1
        right = normal.cross(forward).normalized()
        from mathutils import Matrix
        rotation = Matrix((forward, right, normal)).transposed().to_quaternion()
        position.z = sum(p.z for p in hits) / 4 - .014
    else:
        rotation = Quaternion((0, 0, 1), yaw)
    append_asset(SRC / "Vehicles/Lipa_16/Lipa_16.blend", car, include_rig=True)
    append_asset(ENV / "Vehicles/Lipa_16_Cabin/Lipa_16_Cabin.blend", car)
    rig = bpy.data.objects.new("Lípa 1.6 · World placement", None)
    car.objects.link(rig)
    rig.location = position
    rig.rotation_mode = "QUATERNION"
    rig.rotation_quaternion = rotation
    for obj in list(car.objects):
        if obj != rig and obj.parent is None:
            obj.parent = rig
        for slot in obj.material_slots:
            if slot.material and slot.material.name.startswith("GlassDark"):
                slot.material = art.material("DriverGlass")
    return position, rotation, {"train_track_hits": len(z), "train_gauge_surface_delta_m": abs(z[0] - z[1]),
                                "car_wheel_surface_hits": len(hits)}


def camera(name, target, eye, aim, lens, ortho=None):
    data = bpy.data.cameras.new(name)
    obj = bpy.data.objects.new(name, data)
    target.objects.link(obj)
    obj.location = eye
    obj.rotation_euler = (Vector(aim) - obj.location).to_track_quat("-Z", "Y").to_euler()
    data.clip_start, data.clip_end = .04, 8500
    data.lens = lens
    if ortho:
        data.type = "ORTHO"
        data.ortho_scale = ortho
    return obj


def cameras_and_light(ground, position, rotation):
    target = collection("09 · Kamery a osvětlení")
    pedestrian = b(934, 973, ground.at(934, 973) + 1.89)
    camera("Pedestrian", target, pedestrian, b(943, 952, ground.at(943, 952) + 1.88), 32)
    eye = position + rotation @ Vector((.055, .365, 1.204))
    camera("Driver", target, eye, eye + rotation @ Vector((14, .22, .30)), 19)
    camera("Station", target, b(912, 850, ground.at(912, 850) + 2.4), b(919, 873, -12.4), 35)
    camera("Aerial", target, b(1186, 1280, 413), b(906, 1002, -8), 42, 647)
    camera("World", target, b(2509, 2974, 2047), b(1008, 1008, -4), 42, 2910)
    SCENE.camera = bpy.data.objects["Aerial"]
    sun_data = bpy.data.lights.new("Odpolední slunce", type="SUN")
    sun = bpy.data.objects.new("Odpolední slunce", sun_data)
    target.objects.link(sun)
    sun.rotation_euler = Vector((-8, 10, -15)).to_track_quat("-Z", "Y").to_euler()
    sun_data.energy = 2.7
    sun_data.angle = radians(3.0)
    sun_data.color = (1, .91, .79)
    sky = bpy.data.worlds.new("Denní obloha")
    sky.use_nodes = True
    SCENE.world = sky
    bg = sky.node_tree.nodes.get("Background")
    tex = sky.node_tree.nodes.new("ShaderNodeTexSky")
    tex.sky_type = "NISHITA"
    tex.sun_disc = False
    tex.sun_elevation = radians(32)
    tex.sun_rotation = radians(225)
    sky.node_tree.links.new(tex.outputs["Color"], bg.inputs[0])
    bg.inputs[1].default_value = .27
    SCENE.render.engine = "CYCLES"
    SCENE.cycles.device = "CPU"
    SCENE.cycles.samples = 32
    SCENE.cycles.use_denoising = False
    SCENE.cycles.transparent_max_bounces = 16
    SCENE.render.resolution_x = 1440
    SCENE.render.resolution_y = 900
    SCENE.render.resolution_percentage = 100
    SCENE.render.image_settings.file_format = "JPEG"
    SCENE.render.image_settings.quality = 90
    SCENE.view_settings.view_transform = "AgX"
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                viewport = area.spaces.active
                viewport.clip_end = 8500
                viewport.region_3d.view_distance = 620
                viewport.region_3d.view_location = (902, -991, 1)
                viewport.region_3d.view_rotation = SCENE.camera.rotation_euler.to_quaternion()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work", type=Path, default=WORLD)
    parser.add_argument("--out", type=Path, default=DELIVERY)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    args.out.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    global SCENE
    SCENE = bpy.context.scene
    SCENE.name = TITLE
    SCENE.unit_settings.system = "METRIC"
    SCENE.unit_settings.length_unit = "METERS"
    plan = read(args.work / "plan.json")
    for key, value in plan["geo"].items():
        SCENE[key] = value
    SCENE["blender_axes"] = "X east, Y north, Z up"
    SCENE["attribution"] = "ČÚZK CC BY 4.0 • © OpenStreetMap contributors ODbL 1.0"
    ground = Terrain(args.work / "terrain.npz")
    ground.surface(args.work / "terrain.npz")
    street, rail, road_repairs = build_roads(args.work, plan, ground)
    foundations, stamps = build_architecture(plan)
    track = infrastructure(ground, street, rail)
    plant_counts = build_greenery(plan, collection("06 · Vegetace"))
    build_water(plan["water"])
    at, yaw, contacts = vehicles(ground, track, plan)
    cameras_and_light(ground, at, yaw)
    target = args.out / "Strancice_Complete_World.blend"
    art.save_blend(target.resolve())
    missing = [image.filepath for image in bpy.data.images if image.source == "FILE" and not image.packed_file
               and not Path(bpy.path.abspath(image.filepath)).is_file()]
    audit = {"scene": target.name, "counts": dict(Counter(obj.type for obj in SCENE.objects)),
             "foundations": foundations, "locations": stamps, "vegetation": plant_counts,
             "vehicle_contacts": contacts, "road_triangle_centres_refit": road_repairs, "missing_image_paths": missing,
             "cameras": sorted(obj.name for obj in SCENE.objects if obj.type == "CAMERA")}
    (args.out / "blender_audit.json").write_text(json.dumps(audit, ensure_ascii=False, indent=2) + "\n",
                                                encoding="utf-8")
    print(f"PASS editable geographic scene {target.name}, {len(SCENE.objects)} scene objects")


if __name__ == "__main__":
    main()
