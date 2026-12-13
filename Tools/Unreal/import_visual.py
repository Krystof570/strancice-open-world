"""Import and place the supplied visual assets without assigning gameplay collision."""

import hashlib
import json
from pathlib import Path

import unreal

from editor_asset_import import fbx_options, import_asset
import import_shells
from import_prototype_vehicle import skeletal_mesh_options
from strancice_materials import save_asset
from visual_materials import Palette

SOURCE = Path(__file__).resolve().parents[2] / "Assets/Source"
ROOT = "/Game/Strancice/Visual"


def slot_name(slot):
    name = str(slot.get_editor_property("imported_material_slot_name"))
    return str(slot.get_editor_property("material_slot_name")) if name == "None" else name


def check_bounds(mesh, record):
    box = mesh.get_bounding_box()
    rmin, rmax = record["blender_bounds_m"]
    expected = ((100 * rmin[0], -100 * rmax[1], 100 * rmin[2]),
                (100 * rmax[0], -100 * rmin[1], 100 * rmax[2]))
    values = [(v.x, v.y, v.z) for v in (box.min, box.max)]
    error = max(abs(a - b) for lo, hi in zip(expected, values) for a, b in zip(lo, hi))
    if error > 3:
        raise RuntimeError(f"{mesh.get_name()}: imported bounds {values} differ from {expected}")
    unreal.log(f"{mesh.get_name()}: local bounds delta {error:.3f} cm")


def set_tags(actor, *extra):
    actor.set_editor_property("tags", ["StranciceGeneratedPlayable", *extra])


class VisualAssets:
    def __init__(self, staged):
        self.staged = staged
        self.manifest = json.loads((staged / "visual_import.json").read_text(encoding="utf-8"))
        self.palette = Palette(SOURCE / "Materials", self.manifest["textures"], self.manifest["swatches"])
        self.environment = None
        if "environment" in self.manifest:
            from import_environment import EnvironmentAssets

            self.environment = EnvironmentAssets(self, self.manifest["environment"])
        self.mesh_editor = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
        world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
        unreal.SystemLibrary.execute_console_command(world, "Interchange.FeatureFlags.Import.FBX 0")
        if unreal.SystemLibrary.get_console_variable_int_value("Interchange.FeatureFlags.Import.FBX") != 0:
            raise RuntimeError("Visual FBX import needs the legacy FBX importer")

    def material(self, slot):
        return self.palette.material(slot)

    def static_mesh(self, file, record, directory, *, nanite=False, material_for=None):
        mesh = import_asset(file, f"{ROOT}/{directory}", f"SM_{file.stem}", unreal.StaticMesh,
                            fbx_options(nanite=nanite, import_normals=True))
        check_bounds(mesh, record)
        if self.mesh_editor.get_num_uv_channels(mesh, 0) < 1:
            raise RuntimeError(f"{file.name}: missing authored UV0")
        slots = [slot_name(s) for s in mesh.get_editor_property("static_materials")]
        if set(slots) != set(record["materials"]):
            raise RuntimeError(f"{file.name}: material slots {slots}, expected {record['materials']}")
        for index, name in enumerate(slots):
            material = (material_for or self.material)(name)
            if mesh.get_material(index) != material:
                mesh.set_material(index, material)
        save_asset(mesh)
        return mesh

    def place_mesh(self, actors, label, mesh, point, yaw=0, scale=(1, 1, 1), tags=()):
        actor = actors.upsert(label, unreal.StaticMeshActor, point, yaw)
        actor.set_actor_scale3d(unreal.Vector(*scale))
        measured = actor.get_actor_location()
        if max(abs(a - b) for a, b in zip(point, (measured.x, measured.y, measured.z))) > .2:
            raise RuntimeError(f"{label}: the editor did not place the actor at its authored anchor")
        set_tags(actor, *tags)
        component = actor.static_mesh_component
        component.modify()
        component.set_static_mesh(mesh)
        component.set_collision_profile_name("NoCollision")
        component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        return actor

    def place_landmarks(self, actors):
        for record in self.manifest["landmarks"]:
            folder = SOURCE / "Landmarks" / record["key"]
            prefix = f"Landmark_{record['asset_id']}"
            entries = [(record["fbx"], record)] + [(part["file"], part) for part in record["parts"]]
            for index, (filename, entry) in enumerate(entries):
                mesh = self.static_mesh(folder / filename, entry, "Landmarks",
                                        nanite=index == 0 and entry["triangles"] >= 12000)
                self.place_mesh(actors, prefix if index == 0 else f"{prefix}_{Path(filename).stem}",
                                mesh, record["anchor_ue_cm"], tags=("LandmarkExterior" if index == 0 else "LandmarkPart",
                                                                 f"RUIAN_{record['ruian_id']}"))
            unreal.log(f"{prefix}: pivot relative to R16 {record['pivot_ground_difference_cm']:+.1f} cm, "
                       f"foundation lower bounds relative to terrain at pivot "
                       f"{record['foundation_bounds_vs_pivot_ground_cm']:+.1f} cm")

    def place_trees(self, actors):
        folder = SOURCE / "Vegetation"
        models = {}
        for name, record in self.manifest["trees"].items():
            main, lod = record["variants"]
            mesh = self.static_mesh(folder / main["file"], main, "Vegetation")
            self.add_lod(mesh, folder / lod["file"])
            models[name] = mesh
        for record in self.manifest["tree_positions"]:
            evidence = "MappedTrunk" if record["placement_confidence"] == "OSM mapped trunk" else "EstimatedTree"
            self.place_mesh(actors, f"Tree_{record['id']}", models[record["model"]], record["ue_cm"],
                            scale=record["scale"], tags=(evidence,))

    def add_lod(self, mesh, lodfile):
        digest = hashlib.sha256(lodfile.read_bytes()).hexdigest()
        if (self.mesh_editor.get_lod_count(mesh) != 2 or
                unreal.EditorAssetLibrary.get_metadata_tag(mesh, "StranciceLOD1Hash") != digest):
            if self.mesh_editor.import_lod(mesh, 1, str(lodfile)) != 1:
                raise RuntimeError(f"{lodfile}: unable to import authored LOD1")
            unreal.EditorAssetLibrary.set_metadata_tag(mesh, "StranciceLOD1Hash", digest)
        if self.mesh_editor.get_lod_count(mesh) != 2:
            raise RuntimeError(f"{lodfile}: expected LOD0 and LOD1")
        save_asset(mesh)

    def place_furniture(self, actors):
        folder = SOURCE / "Furniture"
        catalog = self.manifest["furniture"]
        meshes = {name: self.static_mesh(folder / record["file"], record, "Furniture") for name, record in catalog.items()}
        for record in self.manifest["furniture_positions"]:
            evidence = "MappedFurniture" if record["license"] == "ODbL-1.0" else "EstimatedFurniture"
            self.place_mesh(actors, f"Furniture_{record['id']}", meshes[record["model"]], record["ue_cm"],
                            yaw=record["yaw_ue"], tags=(evidence,))

    def apply_vehicle(self, car, prototype, damage_source=None):
        record = self.manifest["vehicle"]
        file = damage_source or SOURCE / "Vehicles/Lipa_16" / record["fbx"]
        options = skeletal_mesh_options()
        options.set_editor_property("create_physics_asset", False)
        if damage_source:
            options.get_editor_property("skeletal_mesh_import_data").set_editor_property("import_morph_targets", True)
        mesh = import_asset(file, f"{ROOT}/Vehicles", file.stem, unreal.SkeletalMesh, options)
        slots = list(mesh.get_editor_property("materials"))
        if {slot_name(s) for s in slots} != set(record["materials"]):
            raise RuntimeError(f"{file.name}: visual car material slots do not match the delivery")
        for slot in slots:
            slot.set_editor_property("material_interface", self.material(slot_name(slot)))
        mesh.set_editor_property("materials", slots)
        skeleton = mesh.get_editor_property("skeleton")
        if not skeleton:
            raise RuntimeError("Lipa skeletal import did not produce a skeleton")
        save_asset(skeleton)
        save_asset(mesh)
        if not car.set_visual_body(mesh, prototype.get_editor_property("physics_asset")):
            raise RuntimeError("Lipa failed the existing Chaos chassis and four wheel reference-pose checks")

    def place_audio(self, actors, environment_ambient=None):
        ambient = None
        steps = {"Asphalt": [], "Gravel": []}
        for record in self.manifest["audio"]:
            file = self.staged / "Audio" / record["file"]
            sound = import_asset(file, f"{ROOT}/Audio", file.stem, unreal.SoundWave)
            looping = bool(record["loop"])
            sound.set_editor_property("looping", looping)
            save_asset(sound)
            if looping:
                ambient = sound
            else:
                steps[file.stem.split("_")[1]].append(sound)
        if ambient is None or any(len(clips) != 4 for clips in steps.values()):
            raise RuntimeError("Missing world ambience or footstep assets")
        actor = actors.upsert("Visual_WorldAudio", unreal.StranciceWorldAudio, (90300, 104300, 0))
        actor.configure(environment_ambient or ambient, steps["Asphalt"], steps["Gravel"])
        if not actor.has_complete_audio():
            raise RuntimeError("The editor did not preserve the audio clip channel layout")

    def place(self, actors, prototype):
        shells = json.loads((self.staged / "building_shells.json").read_text(encoding="utf-8"))
        import_shells.run(save_level=False, level="/Game/Strancice/Maps/L_Strancice_VisualTest",
                          assets=self.staged / "Background", expected_objects={f"SO_{row['id']}" for row in shells})
        self.place_landmarks(actors)
        self.place_trees(actors)
        self.place_furniture(actors)
        car = actors.current["Car"]
        self.apply_vehicle(car, prototype)
        environment_ambient = self.environment.place(actors, car) if self.environment else None
        self.place_audio(actors, environment_ambient)
