import sys,json,subprocess,tempfile
from pathlib import Path
from pyproj import Transformer
with tempfile.TemporaryDirectory() as d:
    p=Path(d)
    subprocess.run(['ffmpeg','-loglevel','error','-f','lavfi','-i','color=gray:size=640x360:rate=10:duration=5',str(p/'sample.mp4')],check=True)
    t=Transformer.from_crs(25833,4326,always_xy=True)
    pts=''
    for i in [1,3]:
        x,y=t.transform(475997+906.5+i-2,5533933-881.05)
        pts+=f'<trkpt lat="{y}" lon="{x}"><time>2026-01-01T00:00:0{i}Z</time></trkpt>'
    (p/'sample.gpx').write_text('<gpx><trk><trkseg>'+pts+'</trkseg></trk></gpx>')
    for mode in ('timed','unknown'):
        out=p/mode
        args=['--start','2026-01-01T01:00:00+01:00','--gpx',p/'sample.gpx'] if mode=='timed' else []
        subprocess.run([sys.executable,Path(__file__).with_name('footage.py'),p/'sample.mp4',out,'--interval','1',*args],check=True)
        rows=[json.loads(s) for s in (out/'index.jsonl').read_text().splitlines()]
        assert [r['seconds']for r in rows]==list(range(5))
        assert rows[1]['duplicate_candidate'] and rows[0]['blur_candidate']
        assert not rows[0]['local_es_m'] and not rows[-1]['local_es_m']
        if mode=='timed':
            assert rows[2]['local_es_m']==[906.5,881.05] and rows[2]['view']=='Lavka_After.jpg'
        else:assert all(r['local_es_m'] is None for r in rows)
print('PASS sampling, GPX, timezone, interpolation limits, preview, blur and duplicates')
