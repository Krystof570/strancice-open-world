"""Render the same original indexed V083 town meshes in two isolated engines."""
from pathlib import Path
import numpy as np
from playwright.sync_api import sync_playwright
import gzip,json,base64,io
from PIL import Image
root=Path(__file__).parent
files=root/'node_modules'
def unpack(t):return gzip.decompress(base64.b64decode(t))
def chunk():
    raw=Path('Saved/Review/Strancice_V084.html').read_text()
    spec=json.loads(raw.split('const spec=')[1].split(';')[0])
    arrays=[]
    for a,h,b,r,key,*_ in spec['tiles']:
        if (a-938)**2+(b-971)**2>(r+47)**2:continue
        pos,stride,count,parts=spec['batches'][str(key)][0]
        data=unpack(spec['chunks'][str(key)][0])
        v=np.frombuffer(data[:pos//10*10],np.uint8).reshape(-1,10)
        xyz=v[:,:6].copy().view('<u2')/[128,512,128]+[600-938,-45,spec['bias']-971]
        tri=np.frombuffer(data,dtype='<u'+str(stride),count=count,offset=pos).reshape(-1,3)
        centre=xyz[tri].mean(axis=1)
        tri=tri[centre[:,0]**2+centre[:,2]**2<47**2]
        arrays.append(np.hstack((xyz,v[:,6:9]/255.))[tri.ravel()])
    vertices=np.concatenate(arrays).astype('<f')
    print(len(vertices)//3,'triangles',flush=True)
    return vertices.tobytes()
urls={'/town':chunk(),'/':(root/'scene.html').read_bytes(),'/babylon.js':(files/'babylonjs/babylon.js').read_bytes()}
for module in ['three.module.min.js','three.core.min.js']:
    urls['/'+module]=(files/'three/build'/module).read_bytes()
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader'])
    for name in ['three','babylon']:
        p=browser.new_page(offline=True)
        p.set_default_timeout(200000)
        p.on('pageerror',lambda e:print(e.stack,flush=True))
        def respond(route):
            key='/'+route.request.url.split('3088/')[1].split('?')[0]
            route.fulfill(content_type='application/javascript' if key.endswith('js') else 'text/html' if key=='/' else 'application/octet-stream',body=urls[key])
        p.route('http://localhost:3088/**',respond)
        p.goto('http://localhost:3088/?'+name)
        p.wait_for_function('window.report')
        print(name,p.evaluate('report'),flush=True)
        buf=base64.b64decode(p.evaluate("snapshot.split(',')[1]"))
        arr=np.array(Image.open(io.BytesIO(buf)))
        assert np.std(arr[:,:,:3])>10
        (Path('Saved/Review')/('lab-'+name+'.png')).write_bytes(buf)
        p.close()
    browser.close()
