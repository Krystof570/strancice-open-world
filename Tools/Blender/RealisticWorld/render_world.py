"""Create matched before-and-after Blender renders from the pinned geographic world."""
import argparse
from math import cos,radians,sin
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
import world_base as c

VIEWS=("Square","Station","School","Student","Adult","Driver","Residential","Aerial")


def new_camera(name,eye,target,lens):
    camera=bpy.data.cameras.new(name)
    ob=bpy.data.objects.new(name,camera)
    bpy.context.scene.collection.objects.link(ob)
    ob.location=eye
    ob.rotation_euler=(Vector(target)-ob.location).to_track_quat("-Z","Y").to_euler()
    camera.lens,camera.clip_start,camera.clip_end=lens,.04,5000
    return ob


def setup_camera(name):
    if name=="Driver":
        return bpy.data.objects[name]
    if name=="Aerial":
        camera=bpy.data.objects["Aerial"]
        camera.location=(1304,-1394,510)
        camera.rotation_euler=(Vector((1005,-1018,-4))-camera.location).to_track_quat("-Z","Y").to_euler()
        camera.data.ortho_scale=1090
        return camera
    if name in {"Square","School","Station"}:
        views={"Square":(913,-981,941,-967,32),"School":(683,-1105,701,-1120,25),
               "Station":(931,-880,916,-858,29)}
        x,y,tx,ty,lens=views[name]
        a=c.ground(x,y,layers={"Terrain","Asphalt","Walk","Square","Setts"})
        b=c.ground(tx,ty,layers={"Terrain","Asphalt","Walk","Square","Setts"})
        assert a and b,name
        return new_camera(name,(x,y,a[0].z+(2.32 if name=="Station" else 1.78)),(tx,ty,b[0].z+(4.5 if name=="Station" else 2.35)),lens)
    mapping={"Student":"spawn-student-home","Adult":"spawn-adult-home","Residential":"spawn-default-car"}
    spawns=c.read(c.ROOT/"Geo/RealLocations/spawn_points.json")["spawns"]
    s=next(row for row in spawns if row["id"]==mapping[name])
    a=radians(s["yaw_ue_deg"])
    x,y,z=s["blender_m"]
    return new_camera(name,s["camera"]["blender_m"],(x+6*cos(a),y-6*sin(a),z+1.2),22)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--world",type=Path,default=c.SOURCE)
    parser.add_argument("--view",choices=VIEWS,required=True)
    parser.add_argument("--after",action="store_true")
    parser.add_argument("--variant",choices=("Day","Night","Rain","Winter"),default="Day")
    parser.add_argument("--samples",type=int,default=24)
    arg=parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    sc=c.world(arg.world)
    baseline=c.signature(sc)
    camera=setup_camera(arg.view)
    record={"camera":{"position":list(camera.location),"rotation":list(camera.rotation_euler),
                      "lens":camera.data.lens,"type":camera.data.type,
                      "ortho":camera.data.ortho_scale},"geographic_mesh":baseline}
    if arg.after:
        from preview_layers import apply
        apply(arg.variant)
    assert c.signature(sc)==baseline,"A geographic mesh or layer was changed"
    sc.render.engine="CYCLES"
    sc.cycles.use_denoising=False
    sc.cycles.samples=arg.samples
    sc.render.resolution_x,sc.render.resolution_y=1152,648
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format="JPEG"
    sc.render.image_settings.quality=91
    suffix=arg.variant if arg.variant!="Day" else ("After" if arg.after else "Before")
    filename=f"{arg.view}_{suffix}"
    c.GEO.joinpath("Previews").mkdir(parents=True,exist_ok=True)
    c.dump(c.GEO/"Previews"/(filename+".json"),dict(record,variant=arg.variant,resolution=[1152,648],samples=arg.samples,denoised=False))
    print("V07",filename,baseline,flush=True)
    c.u.render(camera.name,c.GEO/"Previews"/(filename+".jpg"))


if __name__=="__main__":
    main()
