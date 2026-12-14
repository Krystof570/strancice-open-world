"""Write a self-contained review copy, keeping the full source scene unchanged."""
from pathlib import Path
import sys
import bpy
import json

root=Path(__file__).resolve().parents[3]
sc=bpy.context.scene
assert sc.get('v075')
args=sys.argv[sys.argv.index('--')+1:]
out=Path(args[0]).resolve()
assert out!=Path(bpy.data.filepath).resolve() and out.suffix=='.blend'
out.parent.mkdir(parents=True,exist_ok=True)
images={}
missing=set()
for im in list(bpy.data.images):
    if im.source!='FILE' or im.packed_file:continue
    path=Path(bpy.path.abspath(im.filepath)).resolve()
    if not path.is_file():
        if not path.name.endswith('_NormalGL.png'):raise FileNotFoundError(path)
        missing.add(path.name)
        for mat in bpy.data.materials:
            if not mat.use_nodes:continue
            for node in list(mat.node_tree.nodes):
                if node.type!='TEX_IMAGE' or node.image!=im:continue
                for link in list(node.outputs[0].links):
                    link.to_socket.default_value=(.5,.5,1,1)
                mat.node_tree.nodes.remove(node)
        bpy.data.images.remove(im)
        continue
    key=path,im.colorspace_settings.name
    if key in images:
        im.user_remap(images[key])
        bpy.data.images.remove(im)
    else:
        images[key]=im
for (path,_),im in images.items():
    im.pack()
    im.filepath='//textures/'+path.name
sc['review_flat_normals']=','.join(sorted(missing))
sc['attribution']='© ČÚZK / Zeměměřický úřad CC BY 4.0 · © OpenStreetMap contributors ODbL 1.0 · viz REFERENCE_AUDIT.md'
note=bpy.data.texts.new('ČTI MĚ · V0.7.5')
note.write('Strančice 1:1 · pracovní scéna, 14. 12. 2026\nNumerická 0 přepíná pohled kamery. F12 vyrenderuje Pivovarský rybník.\n')
note.write('Kolekce V075 obsahuje doplňky. Výšky břehů, fasády a vegetace jsou odhady. Herní kolize se v tomto souboru netestují.\n')
note.write('https://github.com/Krystof570/strancice-open-world/tree/work/v075-realistic-digital-twin\n')
note.write('Neutrální náhrada chybějících normál v této přenosné kopii: '+sc['review_flat_normals']+'\n')
note.write((root/'DATA_SOURCES.md').read_text(encoding='utf8'))
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.clip_end=5000
            space.clip_start=.05
            space.region_3d.view_perspective='CAMERA'
            space.shading.type='SOLID'
            space.shading.color_type='MATERIAL'
            space.overlay.show_overlays=False
sc.render.engine='CYCLES'
sc.cycles.samples=36
sc.cycles.max_bounces=4
sc.cycles.use_denoising=False
sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage=1152,648,100
sc.render.filepath='//Pivovarska.png'
sc.render.image_settings.file_format='PNG'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),relative_remap=False,compress=True)
bpy.ops.wm.open_mainfile(filepath=str(out))
sc=bpy.context.scene
assert all(im.packed_file for im in bpy.data.images if im.source=='FILE')
assert sc.camera.name=='Twin_Pivovarska'
assert len(sc.objects)==json.loads((root/'Geo/DigitalTwin/build.json').read_text(encoding="utf-8"))['scene_objects']
print('PORTABLE',out.stat().st_size,len(sc.objects),len(images),sorted(missing))
