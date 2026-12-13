"""Generate and validate the index of the delivered Living World asset files."""
import argparse
import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3] / "Assets/Source/LivingWorld"
CATEGORIES = ("Vehicles","People","Transit","Props")


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def existing(path):
    assert path.is_file(),path
    return path.relative_to(ROOT).as_posix()


def model_record(spec):
    data=load(spec)
    folder=spec.parent
    name=folder.name
    levels=data.get("lods",data.get("lod"))
    exports=[existing(folder / (x.get("fbx") or x["file"])) for x in levels]
    for key in ("traffic_static","collision_guide"):
        if key in data:
            exports.append(existing(folder/data[key]))
    prefix="Resident_" if folder.parent.name=="People" else ("Prop_" if folder.parent.name=="Props" else "")
    return {
        "id":name,
        "title":data.get("name",data.get("role",name)),
        "edit":existing(folder/(name+".blend")),
        "manifest":existing(spec),
        "reimport":existing(folder/"verification.json"),
        "fbx":exports,
        "previews":[existing(p) for p in sorted((ROOT/"Previews").glob(f"{prefix}{name}*.jpg"))],
    }


def build():
    result={"version":"0.5.2","length_unit":"m","front_axis":"+X","up_axis":"+Z","target":"UE 5.9.0",
            "tested_in":"Blender 4.3.2 and FFprobe","ue_integration":"pending"}
    for kind in CATEGORIES:
        result[kind.lower()]=[model_record(p) for p in sorted((ROOT/kind).glob("*/asset.json"))]
        assert result[kind.lower()],kind
    unit=ROOT/"Transit"/"Vltava_Unit"
    result["assembly"]={"edit":existing(unit/"Vltava_Unit.blend"),"manifest":existing(unit/"assembly.json"),
                        "previews":[existing(unit.parent.parent/"Previews"/"Vltava_Unit_Unit.jpg")]}
    music=ROOT/"Audio"/"audio.json"
    result["audio"]={"manifest":existing(music),"files":[]}
    for track in load(music)["files"]:
        path=music.parent/track["file"]
        assert track["sha256"]==hashlib.sha256(path.read_bytes()).hexdigest(),path
        result["audio"]["files"].append(existing(path))
    motion=ROOT/"People"/"Animations"/"animations.json"
    result["animations"]={"manifest":existing(motion),
                          "files":[existing(motion.parent/clip["file"]) for clip in load(motion)["clips"]]}
    tiles=ROOT/"Materials"
    result["pbr"]={"manifest":existing(tiles/"materials.json"),"images":[existing(p) for p in sorted(tiles.glob("*.png"))]}
    facade=ROOT/"Architecture"
    manifest=load(facade/"facades.json")
    result["architecture"]={"manifest":existing(facade/"facades.json"),
        "editable":[existing(facade/p) for p in ("Facade_Kit.blend","Facade_Overrides.blend")],
        "fbx":[existing(facade/x["file"]) for x in [*manifest["kit"]["lods"],*manifest["overlays"]]],
        "previews":[existing(p) for p in sorted((facade/"Previews").glob("*.jpg"))]}
    web=ROOT/"Web"
    result["web"]={"manifest":existing(web/"web.json"),
         "glb":[existing(web/x["file"]) for x in load(web/"web.json")["assets"]]}
    rigged=web/"Rigged"
    result["web"]["rigged_manifest"]=existing(rigged/"rigged.json")
    result["web"]["glb"].extend(existing(rigged/x["file"]) for x in load(rigged/"rigged.json")["assets"])
    damage=ROOT/"Previews"/"Damage"
    result["damage_previews"]={"guide":existing(damage/"README.md"),
                              "images":[existing(p) for p in sorted(damage.glob("*.jpg"))]}
    assert all(record["previews"] for kind in CATEGORIES for record in result[kind.lower()])
    return json.dumps(result,indent=2,ensure_ascii=False)+"\n"


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    file=ROOT/"catalog.json"
    index=build()
    if args.check:
        assert file.read_text(encoding="utf-8")==index,"catalog is stale"
    else:
        file.write_text(index,encoding="utf-8")
    print("Validated",file.relative_to(ROOT))


if __name__=="__main__":
    main()
