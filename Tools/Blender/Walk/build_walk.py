"""Create an offline first-person viewer from the packed review + GIS outlines."""
from pathlib import Path
import base64,gzip,json,sys,hashlib
import numpy as np
from shapely import get_parts
from shapely.geometry import box
from PIL import Image,ImageDraw,ImageFilter
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(HERE.parent/'CompleteWorld'))
from prepare_scene import features,GEO

folder=ROOT/'Saved/Walk'
packed=(folder/'geometry.bin').read_bytes()
scene=json.loads((folder/'index.json').read_text('utf8'))
assert len(packed)==scene['triangles']*30
# Simple footprint blocking for the walkthrough only. Deliberately independent of UE collision.
north=scene.get('north',804)
depth=1216-north
surface=np.fromfile(folder/'surface.bin',dtype='<i2').reshape((depth*2+1,853))
scale=8
mask=Image.new('L',(426*scale+1,depth*scale+1))
draw=ImageDraw.Draw(mask)
def point(x,s):return (round((x-630)*scale),round((s-north)*scale))
def ring(line):return [point(x,s) for x,s in line.coords]
bounds=box(*[630,north+1,1056,1216])
total=0
for shape,row in features(GEO/'strancice_ruian.gpkg','buildings_ruian'):
    if not shape.intersects(bounds):continue
    for geom in get_parts(shape):
        if geom.geom_type!='Polygon':continue
        draw.polygon(ring(geom.exterior),1)
        for hole in geom.interiors:draw.polygon(ring(hole),0)
    total+=1
if scene.get('photo'):
    passage=json.loads((ROOT/'Geo/Photo/plan.json').read_text())['passage']
    draw.line([point(*p) for p in passage],0,width=17)
for shape,row in features(GEO/'strancice_osm.gpkg','water_areas'):
    if not shape.intersects(bounds):continue
    for geom in get_parts(shape):
        if geom.geom_type=='Polygon':
            draw.polygon(ring(geom.exterior),1)
            for hole in geom.interiors:draw.polygon(ring(hole),0)
barriers=np.fromfile(folder/'barriers.bin',dtype='<f4').reshape(-1,3,2)
for triangle in np.rint((barriers-[630,north])*scale).astype(int).reshape(-1,6).tolist():
    draw.polygon(triangle,1)
trees=np.fromfile(folder/'trunks.bin',dtype='<f4').reshape(-1,3)
assert len(trees)==scene['stats']['trees'] and len(barriers)>0
for x,s,r in trees:
    draw.ellipse([point(x-r,s-r),point(x+r,s+r)],1)
# Extending blockers by 2 cells keeps the camera near plane outside of obstacles.
blocked=np.asarray(mask.filter(ImageFilter.MaxFilter(5)))
scene['barrier_grid']={'width':mask.width,'height':mask.height,'per_m':scale}
assert total>20
scene['footprints']=total
grid=surface.tobytes()+blocked.tobytes()
def encode(buf):return base64.b64encode(gzip.compress(buf,6,mtime=0)).decode()
html=(HERE/'walk.html').read_text('utf8')
for key,replacement in [('/*CODE*/',(HERE/'walk.js').read_text('utf8')),('/*SCENE*/null',json.dumps(scene)),
                        ('__GRID__',encode(grid)),('__GEOMETRY__',encode(packed))]:
    assert html.count(key)==1,key
    html=html.replace(key,replacement)
path=ROOT/'Saved/Review/Strancice_3D_prochazka.html'
if scene.get('photo'):
    html=html.replace('height="412"',f'height="{depth}"').replace('galerii 14 pohledů','galerii 9 pohledů')
    path=path.with_name('Strancice_V076_prochazka.html')
    html=html.replace('Procházka centrem</h1>', 'Procházka centrem · 0.7.6</h1><p>V nabídce vyber Krytá lávka. Na nástupiště sejdi po schodech. Výtahy jsou pouze modely.</p>')
path.parent.mkdir(exist_ok=True,parents=True)
path.write_text(html,encoding='utf-8')
log={k:v for k,v in scene.items() if k!='tiles'}
log.update(tiles=len(scene['tiles']),geometry_sha256=hashlib.sha256(packed).hexdigest(),
           grid_sha256=hashlib.sha256(grid).hexdigest(),html_bytes=path.stat().st_size)
(ROOT/'Geo'/('Photo' if scene.get('photo') else 'School')/'walk.json').write_text(json.dumps(log,indent=2)+'\n',encoding='utf8')
print(log)

