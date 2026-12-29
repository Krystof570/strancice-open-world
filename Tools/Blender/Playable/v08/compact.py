"""Lossless vertex reuse and fine-grained view culling of the baked centre."""
from collections import defaultdict
import base64,gzip,struct

def compact(spec):
    groups={}
    old=new=0
    tri=struct.Struct('<HHH4xHHH4xHHH4x')
    for key,pair in spec['chunks'].items():
        groups[key]=[]
        for lod,encoded in enumerate(pair):
            src=gzip.decompress(base64.b64decode(encoded))
            old+=len(src)
            parts=defaultdict(list)
            for i,(a,b,c,d,e,f,g,h,j) in enumerate(tri.iter_unpack(src)):
                cell=((a+d+g)//3840,(c+f+j)//3840) if len(src)>60000 else (0,0)
                parts[cell].append(i*30)
            rows=[]
            unique={}
            indices=[]
            for cell,starts in sorted(parts.items()):
                lo=[65536]*3
                hi=[0]*3
                start=len(indices)
                for pos in starts:
                    for k in (pos,pos+10,pos+20):
                        vert=src[k:k+10]
                        indices.append(unique.setdefault(vert,len(unique)))
                        for axis,v in enumerate(struct.unpack_from('<HHH',vert)):
                            if v<lo[axis]:lo[axis]=v
                            if v>hi[axis]:hi[axis]=v
                mid=[round((l+h)/2/scale+offset,3) for l,h,scale,offset in zip(lo,hi,[128,512,128],[600,-45,spec['bias']])]
                radius=sum(((h-l)/2/scale)**2 for l,h,scale in zip(lo,hi,[128,512,128]))**.5
                rows.append([*mid,round(radius+.01,3),start,len(indices)-start])
            stride=2 if len(unique)<65536 else 4
            vertices=b''.join(unique)
            offset=(len(vertices)+3)&~3
            buf=vertices.ljust(offset,b'\0')+struct.pack('<%d%s'%(len(indices),'HI'[stride==4]),*indices)
            new+=len(buf)
            groups[key].append([offset,stride,len(indices),rows])
            pair[lod]=base64.b64encode(gzip.compress(buf,2,mtime=0)).decode()
    spec['batches']=groups
    print('Centre buffers',old,new)
