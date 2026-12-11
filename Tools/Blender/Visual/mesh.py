"""Small metric modelling helpers for the Blender assets in this iteration."""
from collections import defaultdict
from dataclasses import dataclass
from math import cos, sin, tau
from pathlib import Path
from os.path import relpath
import json

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / "Assets/Source"

# sRGB swatches sampled by eye from the reference photographs. Paint is kept as
# separate instances so it can be calibrated in the lighting of the UE level.
SWATCHES = {
    "LimeWhite": ("#ddd5be", .84, 0), "StationWhite": ("#ddd9d2", .79, 0),
    "SokolGrey": ("#b1aa96", .84, 0), "DarkStone": ("#655c54", .94, 0),
    "Quoin": ("#8d7c76", .81, 0), "QuoinLight": ("#ab9691", .85, 0),
    "WoodBrown": ("#5c3223", .68, 0), "WoodRed": ("#823f28", .62, 0),
    "TimberGrey": ("#8b8679", .74, 0), "GlassBlue": ("#355466", .16, .15),
    "GlassDark": ("#272c33", .2, .15), "WhiteFrame": ("#e0dbce", .45, .05),
    "RoofRed": ("#bb6347", .76, 0), "RoofGrey": ("#66656a", .78, 0),
    "MetalGrey": ("#535457", .46, .71), "RailBlack": ("#343538", .41, .67),
    "SokolRed": ("#9f3c3a", .57, 0), "Black": ("#242524", .75, .02),
    "SchoolClad": ("#704b41", .49, .08), "Concrete": ("#a19987", .87, 0),
    "Solar": ("#263342", .23, .36), "Ochre": ("#c08853", .8, 0),
    "BlueGrey": ("#8a9ba6", .8, 0), "SquareGreen": ("#516957", .68, .25),
    "BacklitSign": ("#59727e", .46, .13), "Linen": ("#f0e9ce", .57, 0),
    "BarkWarm": ("#544437", .93, 0), "BarkGrey": ("#70675a", .89, 0),
    "GrassStem": ("#576338", .86, 0), "Leaves": ("#687c42", .74, 0),
    "PaintBlue": ("#305969", .28, .54), "DarkTrim": ("#272c2d", .5, .15),
    "Rubber": ("#282827", .8, 0), "Alloy": ("#afb0af", .34, .78),
    "BrakeMetal": ("#77736c", .66, .72), "Headlight": ("#d5e0df", .22, .42),
    "Taillight": ("#992f2d", .29, .12), "Amber": ("#c27d34", .34, .18),
    "Interior": ("#3d3a38", .85, 0),
}
MAPPED = {
    **{k: "Plaster" for k in ("LimeWhite", "StationWhite", "SokolGrey", "Ochre", "BlueGrey")},
    "RoofRed": "RoofTile", "Concrete": "Paving",
}


def linear_hex(color):
    channels = [int(color[s:s+2],16)/255 for s in (1, 3, 5)]
    return (*[x/12.92 if x < .04045 else ((x+.055)/1.055)**2.4 for x in channels], 1)


def new_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.unit_settings.system = "METRIC"
    s.unit_settings.scale_length = 1.0
    return s


def texture(nodes, image_path, linear=False):
    image = bpy.data.images.load(str(image_path), check_existing=True)
    image.colorspace_settings.name = "Non-Color" if linear else "sRGB"
    node = nodes.new("ShaderNodeTexImage")
    node.image = image
    return node


def material(name):
    if (existing := bpy.data.materials.get(name)) is not None:
        return existing
    swatch, rough, metallic = SWATCHES[name]
    mat = bpy.data.materials.new(name)
    color = linear_hex(swatch)
    mat.diffuse_color = color
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    bs = nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = color
    bs.inputs["Roughness"].default_value = rough
    bs.inputs["Metallic"].default_value = metallic
    if name.startswith("Glass"):
        bs.inputs["Coat Weight"].default_value = .43
    if name == "PaintBlue":
        bs.inputs["Coat Weight"].default_value = .7
        bs.inputs["Coat Roughness"].default_value = .16
        directory = SOURCE / "Materials"
        paint = texture(nodes, directory/"VehiclePaint_Color.png")
        rough = texture(nodes, directory/"VehiclePaint_Roughness.png", linear=True)
        links.new(paint.outputs["Color"], bs.inputs["Base Color"])
        links.new(rough.outputs["Color"], bs.inputs["Roughness"])
    if name in MAPPED:
        asset = MAPPED[name]
        texdir = SOURCE / "Materials"
        im = texture(nodes, texdir / (asset + "_Color.png"))
        blend = nodes.new("ShaderNodeMixRGB")
        blend.blend_type = "MULTIPLY"
        blend.inputs[0].default_value = .54 if asset == "Plaster" else .62
        blend.inputs[1].default_value = color
        links.new(im.outputs["Color"], blend.inputs[2])
        links.new(blend.outputs[0], bs.inputs["Base Color"])
        normal_image = texture(nodes, texdir / (asset + "_NormalGL.png"), True)
        normal = nodes.new("ShaderNodeNormalMap")
        normal.inputs["Strength"].default_value = .50 if asset == "Plaster" else .72
        links.new(normal_image.outputs["Color"], normal.inputs["Color"])
        links.new(normal.outputs[0], bs.inputs["Normal"])
        gloss = texture(nodes, texdir / (asset + "_Roughness.png"), True)
        links.new(gloss.outputs["Color"], bs.inputs["Roughness"])
    if name == "Leaves":
        atlas = texture(nodes, SOURCE / "Materials/LeafAtlas_ColorAlpha.png")
        links.new(atlas.outputs["Color"], bs.inputs["Base Color"])
        links.new(atlas.outputs["Alpha"], bs.inputs["Alpha"])
        bs.inputs["Subsurface Weight"].default_value = .085
        mat.use_backface_culling = False
        mat.surface_render_method = "DITHERED"
    return mat


@dataclass
class Polygon:
    points: list
    material: str
    uv: list | None
    smooth: bool


class Geometry:
    def __init__(self):
        self.items = defaultdict(list)

    def face(self, name, pts, mat, uv=None, smooth=False):
        pts = [tuple(p) for p in pts]
        if len(set(pts)) < 3:
            return
        self.items[name].append(Polygon(pts, mat, uv, smooth))

    def prism(self, name, bottom, top, mat, uv=None, smooth=False):
        n = len(bottom)
        self.face(name, list(reversed(bottom)), mat, smooth=smooth)
        self.face(name, top, mat, uv, smooth)
        for i in range(n):
            j = (i+1) % n
            self.face(name, [bottom[i],bottom[j],top[j],top[i]],mat,smooth=smooth)

    def box(self, name, center, size, mat, axis=(1, 0, 0)):
        x = Vector(axis).normalized()
        y = Vector((-x.y, x.x, 0))
        c = Vector(center)
        w, d, h = [v/2 for v in size]
        base = [c+w*a*x+d*b*y for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        self.prism(name, [v-Vector((0,0,h)) for v in base], [v+Vector((0,0,h)) for v in base], mat)

    def pipe(self, name, a, b, radius, mat, sides=10, radius_end=None):
        a,b = Vector(a),Vector(b)
        w = b-a
        if w.length < .00001:
            return
        u = w.normalized().orthogonal().normalized()
        v = w.normalized().cross(u).normalized()
        r1 = radius if radius_end is None else radius_end
        vecs = [cos(tau*i/sides)*u+sin(tau*i/sides)*v for i in range(sides)]
        self.prism(name, [a+radius*p for p in vecs], [b+r1*p for p in vecs], mat, smooth=True)

    def panel(self, name, pts, thickness, mat):
        ps = [Vector(v) for v in pts]
        normal = (ps[1]-ps[0]).cross(ps[2]-ps[0]).normalized()
        if normal.z < 0:
            ps.reverse()
            normal.negate()
        self.prism(name, [v-normal*thickness for v in ps], ps, mat)

    def beam(self, name, a, b, width, depth, mat):
        a, b = Vector(a), Vector(b)
        path = (b-a).normalized()
        u = path.cross(Vector((0,1,0)))
        if u.length < .01:
            u = path.cross(Vector((1,0,0)))
        u.normalize()
        v = path.cross(u).normalized()
        offsets = [u*x*width/2+v*y*depth/2 for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        self.prism(name, [a+p for p in offsets],[b+p for p in offsets], mat)

    def build(self):
        names = []
        for name, polygons in self.items.items():
            vertices, faces, accepted = [], [], []
            ids = {}
            face_keys = set()
            for p in polygons:
                refs = []
                for v in p.points:
                    key = tuple(round(x, 6) for x in v)
                    if key not in ids:
                        ids[key] = len(vertices)
                        vertices.append(key)
                    refs.append(ids[key])
                face_key = tuple(sorted(refs))
                if len(refs) != len(set(refs)) or face_key in face_keys:
                    continue
                origin = Vector(vertices[refs[0]])
                normal = Vector((0,0,0))
                for i in range(1,len(refs)-1):
                    normal += (Vector(vertices[refs[i]])-origin).cross(Vector(vertices[refs[i+1]])-origin)
                if normal.length < 2e-10:
                    continue
                face_keys.add(face_key)
                faces.append(refs)
                accepted.append(p)
            if not faces:
                continue
            mesh = bpy.data.meshes.new(name)
            mesh.from_pydata(vertices,[],faces)
            if mesh.validate():
                raise RuntimeError(f"Invalid source mesh: {name}")
            mesh.update()
            slots = {}
            for p in accepted:
                if p.material not in slots:
                    slots[p.material] = len(mesh.materials)
                    mesh.materials.append(material(p.material))
            uv = mesh.uv_layers.new(name="Meters")
            for poly, p in zip(mesh.polygons, accepted):
                poly.material_index = slots[p.material]
                poly.use_smooth = p.smooth
                if p.uv is None:
                    # Longest first edge is the U direction in facades/trim, metric
                    # in both directions. Roof panel U follows the tile row.
                    origin = Vector(p.points[0])
                    tangent = (Vector(p.points[1])-origin).normalized()
                    perp = poly.normal.cross(tangent).normalized()
                    tile = {"Plaster":2., "RoofTile":3.2, "Paving":2.05}.get(MAPPED.get(p.material), 1.)
                    tex = [(((Vector(v)-origin).dot(tangent))/tile,
                            ((Vector(v)-origin).dot(perp))/tile) for v in p.points]
                else:
                    tex = p.uv
                for item, coord in zip(poly.loop_indices, tex):
                    uv.data[item].uv = coord
            obj = bpy.data.objects.new(name,mesh)
            bpy.context.collection.objects.link(obj)
            names.append(obj)
        return names


def volume(obj):
    points = [tuple(obj.matrix_world @ v.co) for v in obj.data.vertices]
    return [[min(p[i] for p in points) for i in range(3)],[max(p[i] for p in points) for i in range(3)]]


def select(objects):
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]


def fbx(path, objects, skeletal=False):
    select(objects)
    bpy.ops.export_scene.fbx(filepath=str(path), use_selection=True,
                             object_types={"ARMATURE","MESH"} if skeletal else {"MESH"},
                             axis_forward="-Y", axis_up="Z", apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_UNITS", use_tspace=False,
                             use_triangles=True, mesh_smooth_type="FACE",
                             primary_bone_axis="Y", secondary_bone_axis="X",
                             add_leaf_bones=False, bake_anim=False, path_mode="RELATIVE")


def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")


def blend_save(path):
    bpy.context.preferences.filepaths.save_version = 0
    for image in bpy.data.images:
        if image.source == "FILE" and image.filepath and not image.filepath.startswith("//"):
            image.filepath = "//"+Path(relpath(image.filepath,path.parent)).as_posix()
    bpy.ops.wm.save_as_mainfile(filepath=str(path), relative_remap=False)
