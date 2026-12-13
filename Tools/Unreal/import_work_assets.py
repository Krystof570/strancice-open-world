"""Install Work assets and bind them to the complete map's existing actors."""
import json
from pathlib import Path
import re

import unreal

from editor_asset_import import fbx_options, import_asset
from import_life_assets import hex_color, life_glass, life_smoke
from import_prototype_vehicle import skeletal_mesh_options
from import_visual import slot_name
from prepare_playable import TAG
from strancice_materials import create_asset, load_asset, save_asset
from visual_materials import GRAPH, PROP, REVISION, Palette, connect, finish, linear, node

ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/"Assets/Source/LivingWorld"
DEST="/Game/Strancice/Work"
WHEELS=("wheel_fl","wheel_fr","wheel_rl","wheel_rr")
LIGHTS={"Headlight","Taillight","Amber","Matrix","LED_Interior","Readout"}


def vector(values):
    return unreal.Vector(*values)


class WorkMaterials:
    def __init__(self, rows, group):
        colors={key:(hex_color(row["color"]),row["roughness"],row["metallic"]) for key,row in rows.items()}
        if "PaintBlue" in colors:
            colors["BodyPaint"]=colors.pop("PaintBlue")
        textures={key:{"files":row["files"]} for key,row in rows.items()
                  if {"Color","Roughness"} <= row["files"].keys()}
        mapped={"BodyPaint" if key=="PaintBlue" else key:key for key in textures}
        self.palette=Palette(SOURCE,textures,colors,root=f"{DEST}/Materials/{group}",mapped=mapped)
        self.glass=None

    def assign(self, asset, *, skeletal=False, vehicle=False):
        prop="materials" if skeletal else "static_materials"
        slots=list(asset.get_editor_property(prop))
        for index, slot in enumerate(slots):
            name=re.sub(r"[._]\d{3}$","",slot_name(slot))
            if name=="GlassDark" and vehicle:
                self.glass=self.glass or life_glass()
                mat=self.glass
            else:
                key="BodyPaint" if name=="PaintBlue" else name
                if key not in self.palette.swatches:
                    raise RuntimeError(f"Unknown Work material {name} in {asset.get_name()}")
                mat=self.palette.material(key)
                revision=unreal.EditorAssetLibrary.get_metadata_tag(mat,REVISION)
                if name in LIGHTS and unreal.EditorAssetLibrary.get_metadata_tag(mat,"WorkEmissive")!=revision:
                    brightness=node(mat,unreal.MaterialExpressionScalarParameter,(-700,460),
                                    parameter_name="WorkLight",default_value=.55 if name not in ("Amber",) else .0)
                    tint=node(mat,unreal.MaterialExpressionConstant3Vector,(-500,460),
                              constant=linear(self.palette.swatches[key][0]))
                    result=node(mat,unreal.MaterialExpressionMultiply,(-280,460))
                    connect(tint,result,"A")
                    connect(brightness,result,"B")
                    finish(result,PROP.MP_EMISSIVE_COLOR)
                    GRAPH.recompile_material(mat)
                    unreal.EditorAssetLibrary.set_metadata_tag(mat,"WorkEmissive",revision)
                    save_asset(mat)
            if skeletal:
                slot.set_editor_property("material_interface",mat)
            else:
                asset.set_material(index,mat)
        if skeletal:
            asset.set_editor_property("materials",slots)
        save_asset(asset)


def import_lod(asset, src, index, subsystem):
    import hashlib
    digest=hashlib.sha256(src.read_bytes()).hexdigest()
    key=f"WorkLOD{index}"
    if unreal.EditorAssetLibrary.get_metadata_tag(asset,key)==digest:
        return
    if subsystem.import_lod(asset,index,str(src))!=index:
        raise RuntimeError(f"Could not import LOD{index} from {src}")
    unreal.EditorAssetLibrary.set_metadata_tag(asset,key,digest)


def skeletal(staged, rows, folder, materials, *, skeleton=None, morphs=False):
    first=staged/(rows[0].get("fbx") or rows[0]["file"])
    options=skeletal_mesh_options()
    options.set_editor_property("create_physics_asset",morphs)
    if skeleton:
        options.set_editor_property("skeleton",skeleton)
    options.get_editor_property("skeletal_mesh_import_data").set_editor_property("import_morph_targets",morphs)
    asset=import_asset(first,folder,first.stem.removesuffix("_LOD0"),unreal.SkeletalMesh,options)
    subsystem=unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
    for index,row in enumerate(rows[1:],1):
        import_lod(asset,staged/(row.get("fbx") or row["file"]),index,subsystem)
    materials.assign(asset,skeletal=True,vehicle=morphs)
    return asset


def static(src, folder, name, materials, lods=()):
    asset=import_asset(src,folder,name,unreal.StaticMesh,fbx_options(import_normals=True))
    subsystem=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    for index,path in lods:
        import_lod(asset,path,index,subsystem)
    materials.assign(asset)
    return asset


def wheel_blueprint(folder,name,parent,radius,width):
    blueprint=load_asset(folder,name,unreal.Blueprint)
    if not blueprint:
        factory=unreal.BlueprintFactory()
        factory.set_editor_property("parent_class",parent)
        blueprint=create_asset(name,unreal.Blueprint,factory,folder)
    cls=blueprint.generated_class()
    if not cls:
        unreal.BlueprintEditorLibrary.compile_blueprint(blueprint)
        cls=blueprint.generated_class()
    defaults=unreal.get_default_object(cls)
    defaults.modify()
    defaults.set_editor_property("wheel_radius",radius)
    defaults.set_editor_property("wheel_width",width)
    save_asset(blueprint)
    return cls


def import_vehicles(staged,data):
    results={}
    for name,row in data.items():
        dest=f"{DEST}/Vehicles/{name}"
        materials=WorkMaterials(row["palette"],name)
        body=skeletal(staged,row["lods"],dest,materials,morphs=True)
        checks=unreal.StranciceMeshImportLibrary
        if not checks.validate_work_morphs(body,row["morph_targets"],3):
            raise RuntimeError(f"{name}: 12 morphs must be available on all three Unreal LODs")
        centers=[vector(x["center"]) for x in row["collision"]]
        sizes=[vector(x["size"]) for x in row["collision"]]
        if not checks.configure_work_vehicle_physics(body,centers,sizes):
            raise RuntimeError(f"{name}: could not build the two-element chassis")
        save_asset(body.get_editor_property("physics_asset"))
        save_asset(body.get_editor_property("skeleton"))
        save_asset(body)
        traffic=static(SOURCE/row["traffic"],dest,f"SM_{name}_Traffic",materials)
        info=unreal.StranciceWorkVehicle()
        dimensions=row["metres"]
        eye=row["player_driver_eye_blender_m"]
        radius=dimensions["tire_radius"]*100
        width=dimensions["tire_width"]*100
        front=wheel_blueprint(dest,"BP_FrontWheel",unreal.StranciceVehicleFrontWheel,radius,width)
        rear=wheel_blueprint(dest,"BP_RearWheel",unreal.StranciceVehicleRearWheel,radius,width)
        values={"body":body,"traffic":traffic,"wheel_centers":[vector(row["bones"][wheel]["ue_cm"]) for wheel in WHEELS],
                "body_size":vector([dimensions[key]*100 for key in ("length","width_body","height")]),
                "driver_eye":vector([100*eye[0],-100*eye[1],100*eye[2]]),
                "wheel_radius":radius,"wheel_width":width,
                "driver_seat":vector(row["driver_seat_cm"]),"front_wheel":front,"rear_wheel":rear}
        for key,value in values.items():
            info.set_editor_property(key,value)
        results[name]=info
    return results


def import_people(staged, data):
    people={}
    scales={}
    skeleton=None
    for name in ("Player_30",*sorted(set(data)-{"Player_30"})):
        row=data[name]
        dest=f"{DEST}/People/{name}"
        body=skeletal(staged,row["lod"],dest,WorkMaterials(row["palette"],name),skeleton=skeleton)
        actual_skeleton=body.get_editor_property("skeleton")
        skeleton=skeleton or actual_skeleton
        parents={bone:parent or "None" for bone,parent in row["rig_bones"].items()}
        if actual_skeleton!=skeleton or not unreal.StranciceMeshImportLibrary.validate_character_rig(body,parents):
            raise RuntimeError(f"{name}: incompatible resident skeleton")
        people[name]=body
        scales[name]=row["actor_scale"]
    save_asset(skeleton)
    clips={}
    for name in data["Player_30"]["actions"]:
        options=skeletal_mesh_options()
        for key,value in {"mesh_type_to_import":unreal.FBXImportType.FBXIT_ANIMATION,"import_mesh":False,
                          "import_animations":True,"create_physics_asset":False,"skeleton":skeleton}.items():
            options.set_editor_property(key,value)
        file=staged/f"AS_{name}.fbx"
        clip=import_asset(file,f"{DEST}/People/Animation",file.stem,unreal.AnimSequence,options)
        if clip.get_editor_property("skeleton")!=skeleton or clip.get_play_length()<=0:
            raise RuntimeError(f"{name}: missing animation data")
        save_asset(clip)
        clips[name]=clip
    return people,scales,clips


def import_sounds(rows):
    results={}
    for row in rows:
        path=SOURCE/row["source"]
        clip=import_asset(path,f"{DEST}/Audio",f"SW_{path.stem}",unreal.SoundWave)
        clip.set_editor_property("looping",row["playback"]=="loop")
        if row["playback"]=="loop":
            clip.set_editor_property("virtualization_mode",unreal.VirtualizationMode.PLAY_WHEN_SILENT)
        if not unreal.StranciceMeshImportLibrary.validate_work_sound(clip,row["channels"]):
            raise RuntimeError(f"{path.name}: audio channel count changed")
        save_asset(clip)
        results[path.stem]=clip
    return results


def world_mesh(actors, label, asset, position, yaw=0):
    actor=actors.upsert(label,unreal.StaticMeshActor,position,yaw,spatial=True)
    actor.set_editor_property("tags",[TAG,"V061_Work"])
    component=actor.static_mesh_component
    component.modify()
    component.set_static_mesh(asset)
    component.set_collision_profile_name("NoCollision")
    component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    return actor


def import_world_models(data,actors):
    facade_materials=WorkMaterials(data["facade_palette"],"Facades")
    for row in data["facades"]["overlays"]:
        src=SOURCE/"Architecture"/row["file"]
        asset=static(src,f"{DEST}/Facades",src.stem,facade_materials)
        world_mesh(actors,f"V061_Facade_{row['id']}",asset,row["anchor_ue_cm"])
    props={}
    for name,row in data["bikes"].items():
        levels=row["lods"]
        props[name]=static(SOURCE/levels[0]["source"],f"{DEST}/Props",f"SM_{name}",
                           WorkMaterials(row["palette"],name),
                           [(i,SOURCE/item["source"]) for i,item in enumerate(levels[1:],1)])
    for name,row in data["bike_placements"].items():
        world_mesh(actors,f"V061_{name}",props[name],row["ue_cm"],row["yaw"])
    return props


def import_transit(staged, data):
    results={}
    for name,row in data.items():
        materials=WorkMaterials(row["palette"],name)
        for part,first in row["lod"][0]["parts_export"].items():
            levels=[(index,staged/lod["parts_export"][part]["file"]) for index,lod in enumerate(row["lod"][1:],1)
                    if part in lod["parts_export"]]
            results[f"{name}_{part}"]=static(staged/first["file"],f"{DEST}/Transit/{name}",
                                             f"SM_{name}_{part}",materials,levels)
    return results


def install(staged, actors, car, world):
    unreal.SystemLibrary.execute_console_command(world,"Interchange.FeatureFlags.Import.FBX 0")
    data=json.loads((staged/"work.json").read_text(encoding="utf-8"))
    vehicles=import_vehicles(staged,data["vehicles"])
    people,scales,clips=import_people(staged,data["residents"])
    sounds=import_sounds(data["audio"])
    transit=import_transit(staged,data["transit"])
    props=import_world_models(data,actors)
    pivots={f"{kind}_{part}":vector(info["ue_cm"]) for kind,row in data["transit"].items()
            for part,info in row["lod"][0]["parts_export"].items()}
    unit=data["assembly"]["configuration"]
    assembly=[unreal.Transform(location=vector(row["position_ue_cm"]),rotation=unreal.Rotator(yaw=row["yaw_ue_deg"]))
              for row in unit]
    name="DA_StranciceWork"
    content=load_asset(DEST,name,unreal.StranciceWorkContent)
    if not content:
        factory=unreal.DataAssetFactory()
        factory.set_editor_property("data_asset_class",unreal.StranciceWorkContent)
        content=create_asset(name,unreal.StranciceWorkContent,factory,DEST)
    glass=life_glass()
    for key,value in {"vehicles":vehicles,"residents":people,"resident_scales":scales,"animations":clips,
                      "sounds":sounds,"transport_parts":transit,"transport_pivots":pivots,"vltava_assembly":assembly,
                      "rail_gauge_mm":data["assembly"]["nominal_track_gauge_mm"],"props":props,"vehicle_glass":glass,
                      "seated_pelvis":vector(data["residents"]["Player_30"]["seated_pelvis_cm"])}.items():
        content.set_editor_property(key,value)
    save_asset(content)
    for model in vehicles:
        if not car.configure_work_vehicle(content,model):
            raise RuntimeError(f"{model} failed the Chaos reference chassis checks")
    if not car.configure_work_vehicle(content,"Jiskra_City"):
        raise RuntimeError("The installed Jiskra City failed the existing Chaos reference chassis checks")
    car.set_life_smoke_material(life_smoke())
    audio=actors.upsert("Visual_WorldAudio",unreal.StranciceWorldAudio,(90300,104300,0))
    audio.configure_work_audio(content)
    player_start=actors.current["PlayerStart_Namesti"].get_actor_location()
    player=actors.upsert("V043_PlayerVisual",unreal.StrancicePlayerVisual,(player_start.x,player_start.y,player_start.z))
    player.set_editor_property("work_content",content)
    unreal.log(f"V0.6.1 Work: {len(vehicles)} vehicles, {len(people)} residents, {len(clips)} clips, "
               f"{len(sounds)} sounds, {len(transit)} transit parts, {len(props)} bicycles")
    return content
