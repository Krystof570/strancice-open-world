"""Create an offline first-person viewer from the packed review + GIS outlines."""
from pathlib import Path
import base64,gzip,json,sys,hashlib
import numpy as np
from shapely import get_parts
from shapely.geometry import box
from PIL import Image,ImageDraw
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(HERE.parent/'CompleteWorld'))
from prepare_scene import features,GEO

folder=ROOT/'Saved/Walk'
packed=(folder/'geometry.bin').read_bytes()
scene=json.loads((folder/'index.json').read_text('utf8'))
assert len(packed)==scene['triangles']*30
# Simple footprint blocking for the walkthrough only. Deliberately independent of UE collision.
surface=np.fromfile(folder/'surface.bin',dtype='<i2').reshape((825,853))
mask=Image.new('L',(853,825))
draw=ImageDraw.Draw(mask)
def ring(line):return [(round((x-630)*2),round((s-804)*2))for x,s in line.coords]
bounds=box(*[630,805,1056,1216])
total=0
for shape,row in features(GEO/'strancice_ruian.gpkg','buildings_ruian'):
    if not shape.intersects(bounds):continue
    for geom in get_parts(shape.buffer(.16)):
        draw.polygon(ring(geom.exterior),1)
        for hole in geom.interiors:draw.polygon(ring(hole),0)
    total+=1
for shape,row in features(GEO/'strancice_osm.gpkg','water_areas'):
    if not shape.intersects(bounds):continue
    for geom in get_parts(shape):
        if geom.geom_type=='Polygon':draw.polygon(ring(geom.exterior),1)
blocked=np.asarray(mask)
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
path.parent.mkdir(exist_ok=True,parents=True)
path.write_text(html,encoding='utf-8')
log={k:v for k,v in scene.items() if k!='tiles'}
log.update(tiles=len(scene['tiles']),geometry_sha256=hashlib.sha256(packed).hexdigest(),
           grid_sha256=hashlib.sha256(grid).hexdigest(),html_bytes=path.stat().st_size)
(ROOT/'Geo/School/walk.json').write_text(json.dumps(log,indent=2)+'\n',encoding='utf8')
print(log)

