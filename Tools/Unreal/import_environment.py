"""Populate the V0.4.2 art layer without changing baseline collision or anchors."""

import math
from pathlib import Path

import unreal

from editor_asset_import import import_asset
from strancice_materials import save_asset
from visual_materials import Palette

SOURCE = Path(__file__).resolve().parents[2] / "Assets/Source/Environment"
TAG = "StranciceEnvironment042"
AUDIO = "/Game/Strancice/Visual/Environment/Audio"


class EnvironmentAssets:
    def __init__(self, visual, manifest):
        self.visual = visual
        self.manifest = manifest
        self.palette = Palette(SOURCE / "Materials", manifest["textures"], manifest["swatches"],
                               root="/Game/Strancice/Visual/Environment/Materials", mapped=manifest["mapped"])

    def import_meshes(self):
        records = self.manifest["meshes"]
        lod_files = {record["lod1"] for record in records.values() if "lod1" in record}
        meshes = {}
        for key, record in records.items():
            if key in lod_files:
                continue
            path = Path(key)
            # The fixed opaque railway meshes are dense. Trees keep their authored two-level LODs.
            nanite = path.stem in {"Station_Track", "Station_Platform"}
            mesh = self.visual.static_mesh(SOURCE / path, record, f"Environment/{path.parent.as_posix()}",
                                           nanite=nanite, material_for=self.palette.material)
            if "lod1" in record:
                self.visual.add_lod(mesh, SOURCE / record["lod1"])
            meshes[key] = mesh
        return meshes

    def place(self, actors, car):
        meshes = self.import_meshes()
        for label, place in self.manifest["placements"].items():
            scale = (place.get("scale", 1.0),) * 3
            yaw = place.get("yaw", 0)
            actor = self.visual.place_mesh(actors, f"V042_{label}", meshes[place["mesh"]], place["position_cm"],
                                           yaw=yaw, scale=scale, tags=(TAG, *place.get("tags", [])))
            if "normal" in place:
                z = unreal.Vector(*place["normal"])
                angle = math.radians(yaw)
                x = unreal.Vector(math.cos(angle), math.sin(angle), 0)
                actor.set_actor_rotation(unreal.MathLibrary.make_rot_from_zx(z, x), True)

        self.place_cabin(actors, car, meshes)
        ambient = None
        for record in self.manifest["audio"]:
            file = self.visual.staged / "EnvironmentAudio" / record["file"]
            sound = import_asset(file, AUDIO, file.stem, unreal.SoundWave)
            sound.set_editor_property("looping", bool(record["loop"]))
            save_asset(sound)
            if file.stem == "Forest_Wind_Birdsong":
                ambient = sound
        if ambient is None:
            raise RuntimeError("The V0.4.2 ambient loop was not imported")
        return ambient

    def place_cabin(self, actors, car, meshes=None):
        if meshes is None:
            meshes = {}
            for part in self.manifest["cabin_parts"]:
                key = part["mesh"]
                path = Path(key)
                meshes[key] = self.visual.static_mesh(
                    SOURCE / path, self.manifest["meshes"][key], f"Environment/{path.parent.as_posix()}",
                    material_for=self.palette.material)
        eye = self.manifest["driver_eye_cm"]
        if not car.configure_cabin_view(unreal.Vector(*eye), self.palette.material("DriverGlass")):
            raise RuntimeError("The installed Lípa mesh does not have the GlassDark slot")
        location = car.get_actor_location()
        position = (location.x, location.y, location.z)
        chassis = car.get_editor_property("mesh")
        for part in self.manifest["cabin_parts"]:
            label = f"V042_Cabin_{Path(part['mesh']).stem}"
            actor = self.visual.place_mesh(actors, label, meshes[part["mesh"]], position, tags=(TAG, "LipaCabin"))
            actor.static_mesh_component.set_mobility(unreal.ComponentMobility.MOVABLE)
            keep = unreal.AttachmentRule.KEEP_WORLD
            if actor.get_attach_parent_actor() != car and not actor.attach_to_component(chassis, "chassis", keep, keep, keep, False):
                raise RuntimeError(f"Unable to attach {label} to the chassis")
            actor.get_root_component().set_relative_location_and_rotation(
                unreal.Vector(*part["pivot_cm"]), unreal.Rotator(), False, True)
