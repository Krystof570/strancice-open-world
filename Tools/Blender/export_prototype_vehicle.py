"""Generate the original 4.2 m Strančice prototype car and a synthetic engine loop."""

import argparse
import json
from math import cos, pi, sin, sqrt
from pathlib import Path
import struct
import sys
import wave

import bmesh
import bpy
from mathutils import Vector


WHEEL_CENTERS = {
    "wheel_fl": (1.29, 0.79, 0.34),
    "wheel_fr": (1.29, -0.79, 0.34),
    "wheel_rl": (-1.29, 0.79, 0.34),
    "wheel_rr": (-1.29, -0.79, 0.34),
}
# Base color in linear RGB, metallic, roughness. The editor importer uses the same palette.
PALETTE = {
    "Body": ((0.036, 0.19, 0.16), 0.56, 0.29),
    "Glass": ((0.035, 0.053, 0.061), 0.28, 0.19),
    "Trim": ((0.021, 0.023, 0.026), 0.11, 0.54),
    "Rubber": ((0.026, 0.026, 0.028), 0.0, 0.85),
    "Alloy": ((0.31, 0.33, 0.34), 0.85, 0.31),
    "Headlamp": ((0.68, 0.81, 0.94), 0.28, 0.21),
    "TailLamp": ((0.38, 0.018, 0.035), 0.07, 0.26),
    "Plate": ((0.74, 0.75, 0.69), 0.0, 0.66),
}


def make_materials():
    materials = {}
    for name, (color, metallic, roughness) in PALETTE.items():
        material = bpy.data.materials.new(name)
        material.diffuse_color = (*color, 1)
        material.use_nodes = True
        shader = material.node_tree.nodes.get("Principled BSDF")
        shader.inputs["Base Color"].default_value = (*color, 1)
        shader.inputs["Metallic"].default_value = metallic
        shader.inputs["Roughness"].default_value = roughness
        materials[name] = material
    return materials


def finish_piece(obj, material, bone):
    obj.data.materials.append(material)
    group = obj.vertex_groups.new(name=bone)
    group.add(list(range(len(obj.data.vertices))), 1.0, "REPLACE")
    return obj


def surface(name, vertices, faces, material, bone="chassis", smooth=False):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, (), faces)
    geometry = bmesh.new()
    geometry.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(geometry, faces=list(geometry.faces))
    geometry.to_mesh(mesh)
    geometry.free()
    mesh.update()
    for face in mesh.polygons:
        face.use_smooth = smooth
    uv = mesh.uv_layers.new(name="UV0")
    for polygon in mesh.polygons:
        dominant_axis = max(range(3), key=lambda axis: abs(polygon.normal[axis]))
        axes = [axis for axis in range(3) if axis != dominant_axis]
        for loop_index in polygon.loop_indices:
            vertex = mesh.vertices[mesh.loops[loop_index].vertex_index]
            uv.data[loop_index].uv = (vertex.co[axes[0]], vertex.co[axes[1]])
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return finish_piece(obj, material, bone)


def rings(name, cross_sections, material, bone="chassis", smooth=False, closed=True):
    size = len(cross_sections[0])
    faces = [tuple(range(size - 1, -1, -1))]
    for section in range(len(cross_sections) - 1):
        for index in range(size):
            following = (index + 1) % size
            start = section * size
            faces.append((start + index, start + following, start + size + following, start + size + index))
    if closed:
        final = (len(cross_sections) - 1) * size
        faces.append(tuple(range(final, final + size)))
    else:
        faces = faces[1:]
        final = (len(cross_sections) - 1) * size
        for index in range(size):
            following = (index + 1) % size
            faces.append((final + index, final + following, following, index))
    return surface(name, [point for section in cross_sections for point in section], faces, material, bone, smooth)


def box(name, location, dimensions, material, bevel=0.01, bone="chassis", yaw=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location, rotation=(0, 0, yaw))
    obj = bpy.context.object
    obj.name = name
    obj.scale = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        modifier = obj.modifiers.new("Rounded edges", "BEVEL")
        modifier.width = bevel
        modifier.segments = 2
        bpy.ops.object.modifier_apply(modifier=modifier.name)
    return finish_piece(obj, material, bone)


def cross_bar(name, start, end, size, material):
    start, end = Vector(start), Vector(end)
    direction = end - start
    obj = box(name, (start + end) / 2, (size, size, direction.length), material, size * 0.2)
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = direction.to_track_quat("Z", "Y")
    return obj


def silhouette(stations, x):
    for (a, width_a, height_a), (b, width_b, height_b) in zip(stations, stations[1:]):
        if a <= x <= b:
            fraction = (x - a) / (b - a)
            return width_a + (width_b - width_a) * fraction, height_a + (height_b - height_a) * fraction
    raise ValueError(f"No body profile at x={x}")


def build_body(materials):
    stations = [
        (-2.09, 0.66, 0.73), (-2.03, 0.76, 0.85), (-1.71, 0.83, 0.91),
        (-0.84, 0.87, 0.94), (0.25, 0.87, 0.96), (0.72, 0.86, 0.99),
        (0.98, 0.85, 0.97), (1.68, 0.82, 0.89), (2.01, 0.77, 0.78),
        (2.11, 0.64, 0.71),
    ]
    samples = {profile[0] for profile in stations}
    for center in (-1.29, 1.29):
        # The outer edge of the opening rolls in around the tyre.
        for offset in (-0.44, -0.41, -0.38, -0.32, -0.24, -0.12, 0, 0.12, 0.24, 0.32, 0.38, 0.41, 0.44):
            samples.add(round(center + offset, 4))
    body = []
    for x in sorted(samples):
        width, top = silhouette(stations, x)
        wheel_x = min(abs(x - 1.29), abs(x + 1.29))
        lower = 0.22
        if wheel_x < 0.44:
            lower = 0.34 + sqrt(max(0.0, 0.42**2 - wheel_x**2))
        body.append((
            (x, -width * 0.86, lower), (x, -width, lower + (top - lower) * 0.24),
            (x, -width * 0.99, top - (top - lower) * 0.25), (x, -width * 0.80, top),
            (x, width * 0.80, top), (x, width * 0.99, top - (top - lower) * 0.25),
            (x, width, lower + (top - lower) * 0.24), (x, width * 0.86, lower),
        ))
    pieces = [rings("Painted sides and bonnet", body, materials["Body"])]
    glass_rings = [
        [(-1.88, -0.66, 0.86), (-1.88, -0.57, 0.91), (-1.88, 0.57, 0.91), (-1.88, 0.66, 0.86)],
        [(-1.33, -0.65, 0.92), (-1.33, -0.54, 1.38), (-1.33, 0.54, 1.38), (-1.33, 0.65, 0.92)],
        [(0.23, -0.69, 0.94), (0.23, -0.56, 1.41), (0.23, 0.56, 1.41), (0.23, 0.69, 0.94)],
        [(0.92, -0.68, 0.96), (0.92, -0.62, 1.00), (0.92, 0.62, 1.00), (0.92, 0.68, 0.96)],
    ]
    pieces.append(rings("Glazed cabin", glass_rings, materials["Glass"]))
    pieces.append(rings("Roof", [
        [(-1.38, -0.54, 1.36), (-1.38, -0.52, 1.40), (-1.38, 0.52, 1.40), (-1.38, 0.54, 1.36)],
        [(-1.12, -0.57, 1.38), (-1.12, -0.50, 1.45), (-1.12, 0.50, 1.45), (-1.12, 0.57, 1.38)],
        [(0.18, -0.58, 1.40), (0.18, -0.52, 1.46), (0.18, 0.52, 1.46), (0.18, 0.58, 1.40)],
        [(0.31, -0.56, 1.37), (0.31, -0.52, 1.43), (0.31, 0.52, 1.43), (0.31, 0.56, 1.37)],
    ], materials["Body"]))
    pieces.extend([
        box("Front lower grille", (2.077, 0.0, 0.43), (0.10, 0.80, 0.16), materials["Trim"], 0.027),
        box("Front grille", (2.11, 0.0, 0.64), (0.03, 0.60, 0.08), materials["Trim"]),
        box("Front plate", (2.134, 0.0, 0.49), (0.025, 0.36, 0.10), materials["Plate"]),
        box("Rear plate", (-2.113, 0.0, 0.56), (0.034, 0.36, 0.10), materials["Plate"]),
        box("Rear bumper strip", (-2.075, 0.0, 0.38), (0.07, 1.15, 0.10), materials["Trim"]),
    ])
    for side in (-1, 1):
        pieces.extend([
            cross_bar("A pillar", (0.91, side * 0.66, 0.96), (0.24, side * 0.56, 1.41), 0.051, materials["Body"]),
            cross_bar("B pillar", (-0.33, side * 0.68, 0.94), (-0.35, side * 0.56, 1.41), 0.065, materials["Trim"]),
            cross_bar("C pillar", (-1.88, side * 0.65, 0.89), (-1.34, side * 0.55, 1.39), 0.095, materials["Body"]),
            box("Door lower trim", (-0.05, side * 0.855, 0.39), (1.62, 0.03, 0.052), materials["Trim"]),
            box("Front door handle", (-0.15, side * 0.856, 0.84), (0.17, 0.045, 0.035), materials["Trim"]),
            box("Rear door handle", (-0.99, side * 0.86, 0.82), (0.17, 0.045, 0.035), materials["Trim"]),
            box("Mirror support", (0.63, side * 0.75, 0.98), (0.12, 0.23, 0.06), materials["Trim"]),
            box("Mirror", (0.65, side * 0.92, 1.00), (0.16, 0.16, 0.095), materials["Body"], 0.028),
            box("Mirror glass", (0.565, side * 0.92, 1.00), (0.02, 0.115, 0.065), materials["Alloy"]),
            box("Front lamp", (2.008, side * 0.538, 0.735), (0.102, 0.36, 0.128), materials["Headlamp"], 0.037, yaw=-side * 0.17),
            box("Rear lamp", (-2.061, side * 0.567, 0.706), (0.092, 0.225, 0.147), materials["TailLamp"], 0.035, yaw=side * 0.19),
        ])
    return pieces


def lathe_ring(center, radius, depth, segments):
    x, y, z = center
    return [
        (x + radius * cos(2 * pi * index / segments),
         y + depth,
         z + radius * sin(2 * pi * index / segments))
        for index in range(segments)
    ]


def build_wheel(bone, center, materials):
    tyre_profile = (
        (0.20, -0.105), (0.286, -0.106), (0.319, -0.088), (0.324, -0.059),
        (0.324, 0.059), (0.319, 0.088), (0.286, 0.106), (0.20, 0.105),
    )
    tyre = rings("Tyre", [lathe_ring(center, radius, depth, 40) for radius, depth in tyre_profile],
                 materials["Rubber"], bone, smooth=True, closed=False)
    alloy_profile = ((0.205, -0.094), (0.205, 0.094))
    rim = rings("Rim", [lathe_ring(center, radius, depth, 40) for radius, depth in alloy_profile],
                materials["Trim"], bone)
    x, y, z = center
    side = 1 if y > 0 else -1
    face_y = y + side * 0.104
    hub = rings("Hub", [lathe_ring((x, face_y, z), 0.064, depth, 20) for depth in (-0.013, 0.013)],
                materials["Alloy"], bone)
    spokes = []
    for index in range(5):
        angle = index * 2 * pi / 5
        a, b = 0.063, 0.194
        obj = box("Spoke", (x + (a + b) / 2 * cos(angle), face_y, z + (a + b) / 2 * sin(angle)),
                  (b - a + 0.01, 0.027, 0.040), materials["Alloy"], 0.007, bone=bone)
        obj.rotation_euler.y = -angle
        spokes.append(obj)
    lip_profile = ((0.203, -0.013), (0.215, -0.012), (0.215, 0.01), (0.199, 0.011))
    lip = rings("Alloy rim lip", [lathe_ring((x, face_y, z), radius, depth, 40) for radius, depth in lip_profile],
                materials["Alloy"], bone, smooth=True, closed=False)
    return [tyre, rim, hub, lip, *spokes]


def select(objects):
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]


def build_rig(pieces):
    armature = bpy.data.armatures.new("StranciceChassisRig")
    rig = bpy.data.objects.new("Armature", armature)
    bpy.context.collection.objects.link(rig)
    select([rig])
    bpy.ops.object.mode_set(mode="EDIT")
    chassis = armature.edit_bones.new("chassis")
    chassis.head = (0, 0, 0)
    chassis.tail = (0, 0.30, 0)
    for name, center in WHEEL_CENTERS.items():
        wheel = armature.edit_bones.new(name)
        wheel.head = center
        wheel.tail = Vector(center) + Vector((0, 0.20, 0))
        wheel.parent = chassis
    bpy.ops.object.mode_set(mode="OBJECT")

    mesh_data = bpy.data.meshes.new("Prototype hatchback")
    mesh = bpy.data.objects.new("StrancicePrototype", mesh_data)
    bpy.context.collection.objects.link(mesh)
    select([mesh, *pieces])
    bpy.ops.object.join()
    mesh.parent = rig
    armature_modifier = mesh.modifiers.new("Prototype wheel rig", "ARMATURE")
    armature_modifier.object = rig

    assert len(mesh.data.uv_layers) > 0 and not mesh.data.validate()
    assert {group.name for group in mesh.vertex_groups} == {"chassis", *WHEEL_CENTERS}
    assert all(len(vertex.groups) == 1 and vertex.groups[0].weight == 1 for vertex in mesh.data.vertices)
    assert 4.1 < mesh.dimensions.x < 4.4 and 1.8 < mesh.dimensions.y < 2.1 and 1.40 < mesh.dimensions.z < 1.50
    return rig, mesh


def write_engine_loop(path):
    """Synthesize a seamless 900 rpm four-cylinder idle loop without exterior samples."""
    sample_rate = 44100
    duration = 2
    frames = []
    for index in range(sample_rate * duration):
        t = index / sample_rate
        crank = 2 * pi * 15 * t
        # Firing every half turn, with slight alternating exhaust pulse strengths.
        signal = (0.31 * sin(2 * crank) + 0.19 * cos(4 * crank - 0.3)
                  + 0.11 * sin(6 * crank) + 0.065 * cos(8 * crank + 0.7)
                  + 0.06 * sin(crank + 0.8) + 0.02 * sin(15 * crank))
        envelope = 0.91 + 0.035 * sin(pi * t) + 0.03 * cos(3 * pi * t)
        frames.append(struct.pack("<h", round(32767 * signal * envelope)))
    with wave.open(str(path), "wb") as stream:
        stream.setparams((1, 2, sample_rate, len(frames), "NONE", "not compressed"))
        stream.writeframes(b"".join(frames))


def export(directory):
    directory.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    materials = make_materials()
    pieces = build_body(materials)
    for bone, center in WHEEL_CENTERS.items():
        pieces.extend(build_wheel(bone, center, materials))
    rig, mesh = build_rig(pieces)
    select([rig, mesh])
    bpy.ops.export_scene.fbx(
        filepath=str(directory / "SK_StrancicePrototype.fbx"), use_selection=True,
        object_types={"ARMATURE", "MESH"}, axis_forward="-Y", axis_up="Z",
        primary_bone_axis="Y", secondary_bone_axis="X", add_leaf_bones=False,
        apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", bake_anim=False,
        mesh_smooth_type="FACE",
    )
    write_engine_loop(directory / "SW_StrancicePrototypeEngine.wav")
    (directory / "prototype_vehicle_palette.json").write_text(json.dumps(PALETTE, indent=2) + "\n", encoding="utf-8")
    print(f"Prototype FBX, materials and mono 44.1 kHz engine loop written to {directory}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    arguments = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    export(arguments.output.resolve())
