"""Private, local FFmpeg sampling and time-bound GIS review. Output stays outside Git."""
import argparse,subprocess,re,json,sys,shutil,hashlib,math
from pathlib import Path
from datetime import datetime
import xml.etree.ElementTree as ET
import numpy as np
from PIL import Image
from pyproj import Transformer
from shapely import STRtree,Point
from scipy.ndimage import laplace
here=Path(__file__).resolve().parent
root=here.parents[2]
sys.path.insert(0,str(here.parent/'CompleteWorld'))
from prepare_scene import features,GEO

def timestamp(value):
    dt=datetime.fromisoformat(value.replace('Z','+00:00'))
    if dt.tzinfo is None:raise ValueError('Include time zone or Z')
    return dt.timestamp()

def segments(path):
    transform=Transformer.from_crs(4326,25833,always_xy=True)
    for segment in ET.parse(path).findall('.//{*}trkseg'):
        prev=None
        for p in segment.findall('{*}trkpt'):
            time=p.findtext('{*}time')
            if not time:
                prev=None
                continue
            t=timestamp(time)
            e,n=transform.transform(float(p.get('lon')),float(p.get('lat')))
            xy=np.array([e-475997,5533933-n])
            if not np.isfinite(xy).all():prev=None;continue
            if prev is not None and 0<t-prev[0]<=8 and np.linalg.norm(xy-prev[1])/(t-prev[0])<45:
                yield (*prev,t,xy)
            prev=t,xy

def locate(track,t):
    for start,a,end,b in track:
        if start<=t<=end:return a+(b-a)*((t-start)/(end-start))
    return None

def index(source,layer,key):
    objects=list(features(GEO/('strancice_'+source+'.gpkg'),layer))
    tree=STRtree([g for g,m in objects])
    def lookup(point,limit):
        i=int(tree.nearest(point))
        g,m=objects[i]
        distance=point.distance(g)
        if distance>limit:return None
        return dict(id=str(m[key]),name=m.get('name'),distance_m=round(distance,1))
    return lookup

def run():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('video',type=Path)
    cli.add_argument('output',type=Path)
    cli.add_argument('--gpx',type=Path)
    cli.add_argument('--start',help='ISO 8601 time of first frame, with timezone')
    cli.add_argument('--offset',type=float,default=0)
    cli.add_argument('--interval',type=float,default=2)
    a=cli.parse_args()
    out=a.output.resolve()
    if out.is_relative_to(root) or any((p/'.git').exists() for p in out.parents):cli.error('Use a new private folder outside Git')
    if not a.video.is_file() or not 0<a.interval<=3600:cli.error('Check video and interval')
    if bool(a.gpx)!=bool(a.start):cli.error('Supply GPX and start together or omit both')
    track=list(segments(a.gpx)) if a.gpx else []
    start=timestamp(a.start)+a.offset if a.start else None
    if a.gpx and not track:cli.error('No valid timed track segments')
    roads=index('osm','roads','osm_id')
    shells=index('ruian','buildings_ruian','ruian_id')
    with a.video.open('rb') as src:source=hashlib.file_digest(src,'sha256').hexdigest()
    out.mkdir(parents=True,exist_ok=False)
    # PTS after zeroing the first frame preserves variable frame timing.
    filters=f"setpts=PTS-STARTPTS,select='isnan(prev_selected_t)+gte(t-prev_selected_t,{a.interval})',scale='min(1280,iw)':-2,showinfo"
    cmd=['ffmpeg','-nostdin','-hide_banner','-i',str(a.video.resolve()),'-map','0:v:0','-an','-vf',filters,
         '-fps_mode','vfr','-q:v','3','-map_metadata','-1',str(out/'frame_%06d.jpg')]
    with (out/'decode.log').open('w')as log:subprocess.run(cmd,stderr=log,check=True)
    times=[]
    with (out/'decode.log').open()as log:
        for line in log:
            match=re.search(r'pts_time:\s*([0-9.eE+-]+)',line)
            if 'showinfo' in line and match:times.append(float(match[1]))
    files=sorted(out.glob('frame_*.jpg'))
    if not files or len(files)!=len(times):raise ValueError('Frame and timestamp mismatch')
    views=[]
    for path in (root/'Geo/Photo/Previews').glob('*_After.json'):
        eye=json.loads(path.read_text())['eye']
        views.append((path,np.array(eye[:2])))
    previous=None
    with (out/'index.jsonl').open('w',encoding='utf8') as log:
        for path,t in zip(files,times):
            with Image.open(path)as im:
                grey=im.convert('L')
                small=np.asarray(grey.resize((32,18)),float)
                sharp=float(laplace(np.asarray(grey,float)).var())
            duplicate=previous is not None and np.abs(previous-small).mean()<3
            if not duplicate:previous=small
            xy=locate(track,start+t) if track else None
            row=dict(source_sha256=source,frame=path.name,seconds=t,blur_candidate=sharp<55,sharpness=round(sharp,2),
                     duplicate_candidate=bool(duplicate),local_es_m=None,road=None,nearest_building=None,view=None,confidence=None)
            if xy is not None:
                pt=Point(xy)
                row.update(local_es_m=xy.round(2).tolist(),road=roads(pt,18),nearest_building=shells(pt,35),
                           confidence='interpolated camera only, subject unknown')
                if views:
                    candidate,eye=min(views,key=lambda r:np.linalg.norm(r[1]-xy))
                    if np.linalg.norm(eye-xy)<45:
                        render=candidate.with_suffix('.jpg')
                        row['view']=render.name
                        if not (out/render.name).exists():shutil.copyfile(render,out/render.name)
            log.write(json.dumps(row,ensure_ascii=False)+'\n')
    # Only one frame pair is loaded at a time.
    (out/'review.html').write_text((here/'review.html').read_text('utf8').replace('__DATA__',
        json.dumps([json.loads(r) for r in (out/'index.jsonl').read_text('utf8').splitlines()]).replace('<',r'\u003c')),encoding='utf8')
    print(len(times),'sampled frames')
if __name__=='__main__':run()
