import bpy,numpy as np
from pathlib import Path
out=Path(__file__).resolve().parents[3]/'Saved/Walk'
o=bpy.data.objects['Lipa_16']
m=o.data
v=np.array([p.co[:] for p in m.vertices])
idx=np.array([t.vertices[:] for t in m.loop_triangles])
mats=np.array([t.material_index for t in m.loop_triangles])
if v[idx[mats==4],0].mean()<0:v[:,:2]*=-1
colors=np.array([np.array(slot.material.diffuse_color[:3])**.4545*255 for slot in o.material_slots],np.uint8)
packed=np.zeros((len(idx),3,10),np.uint8)
packed[:,:,:6]=np.round((v[idx]+3)*4096).astype('<u2').view(np.uint8)
packed[:,:,6:9]=colors[mats,None,:]
packed[:,:,9]=np.where(mats==0,9,np.where(mats==5,2,0))[:,None]
packed.tofile(out/'lipa.bin')
print('Lipa',len(idx))
