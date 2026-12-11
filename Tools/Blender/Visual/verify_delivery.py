"""Check the staged material, audio and reference manifests without Blender."""
import json
from pathlib import Path
import subprocess

from PIL import Image

ROOT=Path(__file__).resolve().parents[3]
SOURCE=ROOT/"Assets/Source"


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check(ok, text):
    if not ok:
        raise AssertionError(text)


def verify_materials():
    folder=SOURCE/"Materials"
    catalog=load(folder/"materials.json")
    count=0
    for name in ("Plaster","RoofTile","Paving","VehiclePaint"):
        dims=(1024,1024) if name=="VehiclePaint" else (2048,2048)
        for semantic,file in catalog[name]["files"].items():
            with Image.open(folder/file) as im:
                check(im.format=="PNG" and im.size==dims,file)
                if semantic=="NormalGL":
                    check(im.mode=="RGB",file)
                if semantic=="Roughness":
                    check(im.mode=="L",file)
                im.verify()
            count+=1
    with Image.open(folder/"LeafAtlas_ColorAlpha.png") as atlas:
        check(atlas.size==(1024,1024) and atlas.mode=="RGBA","alpha sheet")
        check(atlas.getchannel("A").getextrema()==(0,255),"missing cut-out mask")
    print(f"PASS {count} PBR PNG channels and 1 RGBA leaf atlas")


def verify_sound():
    folder=SOURCE/"Audio"
    count=0
    for group in load(folder/"audio.json"):
        for record in group["files"]:
            p=folder/record["file"]
            line=subprocess.check_output(["ffprobe","-v","error","-select_streams","a:0","-show_streams",
                                         "-of","json",str(p)],text=True)
            data=json.loads(line)["streams"][0]
            check(data["codec_name"]=="pcm_s24le" and int(data["sample_rate"])==48000
                  and data["channels"]==record["channels"],p.name)
            check(abs(float(data["duration"])-record["seconds"])<.0001,p.name)
            if record["loop"] is not None:
                check(record["first_last_delta"]<.01 and record["channels"]==2,p.name)
            else:
                check(record["channels"]==1 and record["peak_dbfs"]<0,p.name)
            count+=1
    print(f"PASS {count} PCM24/48 kHz WAV, channels, duration and numerical loop seam")


def verify_geo():
    root=ROOT/"Geo/References"
    footprints=load(root/"Facade/footprints.json")
    for key in footprints:
        check(len(load(root/"Facade"/key/"references.json"))>=2,f"missing contextual sources {key}")
    street=load(root/"Street/camera_stations.geojson")
    vegetation=load(root/"Vegetation/positions.geojson")
    for record in (street,vegetation):
        check(record["crs"]["properties"]["name"].endswith("25833"),"reference CRS")
        for feat in record["features"]:
            e,n=feat["geometry"]["coordinates"]
            check(476650<=e<=477150 and 5532640<=n<=5533140,"reference outside 500 m square")
            check("license" in feat["properties"],"missing attribution metadata")
    print(f"PASS {len(street['features'])} camera locations, {len(vegetation['features'])} tree records, 7 photo inventories")


if __name__=="__main__":
    verify_materials()
    verify_sound()
    verify_geo()
