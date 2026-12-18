"""Write a self-contained review copy, keeping the full source scene unchanged."""
from pathlib import Path
import sys
import bpy
import json

root=Path(__file__).resolve().parents[3]
sc=bpy.context.scene
assert sc.get('v075')
centre=bool(sc.get('centre_review'))
school=bool(sc.get('school_review'))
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
note=bpy.data.texts.new('ČTI MĚ · V0.7.5')
if centre:
    if school:
        note.write('Strančice · 18. 12. 2026 · Numerická 0 přepíná kameru. F12 zobrazí tělocvičnu z Pivovarské.\n')
        note.write('Kolekce Škola · 18. 12. 2026 obsahuje úpravy u Revoluční. Umístění sloupů, výšky a počty panelů jsou přibližné.\n')
        note.write('Kamera Centre_Hodiny míří na náměstí. Centre_Nadrazi ukazuje stanici a School_Branka novou cestu.\n')
    else:
        note.write('Strančice · centrum 15. 12. 2026 · Numerická 0 přepíná kameru. F12 zobrazí průhled k hodinám.\n')
    note.write('V kolekci Centrum · 15. 12. 2026 najdeš nové fasády. Původní verze zůstávají skryté. Výlohy a nápisy obchodů jsou návrh.\n')
    note.write('Obrazová reference · Palickap, Wikimedia Commons, Strančice, náměstí Emila Kolbena a nádraží (1 a 2), 13. 8. 2026, CC BY 4.0 https://creativecommons.org/licenses/by/4.0/\n')
    note.write('Úplný přehled zdrojů a odhadů · https://github.com/Krystof570/strancice-open-world/blob/work/v075-realistic-digital-twin/REFERENCE_AUDIT.md\n')
else:
    sc['attribution']='© ČÚZK / Zeměměřický úřad CC BY 4.0 · © OpenStreetMap contributors ODbL 1.0 · viz REFERENCE_AUDIT.md'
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
if centre:
    sc.render.resolution_x,sc.render.resolution_y=1280,720
    sc.cycles.samples,sc.cycles.seed=32,751
    sc.render.filepath='//Telocvicna.png' if school else '//Namesti.png'
sc.render.image_settings.file_format='PNG'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),relative_remap=False,compress=True)
bpy.ops.wm.open_mainfile(filepath=str(out))
sc=bpy.context.scene
assert all(im.packed_file for im in bpy.data.images if im.source=='FILE')
if centre:
    sys.path.insert(0,str(root/'Tools/Blender/Centre'))
    if school:
        sys.path.insert(0,str(root/'Tools/Blender/School'))
        from check_school import check
        check(sc,json.loads((root/'Geo/School/build.json').read_text(encoding="utf-8")))
    else:
        from check_centre import check
        check(sc,json.loads((root/'Geo/Centre/build.json').read_text(encoding="utf-8")))
else:
    assert sc.camera.name=='Twin_Pivovarska'
    assert len(sc.objects)==json.loads((root/'Geo/DigitalTwin/build.json').read_text(encoding="utf-8"))['scene_objects']
print('PORTABLE',out.stat().st_size,len(sc.objects),len(images),sorted(missing))
