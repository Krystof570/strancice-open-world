"""Validate the saved Centre scene including its temporarily disabled original meshes."""
from pathlib import Path
import bpy,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'RealisticWorld'))
import world_base as c

def check(sc,report):
    assert sc.get('centre_review') and sc.camera.name=='Centre_Hodiny'
    assert len(sc.objects)==report['objects']
    old=[sc.objects[name] for name in report['hidden']]
    assert len(old)==len(set(old)) and all(o.hide_render and o.hide_viewport for o in old)
    # After loading, Blender skips transform evaluation for globally disabled objects.
    # Temporarily evaluate the old meshes, keeping them excluded from every render.
    try:
        for obj in old:obj.hide_viewport=False
        bpy.context.view_layer.update()
        assert c.signature(sc)==report['base']
    finally:
        for obj in old:obj.hide_viewport=True
        bpy.context.view_layer.update()
    assert all(0<row['step_m']<=.18 for row in report['stairs'])
    new=bpy.data.collections['Centrum · 15. 12. 2026'].all_objects
    ids=[row['id'] for row in report['features']+report['instances']]
    assert len(new)==len(ids)==len(set(ids))
    assert set(ids)=={o.name for o in new if not o.hide_render and not o.hide_viewport}
    print('CENTRE CHECK',report['base'],len(old),len(ids))
if __name__=='__main__':
    check(bpy.context.scene,c.read(c.ROOT/'Geo/Centre/build.json'))
