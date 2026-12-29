"""One-off converter for the user supplied cdBlue GLB, Y up, X forward."""
from pathlib import Path
import struct,sys,zipfile,base64,gzip,json
import numpy as np
from collections import defaultdict

def convert(source):
    with zipfile.ZipFile(source) as z:
        b=z.read('proc-vehicle-cd-471--unit-train--variant-cdBlue.glb')
    assert b[:4]==b'glTF'
    n=struct.unpack_from('<I',b,12)[0]
    doc=json.loads(b[20:20+n])
    nodes=doc['nodes']
    assert len(nodes)==271 and not any('rotation' in m or 'scale' in m or 'matrix' in m for m in nodes)
    meshes=defaultdict(list)
    doors=[[],[],[]]
    def walk(i,parent,group='',local=0,section=-1):
        m=nodes[i]
        p=parent+m.get('translation',[0,0,0])
        name=m['name']
        if name.startswith('section'):
            section=int(name[-1])
            group='body'+str(section)
            local=[25.875,0,-25.875][section]
        elif name.startswith('bogie') and 'children' in m:
            group=name
            local=p[0]
        elif name.startswith('joint'):
            group=name
            local=[12.85,-12.85][int(name[-1])]
        elif name.startswith('door') and p[2]<0:
            leaf=name[-1]
            group='leaf'+str(section)+leaf
            if leaf=='1':
                doors[section].append(round((p[0]+(.29 if section!=2 else -.29)-local)*[13.2/13.025,13.2/12.85,13.2/13.025][section],3))
        if 'mesh' in m:
            prim=doc['meshes'][m['mesh']]['primitives'][0]
            assert 'indices' not in prim and prim['mode']==4
            a=doc['accessors'][prim['attributes']['POSITION']]
            v=doc['bufferViews'][a['bufferView']]
            assert a['componentType']==5126 and v['byteStride']==12
            xyz=np.frombuffer(b,'<f4',a['count']*3,28+n+v['byteOffset']+a.get('byteOffset',0)).reshape(-1,3)+p
            xyz[:,0]-=local
            if section>=0:
                xyz[:,0]*=13.2/(12.85 if section==1 else 13.025)
                xyz[:,1]*=4.635/4.685
            mat=doc['materials'][prim['material']]
            rgb=np.array(mat['pbrMetallicRoughness']['baseColorFactor'][:3])
            rgb=np.rint(np.where(rgb<.0031308,12.92*rgb,1.055*rgb**(1/2.4)-.055)*255)
            k={'glass':1,'lampWhite':2,'lampRed':3,'wheel':4}.get(name,0)
            out=np.empty((len(xyz),10),'u1')
            out[:,:6]=np.rint(xyz*2000).astype('<i2').view('u1').reshape(-1,6)
            out[:,6:9]=rgb
            out[:,9]=k
            meshes[group].append(out)
        for j in m.get('children',[]):walk(j,p,group,local,section)
    walk(doc['scenes'][0]['nodes'][0],np.zeros(3))
    raw=bytearray()
    ranges={}
    for key,parts in meshes.items():
        data=np.vstack(parts)
        ranges[key]=[len(raw)//10,len(data)]
        raw+=data.tobytes()
    print(doors,ranges,len(raw)//30)
    info=dict(doors=[sorted(d) for d in doors],ranges=ranges,raw=base64.b64encode(gzip.compress(raw,9,mtime=0)).decode())
    Path(__file__).with_name('unit471.json').write_text(json.dumps(info,separators=(',',':')),'utf8')
if __name__=='__main__':convert(sys.argv[1])
