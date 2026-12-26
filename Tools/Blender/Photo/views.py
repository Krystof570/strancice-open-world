"""Paired model-only Cycles views in the established E,S,H coordinates."""
import bpy,sys,json,hashlib
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'Geo/Photo/Previews'
SHOTS={
'Park':((980.4,778.9,-6.29),(972.5,768.3,-8.6),26,'Hřiště u parku'),
'Mlyn':((897,883,24),(868,817,-2),38,'Průmyslový areál'),
'Stanice':((876,928,24),(916,863,-12),34,'Lávka a přístřešky'),
'Lavka':((906.5,881.05,-6.12),(923.3,859.2,-6.3),18,'Přes kolejiště'),
'Peron':((945,875.26,-12.52),(914,873.1,-10.7),25,'První nástupiště'),
'Balkony':((923.7,966.7,-9.6),(936.8,964,-5.7),22,'Nároží náměstí'),
'Dvur':((907.1,916.97,-10.86),(914.7,918.4,-10.74),19,'Dvůr u pošty'),
'Pruchod':((929.4,933.33,-10.05),(921.9,922.4,-10.47),23,'Obecní průchod'),
'Naves':((869,986,11),(896,1003,-10.9),32,'Revoluční a náves')
}
def run():
    stage,*which=sys.argv[sys.argv.index('--')+1:]
    sc=bpy.context.scene
    assert stage in ['Before','After'] and bool(sc.get('photo_revision'))==(stage=='After')
    out=OUT
    out.mkdir(exist_ok=True,parents=True)
    sc.render.use_stamp_filename=False
    sc.render.engine='CYCLES'
    sc.cycles.samples=12
    sc.cycles.seed=761
    sc.cycles.max_bounces=4
    sc.cycles.use_denoising=False
    sc.render.use_persistent_data=True
    sc.render.resolution_x=1024
    sc.render.resolution_y=576
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='JPEG'
    sc.render.image_settings.quality=94
    def V(q):return Vector((q[0],-q[1],q[2]))
    for key in which or SHOTS:
        eye,aim,lens,label=SHOTS[key]
        cam=bpy.data.objects.new(key,bpy.data.cameras.new(key))
        cam.location=V(eye)
        cam.rotation_euler=(V(aim)-V(eye)).to_track_quat('-Z','Y').to_euler()
        cam.data.lens=lens
        sc.collection.objects.link(cam)
        sc.camera=cam
        bpy.context.view_layer.update()
        f=out/(key+'_'+stage+'.jpg')
        sc.render.filepath=str(f)
        bpy.ops.render.render(write_still=True)
        setup=dict(eye=eye,aim=aim,lens=lens,seed=sc.cycles.seed,samples=sc.cycles.samples,world=sc.world.name,
                   sun=[(o.name,list(o.rotation_euler),o.data.energy) for o in sc.objects if o.type=='LIGHT' and not o.hide_render])
        f.with_suffix('.json').write_text(json.dumps(setup,indent=2)+'\n',encoding='utf8')
if __name__=='__main__':run()
