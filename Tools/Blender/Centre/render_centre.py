"""Matched physical views of the original and revised V0.7.5."""
from pathlib import Path
import argparse, sys
import bpy
from mathutils import Vector
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
sys.path.insert(0,str(HERE.parent/'RealisticWorld'))
from views import SHOTS
from render_world import new_camera
import world_base as c

def camera(key,shots=SHOTS,area='Centre'):
    eye,aim,lens,*_=shots[key]
    return bpy.data.objects.get(area+"_"+key) or new_camera(area+"_"+key,c.b(eye),c.b(aim),lens)

def run(shots=SHOTS,area='Centre'):
    cli=argparse.ArgumentParser()
    cli.add_argument('stage', choices=['Before','After'])
    cli.add_argument('views',nargs='*',default=list(shots))
    cli.add_argument('--width',type=int,default=1280)
    cli.add_argument('--samples',type=int,default=32)
    cli.add_argument('--out',type=Path,default=c.ROOT/'Geo'/area/'Previews')
    args=cli.parse_args(sys.argv[sys.argv.index('--')+1:])
    sc=bpy.context.scene
    assert sc.get('v075') and bool(sc.get(area.lower()+'_review'))==(args.stage=='After')
    if area=='School':assert sc.get('centre_review')
    args.out.mkdir(exist_ok=True,parents=True)
    missing=set()
    for mat in bpy.data.materials:
        if not mat.use_nodes:continue
        for node in mat.node_tree.nodes:
            if node.type!='TEX_IMAGE' or not node.image or node.image.packed_file:continue
            path=Path(bpy.path.abspath(node.image.filepath))
            if path.exists():continue
            if not path.name.endswith('_NormalGL.png'):raise FileNotFoundError(path)
            missing.add(path.name)
            for link in list(node.outputs[0].links):
                link.to_socket.default_value=(.5,.5,1,1)
                mat.node_tree.links.remove(link)
    sc.render.engine='CYCLES'
    sc.cycles.samples=args.samples
    sc.cycles.seed=751
    sc.cycles.use_denoising=False
    sc.cycles.max_bounces=4
    sc.render.resolution_x=args.width
    sc.render.resolution_y=args.width*9//16
    sc.render.resolution_percentage=100
    sc.render.use_persistent_data=True
    sc.render.image_settings.file_format='JPEG'
    sc.render.image_settings.quality=95
    for name in args.views:
        sc.camera=cam=camera(name,shots,area)
        bpy.context.view_layer.update()
        prefix=args.out/f'{name}_{args.stage}'
        c.dump(prefix.with_suffix('.json'),dict(location=list(cam.location),rotation=list(cam.rotation_euler),
                f_mm=cam.data.lens,neutral_normals=sorted(missing),samples=args.samples,width=args.width,seed=751))
        sc.render.filepath=str(prefix.with_suffix('.jpg'))
        bpy.ops.render.render(write_still=True)

if __name__=='__main__':run()
