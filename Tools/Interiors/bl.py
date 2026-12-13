"""Pomocné funkce pro Blender (bpy 4.3+/5.x): geometrie v metrech, Z nahoru, UV v metrech."""
import math
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "Assets/StranciceLife"
TEX = ASSETS / "Textures"

FLAT = {  # název: (barva sRGB, drsnost, kovovost, alfa)
    "metal": ((120, 124, 128), .35, .9, 1), "metal_dark": ((48, 50, 54), .45, .8, 1),
    "plastic_white": ((232, 232, 228), .4, 0, 1), "plastic_black": ((28, 28, 30), .45, 0, 1),
    "red": ((170, 40, 36), .5, 0, 1), "green": ((52, 112, 66), .5, 0, 1), "blue": ((40, 82, 150), .5, 0, 1),
    "yellow": ((222, 172, 40), .5, 0, 1), "cream": ((226, 214, 188), .6, 0, 1), "trim": ((236, 233, 224), .55, 0, 1),
    "frame_brown": ((92, 62, 40), .5, 0, 1), "glass": ((180, 204, 214), .04, 0, .28),
    "glass_dark": ((46, 60, 70), .06, .2, .85), "ceramic": ((240, 240, 236), .12, 0, 1),
    "board": ((36, 70, 54), .7, 0, 1), "light_emit": ((255, 244, 220), .5, 0, 1),
    "leaf": ((66, 112, 48), .8, 0, 1), "rubber": ((22, 22, 22), .9, 0, 1), "zinc": ((150, 156, 160), .5, .7, 1),
}


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def linear(c):
    return tuple(((v / 255) / 12.92 if v / 255 <= .04045 else (((v / 255) + .055) / 1.055) ** 2.4) for v in c)


def material(name):
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    tree = mat.node_tree
    bsdf = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
    if name in FLAT:
        color, rough, metal, alpha = FLAT[name]
        bsdf.inputs["Base Color"].default_value = (*linear(color), 1)
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metal
        bsdf.inputs["Alpha"].default_value = alpha
        mat.diffuse_color = (*linear(color), alpha)
        if alpha < 1:
            mat.surface_render_method = "BLENDED"
        if name == "light_emit":
            bsdf.inputs["Emission Color"].default_value = (1, .9, .7, 1)
            bsdf.inputs["Emission Strength"].default_value = 3.0
        return mat
    for suffix, socket, colorspace in (("basecolor", "Base Color", "sRGB"), ("roughness", "Roughness", "Non-Color"),
                                       ("normal", "Normal", "Non-Color")):
        node = tree.nodes.new("ShaderNodeTexImage")
        node.image = bpy.data.images.load(str(TEX / f"{name}_{suffix}.jpg"), check_existing=True)
        node.image.colorspace_settings.name = colorspace
        if suffix == "normal":
            nmap = tree.nodes.new("ShaderNodeNormalMap")
            tree.links.new(node.outputs["Color"], nmap.inputs["Color"])
            tree.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
        else:
            tree.links.new(node.outputs["Color"], bsdf.inputs[socket])
    return mat


def box_uv(mesh, scale):
    """UV podle dominantní osy normály; 1 jednotka UV = `scale` metrů."""
    uv = mesh.uv_layers.new(name="UVMap") if not mesh.uv_layers else mesh.uv_layers[0]
    for poly in mesh.polygons:
        n = poly.normal
        axis = max(range(3), key=lambda i: abs(n[i]))
        for li in poly.loop_indices:
            co = mesh.vertices[mesh.loops[li].vertex_index].co
            u, v = ((co.y, co.z), (co.x, co.z), (co.x, co.y))[axis]
            uv.data[li].uv = (u / scale, v / scale)


class Part:
    """Sběrač geometrie po materiálech; výsledkem je jeden mesh na materiál."""

    def __init__(self):
        self.meshes = {}

    def _bm(self, mat):
        return self.meshes.setdefault(mat, bmesh.new())

    def box(self, mat, x, y, z, w, d, h, rot=0.0):
        """Kvádr se středem půdorysu (x, y), spodní plochou z a rozměry w × d × h."""
        if min(w, d, h) <= 0:
            return
        matrix = Matrix.Translation((x, y, z + h / 2)) @ Matrix.Rotation(rot, 4, "Z") @ Matrix.Diagonal((w, d, h, 1))
        bmesh.ops.create_cube(self._bm(mat), size=1.0, matrix=matrix)

    def cyl(self, mat, x, y, z, r, h, seg=12, axis="Z"):
        rot = {"Z": Matrix.Identity(4), "X": Matrix.Rotation(math.pi / 2, 4, "Y"),
               "Y": Matrix.Rotation(math.pi / 2, 4, "X")}[axis]
        center = (x, y, z + h / 2) if axis == "Z" else (x, y, z)
        bmesh.ops.create_cone(self._bm(mat), cap_ends=True, segments=seg, radius1=r, radius2=r, depth=h,
                              matrix=Matrix.Translation(center) @ rot)

    def poly(self, mat, verts, faces):
        bm = self._bm(mat)
        vs = [bm.verts.new(v) for v in verts]
        for f in faces:
            bm.faces.new([vs[i] for i in f])

    def object(self, name, collection=None):
        """Jeden objekt s více materiálovými sloty a počátkem v (0,0,0)."""
        mesh = bpy.data.meshes.new(name)
        total = bmesh.new()
        for index, (mat, bm) in enumerate(self.meshes.items()):
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            temp = bpy.data.meshes.new("t")
            bm.to_mesh(temp)
            bm.free()
            start = len(total.faces)
            total.from_mesh(temp)
            total.faces.ensure_lookup_table()
            for f in total.faces[start:]:
                f.material_index = index
            bpy.data.meshes.remove(temp)
            mesh.materials.append(material(mat))
        total.to_mesh(mesh)
        total.free()
        mesh.update()
        box_uv(mesh, 1.5)
        obj = bpy.data.objects.new(name, mesh)
        (collection or bpy.context.scene.collection).objects.link(obj)
        self.meshes = {}
        return obj


def bounds(objects):
    pts = [o.matrix_world @ Vector(c) for o in objects if o.type == "MESH" for c in o.bound_box]
    return ([round(min(p[i] for p in pts), 3) for i in range(3)],
            [round(max(p[i] for p in pts), 3) for i in range(3)])


def export_glb(path, objects):
    path.parent.mkdir(parents=True, exist_ok=True)
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action="DESELECT")
    for o in objects:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", use_selection=True, export_yup=True,
                              export_extras=True, export_apply=True, export_image_format="JPEG")
