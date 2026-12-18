"""Populate the separate V0.4.3 World Partition map from verified local tiles."""
import json
import os
from pathlib import Path
import re
import sys

import unreal

sys.path.insert(0, str(Path(__file__).resolve().parent))
import import_shells
from editor_asset_import import fbx_options, import_asset
from import_prototype_vehicle import import_vehicle, skeletal_mesh_options
from import_visual import VisualAssets, check_bounds, slot_name
from import_life_assets import import_life, life_glass, life_smoke
from import_living_assets import LivingAssets
from prepare_playable import GeneratedActors, MAPS, TAG, spawn_points, spawn_splines
from strancice_materials import save_asset
from visual_materials import MAPPED, Palette

ROOT = Path(__file__).resolve().parents[2]
DELIVERY = ROOT / "Geo/CompleteWorld"
CONTENT = "/Game/Strancice/CompleteWorld"
LEVEL = "/Game/Strancice/Maps/L_Strancice_CompleteWorld"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def palette_for(visual):
    environment = visual.manifest["environment"]
    textures = {}
    for prefix, rows in (("Materials", visual.manifest["textures"]),
                         ("Environment/Materials", environment["textures"])):
        for name, row in rows.items():
            textures[name] = ({"files": {key: f"{prefix}/{value}" for key, value in row["files"].items()}}
                              if "files" in row else {"asset": f"{prefix}/{row['asset']}"})
    colors = {**environment["swatches"], "TerrainLandcover": ("#737257", .89, 0),
              "WorldWater": ("#4e625a", .28, 0)}
    return Palette(ROOT / "Assets/Source", textures, colors, root=f"{CONTENT}/Materials",
                   mapped={**MAPPED, **environment["mapped"]})


def static_mesh(path, record, palette):
    nanite = record.get("layer") == "Rail" and "DriverGlass" not in record.get("materials", [])
    options = fbx_options(nanite=nanite, import_normals=True)
    if record.get("layer") == "Terrain":
        options.get_editor_property("static_mesh_import_data").set_editor_property(
            "vertex_color_import_option", unreal.VertexColorImportOption.REPLACE)
    mesh = import_asset(path, f"{CONTENT}/Meshes/{record.get('layer', 'Foliage')}", "SM_" + path.stem,
                        unreal.StaticMesh, options)
    check_bounds(mesh, record)
    # Keep authored numeric suffixes (e.g. C15_RoofRed_002). Strip only
    # importer-added duplicate suffixes absent from the source manifest.
    expected = set(record.get("materials", ()))
    raw_slots = [slot_name(s) for s in mesh.get_editor_property("static_materials")]
    slots = [s if s in expected else re.sub(r"[._]\d{3}$", "", s) for s in raw_slots]
    if "materials" in record and set(slots) != set(record["materials"]):
        raise RuntimeError(f"{path.name}: FBX material slots {slots} differ from {record['materials']}")
    for index, slot in enumerate(slots):
        mesh.set_material(index, palette.material(slot))
    if record.get("collision") and not unreal.StranciceMeshImportLibrary.configure_static_collision(mesh, True):
        raise RuntimeError(f"{path.name}: could not generate static collision")
    save_asset(mesh)
    return mesh


def import_world(staged, data, actors, palette):
    for record in data["tiles"]:
        layer = record["layer"]
        if layer == "Vltava":
            continue  # The scheduled visual service supplies the rolling stock.
        source = DELIVERY / "SquareFBX" if layer == "Square" else staged
        path = source / record["file"]
        mesh = static_mesh(path, record, palette)
        actor = actors.upsert(f"V043_{path.stem}", unreal.StaticMeshActor, record["anchor_cm"], spatial=True)
        component = actor.static_mesh_component
        component.modify()
        component.set_static_mesh(mesh)
        surface = record.get("surface", layer)
        tags = [TAG, f"V043_{layer}", f"StranciceSurface.{surface}"]
        if layer == "Square":
            tags.append(f"RUIAN_{record['ruian_id']}")
        actor.set_editor_property("tags", tags)
        blocking = record["collision"]
        component.set_collision_profile_name("BlockAll" if blocking else "NoCollision")
        component.set_collision_enabled(unreal.CollisionEnabled.QUERY_AND_PHYSICS if blocking
                                        else unreal.CollisionEnabled.NO_COLLISION)

    prototypes = {name: static_mesh(staged / record["file"], record, palette)
                  for name, record in data["foliage_models"].items()}
    for group in data["foliage"]:
        x, y = group["cell"]
        name = group["model"]
        origin = group["anchor_cm"]
        actor = actors.upsert(f"V043_Foliage_{name}_{x:02}_{y:02}", unreal.StranciceFoliageCell, origin, spatial=True)
        transforms = [unreal.Transform(location=unreal.Vector(*(a - b for a, b in zip(point, origin))),
                                       rotation=unreal.Rotator(yaw=yaw), scale=unreal.Vector(scale, scale, scale))
                      for point, yaw, scale in group["transforms"]]
        if actor.configure(prototypes[name], transforms) != len(transforms):
            raise RuntimeError(f"{name}, cell {x}/{y}: HISM placement count differs")
        actor.set_editor_property("tags", [TAG, "V043_Foliage"])


def prepare_ik_rig(mesh, content):
    path = f"{CONTENT}/Player"
    required = ("IKRigDefinition", "IKRigDefinitionFactory", "IKRigController")
    if not all(hasattr(unreal, name) for name in required):
        unreal.log_warning("IK Rig Python tools are unavailable. Use content.json to prepare the player retarget chains.")
        return
    rig = unreal.EditorAssetLibrary.load_asset(f"{path}/IK_Strancice_Player")
    if rig is None:
        rig = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
            "IK_Strancice_Player", path, unreal.IKRigDefinition, unreal.IKRigDefinitionFactory())
    if not rig:
        raise RuntimeError("Could not create the player IK Rig")
    controller = unreal.IKRigController.get_controller(rig)
    controller.set_skeletal_mesh(mesh)
    controller.set_retarget_root(content["retarget_root"])
    existing = {str(chain.chain_name) for chain in controller.get_retarget_chains()}
    for name, (first, last) in content["chains"].items():
        if name not in existing and str(controller.add_retarget_chain(name, first, last, "None")) != name:
            raise RuntimeError(f"Unable to create player retarget chain {name}")
    save_asset(rig)


def player_and_audio(staged, actors, car):
    content = read(staged / "content.json")
    path = f"{CONTENT}/Player"
    source = DELIVERY / "Player" / content["rig"]["file"]
    options = skeletal_mesh_options()
    options.set_editor_property("create_physics_asset", False)
    options.set_editor_property("import_materials", True)
    mesh = import_asset(source, path, source.stem, unreal.SkeletalMesh, options)
    parents = {name: parent or "None" for name, parent in content["rig"]["bone_parents"].items()}
    if not unreal.StranciceMeshImportLibrary.validate_character_rig(mesh, parents):
        raise RuntimeError("Player FBX did not produce the authored 23-bone hierarchy")
    position = actors.current["PlayerStart_Namesti"].get_actor_location()
    settings = actors.upsert("V043_PlayerVisual", unreal.StrancicePlayerVisual, (position.x, position.y, position.z))
    settings.set_editor_property("body", mesh)
    anim_path = f"{path}/ABP_StrancicePlayer"
    if unreal.EditorAssetLibrary.does_asset_exist(anim_path):
        settings.set_editor_property("retargeted_animation", unreal.EditorAssetLibrary.load_blueprint_class(anim_path))
    else:
        settings.set_editor_property("retargeted_animation", None)
    save_asset(mesh.get_editor_property("skeleton"))
    save_asset(mesh)
    prepare_ik_rig(mesh, content)

    sounds = []
    for row in content["audio"]:
        source = staged / "Audio" / row["file"]
        sound = import_asset(source, f"{CONTENT}/Audio", source.stem, unreal.SoundWave)
        sound.set_editor_property("looping", True)
        sound.set_editor_property("virtualization_mode", unreal.VirtualizationMode.PLAY_WHEN_SILENT)
        save_asset(sound)
        sounds.append(sound)
    if not car.configure_vehicle_loops(sounds):
        raise RuntimeError("Expected eight valid mono Lípa loops")
    return settings


def main():
    saved = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir())) / "Strancice"
    marker = saved / "complete_import.ok"
    marker.unlink(missing_ok=True)
    level = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if not level.load_level(LEVEL):
        raise RuntimeError(f"Generate {LEVEL} with the terrain commandlet first")
    world_context = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    unreal.SystemLibrary.execute_console_command(world_context, "Interchange.FeatureFlags.Import.FBX 0")
    staged = saved / "CompleteWorld"
    data = read(staged / "world.json")
    world = read(saved / "Geo/world_import.json")
    if data["world_m"] != 2016 or len(data["buildings"]) != 959:
        raise RuntimeError("Unexpected Complete World geographic contract")
    actors = GeneratedActors()
    visual = VisualAssets(saved / "Visual")
    import_world(staged, data, actors, palette_for(visual))
    import_shells.run(save_level=False, level=LEVEL, visible=False)

    prototype, _ = import_vehicle(saved)
    minimap = import_asset(saved / "Geo/T_StranciceMinimap.png", MAPS, "T_StranciceMinimap", unreal.Texture2D)
    save_asset(minimap)
    spawn_splines(world["splines"], actors)
    spawn_points(world["placements"], actors)
    witnesses = next(row for row in world["placements"] if row["name"] == "Info_Namesti")
    witness = actors.upsert("V06_SquareWitness", unreal.StranciceInformationPoint, witnesses["location_cm"])
    witness.set_editor_property("tags", ["StranciceGeneratedPlayable", "LifePoliceWitness"])
    witness.set_editor_property("point_name", "Fiktivní policejní dohled")
    witness.set_editor_property("description", "Herní kontrolní bod. Událost vyžaduje viditelné jedoucí vozidlo.")
    car = actors.current["Car"]
    try:
        visual.apply_vehicle(car, prototype, damage_source=ROOT / "Assets/StranciceLife/Damage/SK_Lipa_16_Damage.fbx")
    except RuntimeError as error:
        unreal.log_warning(f"V0.6 damage mesh failed checks, using the established Lípa mesh: {error}")
        visual.apply_vehicle(car, prototype)
    visual.environment.place_cabin(actors, car)
    eye = visual.environment.manifest["driver_eye_cm"]
    if not car.configure_cabin_view(unreal.Vector(*eye), life_glass()):
        raise RuntimeError("The installed Lípa mesh does not have a compatible glass slot")
    car.set_life_smoke_material(life_smoke())
    import_life(saved / "Life", actors, visual)
    visual.place_audio(actors)
    art = player_and_audio(staged, actors, car)
    living = LivingAssets(saved / "LivingAssets")
    art.set_editor_property("traffic_meshes", living.traffic())
    living.facades(actors, visual, data["buildings"])
    living.static_parts("FacadeKit")
    living.fleet(car)
    living.people(art)
    living.audio(actors.current["Visual_WorldAudio"])
    living.bicycles(actors)
    living.transit(actors)
    preview = os.environ.get("STRANCICE_V075_VISUAL", "").strip().upper()
    if preview:
        from digital_twin_preview import place
        place(actors, static_mesh, Palette, TAG, preview)
    actors.remove_stale()
    if not level.save_current_level() or not unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True):
        raise RuntimeError("Unable to save the complete map and its external actors")
    marker.write_text(LEVEL + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
