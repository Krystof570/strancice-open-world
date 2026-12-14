"""Import Work assets into the full map without adding another simulation."""

import hashlib

import unreal

from editor_asset_import import fbx_options, import_asset
from import_prototype_vehicle import skeletal_mesh_options
from import_visual import slot_name
from import_work_assets import WorkMaterials
from living_asset_source import ROOT, SOURCE, read
from strancice_materials import load_asset, save_asset
from visual_materials import Palette

DESTINATION = "/Game/Strancice/LivingAssets"
MATERIALS = {
    "Trim": ("#171e20", .54, .02, "Polymer"),
    "Tire": ("#232424", .76, 0, "Tire"),
    "Fabric": ("#3d4245", .69, 0, "Textile"),
    "FabricTrim": ("#656668", .72, 0, "Textile"),
    "Leather": ("#222526", .61, 0, "Polymer"),
}


class LivingAssets:
    def __init__(self, staged):
        self.catalog = read(SOURCE / "catalog.json")
        self.staged = staged
        self.parts = read(staged / "parts.json")
        self.material_sets = {name: WorkMaterials(rows, name) for name, rows in self.parts["materials"].items()}
        textures = {group: {"files": {part: f"Materials/{group}_{part}.png"
                    for part in ("Color", "Roughness", "NormalGL")}}
                    for group in ("Clearcoat", "Polymer", "Textile", "Tire")}
        self.palette = Palette(SOURCE, textures, {slot: row[:3] for slot, row in MATERIALS.items()},
                               root=f"{DESTINATION}/Materials", mapped={slot: row[3] for slot, row in MATERIALS.items()})

    def material(self, slot, paint=None):
        if slot == "PaintBlue" and paint:
            # Use a distinct material slot key so the material graph preserves each authored tint.
            slot = f"FleetPaint_{paint[1:]}"
            self.palette.swatches[slot] = (paint, .265, .60)
            self.palette.mapping[slot] = "Clearcoat"
        return self.palette.material(slot) if slot in self.palette.swatches else None

    def static(self, path, group, paint=None, material_key=None):
        options = fbx_options(import_normals=True)
        options.set_editor_property("import_materials", True)
        mesh = import_asset(path, f"{DESTINATION}/{group}", path.stem, unreal.StaticMesh, options)
        if material_key in self.material_sets:
            self.material_sets[material_key].assign(mesh)
            return mesh
        for index, slot in enumerate(mesh.get_editor_property("static_materials")):
            material = self.material(slot_name(slot), paint)
            if material:
                mesh.set_material(index, material)
        save_asset(mesh)
        return mesh

    def traffic(self):
        meshes = []
        for row in self.catalog["vehicles"]:
            manifest = SOURCE / row["manifest"]
            data = read(manifest)
            mesh = self.static(manifest.parent / data["traffic_static"], f"Traffic/{row['id']}",
                               data["paint_srgb"][data["default_paint"]], row["id"])
            meshes.append(mesh)
        return meshes

    def skeletal(self, directory, levels, group, skeleton=None, morphs=False, material_key=None):
        source = directory / levels[0]["file"]
        options = skeletal_mesh_options()
        options.set_editor_property("create_physics_asset", morphs)
        options.set_editor_property("import_materials", True)
        if skeleton:
            options.set_editor_property("skeleton", skeleton)
        options.get_editor_property("skeletal_mesh_import_data").set_editor_property("import_morph_targets", morphs)
        mesh = import_asset(source, f"{DESTINATION}/{group}", source.stem, unreal.SkeletalMesh, options)
        editor = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
        for index, row in enumerate(levels[1:], 1):
            self.import_lod(editor, mesh, directory / row["file"], index)
        if material_key in self.material_sets:
            self.material_sets[material_key].assign(mesh, skeletal=True)
        save_asset(mesh.get_editor_property("skeleton"))
        save_asset(mesh)
        return mesh

    @staticmethod
    def import_lod(editor, mesh, source, index):
        tag = f"LivingSourceLOD{index}"
        digest = hashlib.sha256(source.read_bytes()).hexdigest()
        if unreal.EditorAssetLibrary.get_metadata_tag(mesh, tag) == digest:
            return
        if editor.import_lod(mesh, index, str(source)) != index:
            raise RuntimeError(f"Unable to import LOD {index} from {source}")
        unreal.EditorAssetLibrary.set_metadata_tag(mesh, tag, digest)

    @staticmethod
    def wheel_class(vehicle, axle, metres):
        folder = f"{DESTINATION}/Vehicles/{vehicle}/Wheels"
        name = f"BP_{vehicle}_{axle}"
        asset = load_asset(folder, name, unreal.Blueprint)
        if asset is None:
            factory = unreal.BlueprintFactory()
            parent = (unreal.StranciceVehicleFrontWheel if axle == "Front" else unreal.StranciceVehicleRearWheel)
            factory.set_editor_property("parent_class", parent.static_class())
            asset = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, folder, unreal.Blueprint, factory)
        wheel_class = unreal.EditorAssetLibrary.load_blueprint_class(f"{folder}/{name}")
        wheel = unreal.get_default_object(wheel_class)
        wheel.modify()
        wheel.set_editor_property("wheel_radius", 100 * metres["tire_radius"])
        wheel.set_editor_property("wheel_width", 100 * metres["tire_width"])
        if axle == "Front":
            wheel.set_editor_property("max_steer_angle", 36.)
        save_asset(asset)
        return wheel_class

    def fleet(self, car):
        for row in self.catalog["vehicles"]:
            name = row["id"]
            manifest = SOURCE / row["manifest"]
            data = read(manifest)
            lods = [{"file": lod["fbx"]} for lod in data["lods"]]
            body = self.skeletal(self.staged / name, lods, f"Vehicles/{name}", morphs=True, material_key=name)
            library = unreal.StranciceMeshImportLibrary
            if not library.validate_fleet_morphs(body, data["morph_targets"], len(lods)):
                raise RuntimeError(f"{name}: the engine did not preserve all morph targets on every LOD")
            hulls = [[unreal.Vector(*point) for point in hull] for hull in self.parts["hulls"][name]]
            if not library.configure_fleet_collision(body, *hulls):
                raise RuntimeError(f"{name}: could not build the two authored Chaos hulls")
            save_asset(body.get_editor_property("physics_asset"))
            metres = data["metres"]
            centers = [unreal.Vector(*data["bones"][bone]["ue_cm"]) for bone in
                       ("wheel_fl", "wheel_fr", "wheel_rl", "wheel_rr")]
            dimensions = unreal.Vector(*(100 * metres[axis] for axis in ("length", "width_body", "height")))
            x, y, z = data["player_driver_eye_blender_m"]
            if not car.register_fleet_model(name, row["title"], body, self.wheel_class(name, "Front", metres),
                                            self.wheel_class(name, "Rear", metres), centers, dimensions,
                                            unreal.Vector(100*x, -100*y, 100*z),
                                            unreal.Vector(*self.parts["driver_seats_cm"][name]),
                                            unreal.Vector(*self.parts["seated_pelvis_cm"])):
                raise RuntimeError(f"{name}: Chaos wheel positions or chassis axes differ from the authored FBX")

    def static_parts(self, name):
        editor = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
        levels = self.parts["parts"][name]
        result = {}
        for part, row in levels[0].items():
            mesh = self.static(self.staged / name / row["file"], f"Parts/{name}", material_key=name)
            for index, level in enumerate(levels[1:], 1):
                if part in level:
                    self.import_lod(editor, mesh, self.staged / name / level[part]["file"], index)
            save_asset(mesh)
            result[part] = mesh, row["ue_cm"]
        return result

    def people(self, art):
        residents = {}
        scales = {}
        skeleton = None
        ordered = sorted(self.catalog["people"], key=lambda row: (row["id"] != "Player_30", row["id"]))
        for row in ordered:
            name = row["id"]
            manifest = SOURCE / row["manifest"]
            data = read(manifest)
            body = self.skeletal(self.staged / "People" / name, data["lod"], f"People/{name}", skeleton=skeleton,
                                 material_key=name)
            expected = {bone: parent or "None" for bone, parent in data["rig_bones"].items()}
            if not unreal.StranciceMeshImportLibrary.validate_character_rig(body, expected):
                raise RuntimeError(f"{name}: imported character hierarchy differs from the Work rig")
            assigned = body.get_editor_property("skeleton")
            if skeleton and assigned.get_path_name() != skeleton.get_path_name():
                raise RuntimeError(f"{name}: FBX did not bind to the shared Player_30 skeleton")
            skeleton = assigned
            residents[name] = body
            scales[name] = data["actor_scale"]

        clips = {}
        for filename in self.catalog["animations"]["files"]:
            source = self.staged / filename
            options = skeletal_mesh_options()
            options.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_ANIMATION)
            options.set_editor_property("import_mesh", False)
            options.set_editor_property("import_animations", True)
            options.set_editor_property("create_physics_asset", False)
            options.set_editor_property("skeleton", skeleton)
            options.get_editor_property("anim_sequence_import_data").set_editor_property("use_default_sample_rate", True)
            clip = import_asset(source, f"{DESTINATION}/People/Animation", source.stem, unreal.AnimSequence, options)
            save_asset(clip)
            clips[source.stem] = clip
        art.set_editor_property("resident_meshes", residents)
        art.set_editor_property("resident_scales", scales)
        art.set_editor_property("resident_clips", clips)

    def audio(self, actor):
        manifest = SOURCE / self.catalog["audio"]["manifest"]
        clips = {}
        for row in read(manifest)["files"]:
            source = manifest.parent / row["file"]
            clip = import_asset(source, f"{DESTINATION}/Audio", source.stem, unreal.SoundWave)
            if not unreal.StranciceMeshImportLibrary.validate_work_sound(clip, row["channels"]):
                raise RuntimeError(f"{source.name}: incompatible sound channels after import")
            clip.set_editor_property("looping", row["playback"] == "loop")
            save_asset(clip)
            clips[source.stem] = clip
        actor.configure_living_bank(clips)

    def bicycles(self, actors):
        routes = read(ROOT / "Unreal/Content/LivingWorld/Routes.json")
        sites = {row["id"]: row for row in routes["sites"]}
        for name, title, site in (("City_Bike", "Městské kolo", "square_edge"),
                                  ("Mountain_Bike", "Horské kolo", "station")):
            parts = self.static_parts(name)
            placement = self.parts.get("bike_placements", {}).get(name)
            point = placement["ue_cm"] if placement else [100 * value for value in sites[site]["nearest_walk"]]
            bike = actors.upsert(f"V061_{name}", unreal.StranciceBicycle, point, placement["yaw"] if placement else 0)
            meshes = {part: row[0] for part, row in parts.items()}
            pivots = {part: unreal.Vector(*row[1]) for part, row in parts.items()}
            if not bike.configure(title, parts["FrontWheel"][1][2], meshes, pivots):
                raise RuntimeError(f"{name}: bicycle frame or body pivots are missing")

    def transit(self, actors):
        routes = read(ROOT / "Unreal/Content/LivingWorld/Routes.json")
        scheduled = {row["id"]: row for row in read(ROOT / "Unreal/Content/LivingWorld/TransitServices.json")["services"]}
        station = next(row["nearest_walk"] for row in routes["sites"] if row["id"] == "station")
        # Use a second inspected walkway node so both boarding prompts have independent reach.
        bus_stop = min((node for node in routes["walk_nodes"]
                        if 5.0 <= sum((a-b)**2 for a, b in zip(node[:2], station[:2])) ** .5 <= 12.0),
                       key=lambda node: sum((a-b)**2 for a, b in zip(node, station)))
        assembly = read(SOURCE / self.catalog["assembly"]["manifest"])["configuration"]
        rows = [("Bus_Pomezi", "Pomezí", bus_stop, [("Bus_Pomezi", [0, 0, 0], 0)]),
                ("Vltava_Unit", "Vltava", station, [
                    ("Vltava_Middle" if row["car"] == "Coach_B" else "Vltava_Head",
                     row["position_ue_cm"], row["yaw_ue_deg"]) for row in assembly])]
        bank = {}
        for key in ("Bus_Pomezi", "Vltava_Head", "Vltava_Middle"):
            bank[key] = self.static_parts(key)
            for name in ("CabinFloor", "Body"):
                mesh = bank[key][name][0]
                if not unreal.StranciceMeshImportLibrary.configure_static_collision(mesh, True):
                    raise RuntimeError(f"{key}: no collision for {name} in the transit preview")
                save_asset(mesh)

        for key, title, source, coaches in rows:
            meshes, closed, opened, collisions, spots = [], [], [], [], []
            exterior = []
            for model, (x, y, z), yaw in coaches:
                # Assembly yaw is deliberately restricted to the authored parallel and reverse orientations.
                if yaw not in {0., 180.}:
                    raise RuntimeError(f"{model}: unsupported rotation in the source formation")
                sign = 1 if yaw == 0 else -1
                data = read(SOURCE / "Transit" / model / "asset.json")
                for part, (mesh, (px, py, pz)) in bank[model].items():
                    if part not in {"CabinFloor", "CabPartition", "Cockpit", "Handrails", "InteriorTrim", "PassengerSeats"}:
                        exterior.append(len(meshes))
                    if part in {"CabinFloor", "Body"}:
                        collisions.append(len(meshes))
                    meshes.append(mesh)
                    center = unreal.Vector(x + px * sign, y + py * sign, z + pz)
                    closed.append(unreal.Transform(location=center, rotation=unreal.Rotator(yaw=yaw)))
                    door = data["door_operations"].get(part)
                    rotation = yaw
                    if door and door["target"] == "hinged":
                        rotation += -78 if part.endswith("_1") else 78
                    if door and door["target"] == "sliding":
                        center = unreal.Vector(center.x + 100 * sign * door["travel_local_x_m"], center.y, center.z)
                    opened.append(unreal.Transform(location=center, rotation=unreal.Rotator(yaw=rotation)))
                floor, offset = bank[model]["CabinFloor"]
                spots.append(unreal.Vector(x, y, z + offset[2] + floor.get_bounding_box().max.z))
            preview = actors.upsert(f"V061_{key}", unreal.StranciceTransitPreview, [100 * value for value in source])
            if not preview.configure(title, meshes, closed, opened, collisions, spots):
                raise RuntimeError(f"{title}: invalid cabin or door placement")
            service = scheduled["bus" if key == "Bus_Pomezi" else "train"]
            points = [unreal.Vector(*(100 * coordinate for coordinate in point)) for point in service["points"]]
            stops = [unreal.Vector(*(100 * coordinate for coordinate in row["ue_m"])) for row in service["stops"]]
            timing = [service[name] for name in ("first_minute", "last_minute", "headway", "travel", "dwell", "intermediate")]
            if not preview.configure_service(service["title"], points, stops, [row["name"] for row in service["stops"]],
                                             timing, exterior, service["ride_enabled"]):
                raise RuntimeError(f"{title}: invalid service path or timetable")

    def facades(self, actors, visual, buildings):
        path = SOURCE / self.catalog["architecture"]["manifest"]
        facade = read(path)
        for row in facade["overlays"]:
            anchor = buildings.get(row["ruian_id"])
            if anchor is None or any(abs(a - b) > .02 for a, b in zip(anchor, row["anchor_ue_cm"], strict=True)):
                raise RuntimeError(f"Facade {row['id']} does not match the Complete World anchor")
            mesh = self.static(path.parent / row["file"], "Architecture/Overlays", material_key="Facades")
            actor = visual.place_mesh(actors, f"V061_Facade_{row['id']}", mesh, anchor, tags=("V061_Facade",))
            actor.set_editor_property("is_spatially_loaded", True)
