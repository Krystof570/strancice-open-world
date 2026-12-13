"""Reopen the transit FBXs, check modular pivots and render the editable scenes."""
import argparse
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import asset_util as u
from review_cars import load_fbx, read_bounds
from build_transit import MODELS

ROOT = u.OUT / "Transit"


def verify(name):
    folder = ROOT / name
    data = json.loads((folder / "asset.json").read_text())
    pivots = data["pivot_ue_cm"]
    results = []
    for lod in data["lod"]:
        objects = {o.name.partition(".")[0]: o for o in load_fbx(folder / lod["fbx"]) if o.type == "MESH"}
        assert len(objects) == lod["parts"], (name, lod, list(objects))
        assert set(pivots) <= objects.keys(), (name, set(pivots) - objects.keys())
        assert {"PassengerSeats","InteriorTrim","CabinFloor"} <= objects.keys(), (name, list(objects))
        if name != "Vltava_Middle":
            assert "Cockpit" in objects, (name, list(objects))
        assert all(o.data.uv_layers and o.material_slots for o in objects.values()), (name, lod["level"])
        error = {}
        for part, pivot in pivots.items():
            pos = objects[part].matrix_world.translation
            error[part] = (pos - Vector((pivot[0]*.01, -pivot[1]*.01, pivot[2]*.01))).length
        assert max(error.values()) < .0002, (name, error)
        tris = sum(len(o.data.polygons) for o in objects.values())
        assert abs(tris-lod["triangles"]) <= max(6, int(lod["triangles"]*.002)), (name, lod, tris)
        bounds = read_bounds(list(objects.values()))
        length = bounds[1][0] - bounds[0][0]
        assert abs(length-data["size_m"][0]) < .50, (name, lod, bounds)
        assert abs(bounds[0][2]) < .08, (name, lod, bounds)
        results.append({"file":lod["fbx"],"triangles":tris,"parts":len(objects),
                        "bounds_m":bounds,"largest_pivot_error_m":max(error.values())})
    assert results[-1]["triangles"] < results[0]["triangles"] * .35, (name, results)
    (folder/"verification.json").write_text(json.dumps({"blender":bpy.app.version_string,
        "lods":results},indent=2)+"\n")
    print("PASS",name,[x["triangles"] for x in results],flush=True)


def verify_assembly():
    folder = ROOT/"Vltava_Unit"
    spec = json.loads((folder/"assembly.json").read_text())
    bpy.ops.wm.open_mainfile(filepath=str(folder/"Vltava_Unit.blend"))
    for item in spec["configuration"]:
        car = bpy.context.scene.objects[item["car"]]
        assert car.instance_collection and len(car.instance_collection.objects) > 15, item
        pos = car.location
        assert abs(pos.x*100-item["position_ue_cm"][0]) < .001, item
        assert abs(car.rotation_euler.z*180/3.141592653589793-item["yaw_ue_deg"]) < .001, item
    rails = bpy.context.scene.objects["Running rail"]
    ys = sorted(set(round((rails.matrix_world@v.co).y,4) for v in rails.data.vertices))
    assert abs((ys[2]-ys[1])*1000-spec["nominal_track_gauge_mm"]) < .25, ys
    print("PASS Vltava_Unit collection instances and 1,435 mm nominal rail gauge",flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", choices=[*MODELS,"Vltava_Unit"])
    parser.add_argument("--render", choices=["Exterior","Interior","Cab","Unit"])
    parser.add_argument("--samples", type=int, default=36)
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    if args.render:
        bpy.ops.wm.open_mainfile(filepath=str(ROOT/args.model/(args.model+".blend")))
        bpy.context.scene.cycles.samples = args.samples
        u.render(args.render,u.OUT/"Previews"/f"{args.model}_{args.render}.jpg")
    elif args.model and args.model!="Vltava_Unit":
        verify(args.model)
    else:
        if not args.model:
            for name in MODELS:
                verify(name)
        verify_assembly()


if __name__=="__main__":
    main()
