"""Generate an original 1.78 m game-ready prototype outfit and deformation rig."""
import argparse
import json
from math import cos, radians, sin, tau
from pathlib import Path
import sys

import bpy
from mathutils import Vector

BONES = {
    "root": ((0, 0, 0), (0, 0, .13), None),
    "pelvis": ((0, 0, .91), (0, 0, 1.02), "root"),
    "spine_01": ((0, 0, 1.02), (0, 0, 1.15), "pelvis"),
    "spine_02": ((0, 0, 1.15), (0, 0, 1.29), "spine_01"),
    "spine_03": ((0, 0, 1.29), (0, 0, 1.43), "spine_02"),
    "neck_01": ((0, 0, 1.43), (0, 0, 1.56), "spine_03"),
    "head": ((0, 0, 1.56), (0, 0, 1.78), "neck_01"),
}
MATERIALS = [
    ("Slate jacket", (.041, .082, .105)), ("Dark navy twill", (.037, .042, .056)),
    ("Skin", (.37, .194, .123)), ("Dark hair", (.042, .025, .018)),
    ("Shoe rubber", (.024, .026, .027)), ("Shoe canvas", (.147, .143, .136)),
    ("Zip and trim", (.105, .122, .138)),
]
for suffix, side in (("l", 1), ("r", -1)):
    BONES.update({
        f"clavicle_{suffix}": ((0, 0, 1.414), (0, .204 * side, 1.426), "spine_03"),
        f"upperarm_{suffix}": ((0, .204 * side, 1.426), (0, .43 * side, 1.307), f"clavicle_{suffix}"),
        f"lowerarm_{suffix}": ((0, .43 * side, 1.307), (.028, .65 * side, 1.20), f"upperarm_{suffix}"),
        f"hand_{suffix}": ((.028, .65 * side, 1.20), (.048, .763 * side, 1.158), f"lowerarm_{suffix}"),
        f"thigh_{suffix}": ((0, .10 * side, .944), (.025, .11 * side, .506), "pelvis"),
        f"calf_{suffix}": ((.025, .11 * side, .506), (0, .113 * side, .119), f"thigh_{suffix}"),
        f"foot_{suffix}": ((0, .113 * side, .119), (.128, .113 * side, .064), f"calf_{suffix}"),
        f"ball_{suffix}": ((.128, .113 * side, .064), (.216, .113 * side, .052), f"foot_{suffix}"),
    })


class Outfit:
    def __init__(self):
        self.vertices, self.faces, self.groups, self.materials, self.uv = [], [], [], [], []

    def loft(self, rings, segments, material, direction=(0, 0, 1)):
        origin = len(self.vertices)
        axis = Vector(direction).normalized()
        forward = Vector((1, 0, 0))
        forward = (forward - forward.dot(axis) * axis).normalized()
        lateral = axis.cross(forward).normalized()
        for center, x, y, weights in rings:
            for i in range(segments):
                angle = tau * i / segments
                point = Vector(center) + x * cos(angle) * forward + y * sin(angle) * lateral
                self.vertices.append(point)
                self.groups.append(weights)
        self.faces.append(tuple(reversed(range(origin, origin + segments))))
        self.materials.append(material)
        self.uv.append([(.5 + .45 * cos(-tau * i / segments), .5 + .45 * sin(-tau * i / segments))
                        for i in range(segments)])
        for k in range(len(rings) - 1):
            for i in range(segments):
                base = origin + k * segments
                a, b = base + i, base + (i + 1) % segments
                self.faces.append((a, b, b + segments, a + segments))
                self.materials.append(material)
                u0, u1 = i / segments, (i + 1) / segments
                v0, v1 = k / (len(rings) - 1), (k + 1) / (len(rings) - 1)
                self.uv.append([(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
        self.faces.append(tuple(range(len(self.vertices) - segments, len(self.vertices))))
        self.materials.append(material)
        self.uv.append([(.5 + .45 * cos(tau * i / segments), .5 + .45 * sin(tau * i / segments))
                        for i in range(segments)])

    def build(self, rig):
        data = bpy.data.meshes.new("Player · editable outfit")
        data.from_pydata(self.vertices, [], self.faces)
        data.update()
        obj = bpy.data.objects.new("SK_Strancice_Player", data)
        bpy.context.collection.objects.link(obj)
        for name, color in MATERIALS:
            mat = bpy.data.materials.new(name)
            mat.use_nodes = True
            mat.diffuse_color = (*color, 1)
            bs = mat.node_tree.nodes.get("Principled BSDF")
            bs.inputs["Base Color"].default_value = mat.diffuse_color
            bs.inputs["Roughness"].default_value = .7
            data.materials.append(mat)
        tex = data.uv_layers.new(name="UVMap")
        for face, material, coords in zip(data.polygons, self.materials, self.uv):
            face.material_index = material
            face.use_smooth = len(face.vertices) == 4
            for loop, uv in zip(face.loop_indices, coords):
                tex.data[loop].uv = uv
        groups = {bone: obj.vertex_groups.new(name=bone) for bone in BONES}
        for index, weights in enumerate(self.groups):
            assert abs(sum(weights.values()) - 1) < 1e-6
            for bone, weight in weights.items():
                groups[bone].add([index], weight, "REPLACE")
        obj.parent = rig
        modifier = obj.modifiers.new("Player skinning", "ARMATURE")
        modifier.object = rig
        modifier.use_deform_preserve_volume = True
        return obj


def loft_outfit():
    art = Outfit()

    def upright(rings, segments, material, y=0):
        art.loft([((x, y, z), width, depth, ({w: 1} if isinstance(w, str) else w))
                  for x, z, width, depth, w in rings], segments, material)

    upright([
        (.002, .877, .112, .174, "pelvis"), (0, .948, .121, .183, "pelvis"),
        (.003, 1.024, .112, .169, {"pelvis": .45, "spine_01": .55}),
        (.004, 1.129, .108, .171, "spine_01"), (.012, 1.225, .128, .192, "spine_02"),
        (.005, 1.324, .129, .215, {"spine_02": .35, "spine_03": .65}),
        (0, 1.410, .110, .224, "spine_03"), (0, 1.454, .074, .146, "spine_03"),
        (0, 1.469, .060, .075, {"neck_01": .5, "spine_03": .5}),
    ], 24, 0)
    upright([(0, 1.436, .073, .081, "spine_03"), (0, 1.480, .064, .071, "neck_01"),
             (0, 1.507, .063, .065, "neck_01")], 18, 6)
    upright([(.008, 1.476, .049, .050, "neck_01"), (.009, 1.554, .056, .054, "neck_01")], 16, 2)
    upright([(.030, 1.538, .051, .043, "head"), (.024, 1.566, .071, .059, "head"),
             (.023, 1.617, .088, .073, "head"), (.012, 1.686, .093, .074, "head"),
             (.001, 1.731, .077, .062, "head"), (0, 1.76, .033, .031, "head")], 24, 2)
    upright([(-.021, 1.671, .076, .076, "head"), (-.008, 1.712, .099, .078, "head"),
             (-.002, 1.751, .082, .066, "head"), (.007, 1.78, .036, .037, "head")], 24, 3)
    upright([(.09, 1.606, .015, .015, "head"), (.110, 1.629, .019, .012, "head"),
             (.108, 1.651, .013, .010, "head"), (.089, 1.669, .008, .008, "head")], 10, 2)
    for side, sign in (("l", 1), ("r", -1)):
        bones = {k: k + "_" + side for k in ("hand", "foot", "thigh", "calf", "ball", "lowerarm", "upperarm")}
        h, f, u, v, t, c = (bones[k] for k in ("hand", "foot", "upperarm", "lowerarm", "thigh", "calf"))
        sleeve_axis = (0, sign, -.50)
        art.loft([
            ((0, .169 * sign, 1.43), .079, .091, {"spine_03": .60, u: .40}),
            ((0, .246 * sign, 1.403), .082, .072, {u: 1}),
            ((0, .33 * sign, 1.364), .064, .060, {u: 1}),
            ((.01, .411 * sign, 1.323), .056, .052, {u: .70, v: .30}),
            ((.013, .451 * sign, 1.297), .053, .049, {u: .28, v: .72}),
            ((.020, .547 * sign, 1.254), .056, .051, {v: 1}),
            ((.026, .639 * sign, 1.213), .038, .036, {h: .15, v: .85}),
        ], 14, 0, sleeve_axis)
        art.loft([
            ((.027, .624 * sign, 1.218), .04, .039, {v: .97, h: .03}),
            ((.028, .657 * sign, 1.201), .036, .033, {v: .61, h: .39}),
        ], 14, 6, sleeve_axis)
        art.loft([
            ((.028, .650 * sign, 1.202), .031, .025, {v: .25, h: .75}),
            ((.04, .704 * sign, 1.178), .041, .024, {h: 1}),
            ((.052, .766 * sign, 1.15), .024, .014, {h: 1}),
        ], 12, 2, sleeve_axis)
        upright([
            (0, .109, .047, .052, {f: .35, c: .65}), (0, .177, .055, .061, c),
            (-.009, .299, .068, .069, c), (.002, .469, .065, .067, {t: .25, c: .75}),
            (.023, .521, .067, .071, {t: .54, c: .46}), (.003, .664, .087, .079, t),
            (-.013, .800, .100, .092, t), (-.003, .935, .112, .102, {"pelvis": .7, t: .3}),
        ], 16, 1, .104 * sign)
        upright([(.073, .004, .144, .067, f), (.074, .038, .146, .068, f)], 20, 4, .113 * sign)
        upright([(.074, .036, .145, .066, f), (.058, .069, .126, .059, f),
                 (.025, .109, .083, .055, f), (0, .141, .057, .050, f)], 20, 5, .113 * sign)
        upright([(.086, 1.645, .017, .012, "head"), (.086, 1.66, .016, .012, "head")],
                12, 3, .044 * sign)
    return art


def armature():
    rig_data = bpy.data.armatures.new("Strancice Humanoid")
    rig = bpy.data.objects.new("Strancice_Player_Rig", rig_data)
    bpy.context.collection.objects.link(rig)
    rig.show_in_front = True
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    for name, (head, tail, parent) in BONES.items():
        bone = rig_data.edit_bones.new(name)
        bone.head, bone.tail = head, tail
        if parent:
            bone.parent = rig_data.edit_bones[parent]
            bone.use_connect = (bone.head - bone.parent.tail).length < 1e-6
    bpy.ops.object.mode_set(mode="OBJECT")
    return rig


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    args.out.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"
    rig = armature()
    obj = loft_outfit().build(rig)
    assert len(obj.data.vertices) > 400
    target = args.out.resolve()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(target / "Strancice_Player.blend"), compress=True)
    obj.select_set(True)
    fbx = target / "SK_Strancice_Player.fbx"
    bpy.ops.export_scene.fbx(filepath=str(fbx), use_selection=True, object_types={"ARMATURE", "MESH"},
                             use_armature_deform_only=True, add_leaf_bones=False, bake_anim=False,
                             axis_forward="-Y", axis_up="Z", apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_UNITS", use_mesh_modifiers=False)
    vertex_count = len(obj.data.vertices)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(fbx))
    imported = next(x for x in bpy.context.scene.objects if x.type == "ARMATURE")
    skin = next(x for x in bpy.context.scene.objects if x.type == "MESH")
    assert set(imported.data.bones.keys()) == set(BONES)
    assert skin.modifiers and len(skin.data.vertices) == vertex_count
    assert all(abs(sum(g.weight for g in vertex.groups) - 1) < 1e-5 for vertex in skin.data.vertices)
    bpy.context.view_layer.update()
    height = max((skin.matrix_world @ v.co).z for v in skin.data.vertices)
    assert abs(height - 1.78) < .02, height
    info = {"original": True, "purpose": "Prototype third-person player mesh. Artist and retarget review pending.",
            "file": fbx.name, "height_m_fbx_roundtrip": round(height, 4),
            "height_m": 1.78, "forward_blender": "+X", "up": "+Z", "bone_parents": {k: v[2] for k, v in BONES.items()},
            "vertices": vertex_count, "weighted_skin_fbx_checked_in_blender": True,
            "ue_integration": "Import as a separate skeletal mesh and map Humanoid chains in an IK Rig. The current gameplay capsule, camera and character class stay independent."}
    (target / "rig.json").write_text(json.dumps(info, indent=2) + "\n", encoding="utf-8")
    print(f"PASS skeletal FBX roundtrip: {len(BONES)} bones, {vertex_count} skinned vertices, {height:.2f} m")


if __name__ == "__main__":
    main()
