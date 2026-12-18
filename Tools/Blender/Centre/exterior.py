"""Shared procedural materials and local wall coordinates for exterior models."""
import bpy
from math import ceil
from mathutils import Vector
from render_centre import c
geo=c.u.original
Z=Vector((0,0,1))
P={
 'Lime':'#ede4cf','Ivory':'#f1e7cf','Turmeric':'#e7b66b','Tangerine':'#d78353','Salmon':'#d99776',
 'Porch':'#966754','Clay':'#ae8067','Apricot':'#eab489','Ash':'#9699a1','Weather':'#74665c',
 'Plinth':'#85766e','Granite':'#a79c8f','Soffit':'#c6b8a6','Sash':'#f3f0e2','Zinc':'#858989',
 'Metal':'#363d40','Screen':'#285752','Glass':'#455760','PaleGlass':'#7a878c','Interior':'#263032',
 'OchreGlass':'#a3987a','Tile':'#ac5336','Flashing':'#634c44','Letters':'#f7f5e6','RailBlue':'#164b90',
 'Birch':'#64503f','Leaf0':'#294323','Leaf1':'#3e5b29','Leaf2':'#648342','Leaf3':'#829c4f','Leaf4':'#9da95a',
 'Earth':'#554639','Gravel':'#bcb09a','Bedding':'#8c8672','Asphalt':'#61605f','WhiteLine':'#ece9da',
 'Stone':'#887b69','StoneB':'#6d665d','Pavers':'#ae8b77','Buff':'#d0b782','Sidewalk':'#aaa395',
 'Charcoal':'#27272a','Moss':'#284a2b','Flower':'#b25276','Iron':'#667079','Oak':'#83512f',
 'StLogo':'#124890','Quoin':'#9d8b81','Facade':'#e2d9cb','Evergreen':'#3e5937','Sepia':'#785d4a'}
def material(key):
    name='CTR_'+key
    if name in bpy.data.materials:return bpy.data.materials[name]
    col=geo.linear_hex(P[key])
    m=bpy.data.materials.new(name)
    m.diffuse_color=col
    m.use_nodes=True
    nodes=m.node_tree.nodes
    connect=m.node_tree.links.new
    bs=nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value=col
    glass=key in ('PaleGlass','Glass','OchreGlass','Interior')
    metal=key in ('Zinc','Metal','Iron','Flashing')
    bs.inputs['Roughness'].default_value=.17 if glass else .38 if metal else .81
    bs.inputs['Metallic'].default_value=.46 if glass else .62 if metal else 0
    if key in ['Sash','Letters','WhiteLine','RailBlue','StLogo','Charcoal'] or key.startswith('Leaf'):return m
    world=nodes.new('ShaderNodeNewGeometry').outputs['Position']
    vec=nodes.new('ShaderNodeVectorRotate')
    vec.rotation_type='Z_AXIS'
    vec.inputs['Angle'].default_value=.64 if key in ('Pavers','Buff') else 0
    connect(world,vec.inputs['Vector'])
    noise=nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value=6 if glass else 14 if key in ('Stone','Bedding','Earth','Gravel') else 3.2
    noise.inputs['Detail'].default_value=5
    connect(world,noise.inputs[0])
    rgb=nodes.new('ShaderNodeValToRGB')
    for el,k in zip(rgb.color_ramp.elements,(.68,1.26)):
        el.color=tuple(min(1,v*k) for v in col[:3])+(1,)
    connect(noise.outputs['Fac'],rgb.inputs['Fac'])
    result=rgb.outputs['Color']
    bumptex=noise.outputs['Fac']
    paved=key in ('Pavers','Buff','Sidewalk')
    if paved:
        tile=nodes.new('ShaderNodeTexBrick')
        connect(vec.outputs[0],tile.inputs['Vector'])
        tile.inputs['Scale'].default_value=1
        tile.inputs['Brick Width'].default_value=.235 if key!='Sidewalk' else .2
        tile.inputs['Row Height'].default_value=.13
        tile.inputs['Mortar Size'].default_value=.005
        tile.inputs['Mortar Smooth'].default_value=.024
        for chan,k in [('Color1',.84),('Color2',1.14),('Mortar',.36)]:
            tile.inputs[chan].default_value=tuple(min(1,v*k) for v in col[:3])+(1,)
        mix=nodes.new('ShaderNodeMixRGB')
        mix.inputs[0].default_value=.77
        connect(result,mix.inputs[1]);connect(tile.outputs[0],mix.inputs[2])
        result=mix.outputs[0]
        bumptex=tile.outputs[1]
    connect(result,bs.inputs[0])
    if not glass:
        bump=nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value=.42 if paved else .24
        bump.inputs['Distance'].default_value=.014 if paved else .006
        bump.invert=paved
        connect(bumptex,bump.inputs['Height'])
        connect(bump.outputs[0],bs.inputs['Normal'])
    return m

class Wall:
    def __init__(self,g,a,b):
        self.g=g
        self.a=a
        self.w=(b-a).length
        self.t=(b-a).normalized()
        self.n=Z.cross(self.t)
    def p(self,u,d,z):return self.a+u*self.t+d*self.n+z*Z
    def box(self,name,u,d,z,w,b,h,mat):
        self.g.box(name,self.p(u,d,z),(w,b,h),mat,self.t)
    def bar(self,name,v1,v2,r,mat,sides=7):
        self.g.pipe(name,self.p(*v1),self.p(*v2),r,mat,sides)
    def face(self,name,coords,d,mat):
        self.g.face(name,[self.p(u,d,z) for u,z in reversed(coords)],mat)
    def label(self,body,u,d,z,w,key):
        c.u.label(self.g,'Pismo',body,self.p(u,d,z),self.n,w,key)

def pave(ground,g,name,a,b,w,mat,lift,div=.46):
    # Subdivide along both axes so the curb, drain and paving follow the ground mesh.
    path=b-a
    path.z=0
    side=Z.cross(path.normalized())
    nx,ny=max(1,ceil(path.length/div)),max(1,ceil(w/div))
    for i in range(nx+1):
        curr=[]
        for j in range(ny+1):
            p=a+path*(i/nx)+side*w*(j/ny-.5)
            p.z=ground(p)+lift
            curr.append(p)
        if i:
            for j in range(ny):
                g.face(name,[prev[j],curr[j],curr[j+1]],mat)
                g.face(name,[prev[j],curr[j+1],prev[j+1]],mat)
        prev=curr

