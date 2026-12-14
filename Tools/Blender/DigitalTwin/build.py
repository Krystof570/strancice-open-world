"""Compose the reviewed V0.7.5 delta over the frozen V0.7 snapshot in Blender 4.3."""
from collections import defaultdict, Counter
from pathlib import Path
from math import cos,sin,tau,ceil
import json
import random
import sys
import re
import bpy
import bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from render import camera,SHOTS,ROOT
import world_base as c
from preview_layers import replace,surface
geo=c.u.original
Z=Vector((0,0,1))
rng=random.Random(7410)
TEMP=ROOT/'Saved/V075'
OUT=ROOT/'Geo/DigitalTwin'
ART=ROOT/'Assets/Source/DigitalTwin'
plan=c.read(TEMP/'plan.json')
sc=bpy.context.scene
assert tuple(sc['origin_en_bpv_m'])==tuple(plan['origin_en_bpv_m']) and sc.get('v07_visual_variant')=='Day'
assert not sc.get('v075')
baseline=c.signature(sc)
assert baseline==c.read(ROOT/'Geo/RealisticWorld/Previews/Square_Before.json')['geographic_mesh']
assert sc['v07_geographic_sha256']==baseline['sha256']
root=c.collection('V075 · Strančice')
layers={}
def layer(name):
    if name not in layers: layers[name]=c.collection('DT_'+name,root)
    return layers[name]

palette={
'Bed':'#564e3e','Bank':'#60673e','Stone':'#888375','Stone2':'#a59c8b','Mortar':'#69665b',
'Timber':'#815f45','Pine':'#a98663','Faded':'#867b68','Wire':'#254a3b','Steel':'#586265',
'Kerb':'#aba597','Paint':'#ece9da','Paver':'#b8b2a1','Asphalt':'#555657','Pond':'#505c31',
'Stream':'#415346','GrassCourt':'#68834a','Clay':'#ae6346','SchoolCourt':'#6a7b60',
'RedCourt':'#9b5142','Play':'#7b894a','GreenPlay':'#607a43','Sand':'#cfb482','Sun':'#e5a528',
'Red':'#b34a36','Net':'#bcbdb2','Bark':'#544839','L0':'#2f4926','L1':'#445f2e','L2':'#597738',
'L3':'#73904a','L4':'#687f36','Reed':'#76783a','Dry':'#a5975f','Rubber':'#393b39',
'Light':'#f0ebd8','Blue':'#3e677a','Ochre':'#d99832','Gutter':'#4e4b46','Plaster':'#ece9dd'}
def material(key):
    name='DT_'+key
    if name in bpy.data.materials:return bpy.data.materials[name]
    col=geo.linear_hex(palette[key])
    m=bpy.data.materials.new(name)
    m.diffuse_color=col
    m.use_nodes=True
    nodes=m.node_tree.nodes
    link=m.node_tree.links.new
    bs=nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value=col
    water=key in ('Pond','Stream')
    metal=key in ('Wire','Steel','Gutter')
    bs.inputs['Roughness'].default_value=.155 if water else .44 if metal else .85
    bs.inputs['Metallic'].default_value=.56 if metal else 0
    if water:bs.inputs['IOR'].default_value=1.333
    if key not in ('Net','Paint','Rubber','Blue'):
        tex=nodes.new('ShaderNodeTexNoise')
        tex.inputs['Scale'].default_value=5 if water else 13 if key in ['Stone','Stone2','Asphalt','Paver'] else 2.8
        tex.inputs['Detail'].default_value=4.5
        xyz=nodes.new('ShaderNodeNewGeometry')
        link(xyz.outputs['Position'],tex.inputs['Vector'])
        noise=nodes.new('ShaderNodeValToRGB')
        for el,factor,t in zip(noise.color_ramp.elements,[.50,1.36],[.23,.77]):
            el.position=t
            el.color=tuple(min(1,v*factor) for v in col[:3])+(1,)
        link(tex.outputs['Fac'],noise.inputs[0])
        link(noise.outputs[0],bs.inputs['Base Color'])
        bump=nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value=.16 if water else .31
        bump.inputs['Distance'].default_value=.024 if water else .014
        link(tex.outputs['Fac'],bump.inputs['Height'])
        link(bump.outputs[0],bs.inputs['Normal'])
    return m

def point(xyz):
    return Vector((xyz[0],-xyz[1],xyz[2]))
def direction(v):
    return Vector((v[0],-v[1],0)).normalized()
def emit(batch,group,lod=0):
    old=geo.material
    geo.material=material
    try: result=batch.build()
    finally: geo.material=old
    for ob in result:
        ob.name='DT_'+ob.name
        ob['dt_group']=group
        ob['dt_lod']=lod
        ob['collision']=False
        c.collect(ob,layer(group))
    return result

def tri(batch,name,faces,key):
    for face in faces:batch.face(name,[point(v) for v in face],key)

def material_changes():
    # Preserve the baked land-use attribute that was being lost when the grass PBR was applied.
    grass=next(o for o in sc.objects if o.name.startswith('DMR_')).material_slots[0].material.copy()
    grass.name='DT_Landcover'
    nodes=grass.node_tree.nodes
    link=grass.node_tree.links.new
    bs=nodes['Principled BSDF']
    attr=nodes.new('ShaderNodeVertexColor')
    attr.layer_name='Landcover'
    mix=nodes.new('ShaderNodeMixRGB')
    mix.blend_type='MULTIPLY'
    mix.inputs[0].default_value=.65
    link(attr.outputs['Color'],mix.inputs[1])
    link(bs.inputs['Base Color'].links[0].from_socket,mix.inputs[2])
    link(mix.outputs[0],bs.inputs['Base Color'])
    tones={'Terra':'#ba6546','Brick':'#934c37','Silver':'#a8a8a3','Slate':'#47474a','Zinc':'#767679'}
    roofs={k:surface('RoofCeramic' if k in ('Terra','Brick') else 'RoofMetal','V075',v) for k,v in tones.items()}
    for key,m in roofs.items():
        paint=next(n for n in m.node_tree.nodes if n.type=='MIX_RGB')
        paint.inputs[0].default_value=.89
    changed=[]
    for o in sc.objects:
        if o.name.startswith('DMR_'):replace(o,grass)
        match=re.fullmatch(r'RÚIAN ([^ ]+) · Roof(?:\.\d+)?',o.name)
        if match and match[1] in plan['roofs']:
            key=match[1]
            replace(o,roofs[plan['roofs'][key]['tone']])
            changed.append(key)
        if str(o.get('ruian_id'))=='14545942' and o.name.startswith('Facade.'):
            replace(o,material('Plaster'))
    return sorted(changed)

def shore():
    # Replace only the cells intersected by water. Retain all other coordinates and vertex colours.
    cells=defaultdict(dict)
    matches=[]
    old=[o for o in sc.objects if 'height_status' in o]
    assert len(old)==len(plan['water'])
    for row in plan['water']:
        key=row['id']
        level=row['level']
        obj,=[o for o in old if abs(o.data.vertices[0].co.z-level)<.0002]
        obj['dt_water']=key
        replace(obj,material('Pond'))
        batch=geo.Geometry()
        for tile,idx,dry,bed in row['cuts']:
            assert idx not in cells[tile]
            cells[tile][idx]=(dry,bed)
        for av,bv in row['banks']:
            a,b=point(av),point(bv)
            lo=Vector((a.x,a.y,level-.24));hi=Vector((b.x,b.y,level-.24))
            stone=key=='50950949' and (av[1]<1113 or (av[0]>833 and av[1]<1148))
            batch.face('Rim_'+key,[lo,hi,b,a],'Mortar' if stone else 'Bank')
            if stone:
                count=max(1,ceil((b-a).length/.66))
                for i in range(count):
                    s,t=a.lerp(b,i/count),a.lerp(b,(i+1)/count)
                    v=t-s
                    v.z=0
                    if v.length<.05:continue
                    layers_n=max(1,ceil((min(s.z,t.z)-level+.08)/.235))
                    for j in range(layers_n):
                        z=level-.08+(j+.5)*.23
                        center=(s+t)*.5
                        center.z=z
                        batch.box('Stones_'+key,center,(v.length*.974,.185+rng.random()*.06,.217),rng.choice(['Stone','Stone2']),v)
        emit(batch,'Banks_'+key)
        matches.append((key,obj.name,len(row['cuts'])))
    for tile,changes in cells.items():
        ob=bpy.data.objects[tile]
        old=ob.data
        assert ob.location.length<.0001
        verts=[v.co[:] for v in old.vertices]
        colors=[item.color[:] for item in old.color_attributes['Landcover'].data]
        refs={tuple(round(x,4) for x in v):i for i,v in enumerate(verts)}
        faces=[];mud=[]
        for i,face in enumerate(old.polygons):
            if i not in changes:
                faces.append(tuple(face.vertices))
                continue
            origin=face.center
            for typ,tris in enumerate(changes[i]):
                for t in tris:
                    indices=[]
                    for v in t:
                        co=point(v)
                        assert abs(origin.x-co.x)<8.05 and abs(origin.y-co.y)<8.05,(tile,i)
                        key=tuple(round(x,4) for x in co)
                        if key not in refs:
                            refs[key]=len(verts)
                            verts.append(co[:])
                            colors.append(colors[face.vertices[0]])
                        indices.append(refs[key])
                    if len(set(indices))<3:continue
                    if typ:mud.append(len(faces))
                    faces.append(indices)
        m=bpy.data.meshes.new(tile+'_Shore')
        m.from_pydata(verts,[],faces)
        assert not m.validate(),tile
        m.update()
        m.materials.append(ob.material_slots[0].material)
        m.materials.append(material('Bed'))
        m.color_attributes.new(name='Landcover',type='BYTE_COLOR',domain='POINT').data.foreach_set('color',np.asarray(colors,np.float32).ravel())
        m.polygons.foreach_set('use_smooth',np.ones(len(faces),np.bool_))
        for idx in mud:m.polygons[idx].material_index=1
        ob.data=m
        ob.material_slots[0].link='DATA'
        ob['dt_modified_cells']=len(changes)
    return matches

def surface_bvh(layers):
    coords=[];polys=[]
    for o in sc.objects:
        if o.get('source_layer') not in layers:continue
        start=len(coords)
        coords.extend(o.matrix_world @ v.co for v in o.data.vertices)
        polys.extend(tuple(start+i for i in p.vertices) for p in o.data.polygons)
    return BVHTree.FromPolygons(coords,polys)

def along_ground(v,tree,extra):
    hit=tree.ray_cast(v+Z*5,-Z,10)[0]
    return (hit if hit is not None else v+Z*.13)+Z*extra

def roadwork():
    asphalt=surface_bvh({'Asphalt','Setts'})
    batch=geo.Geometry()
    for item in plan['walks']:
        name='Walk_'+item['id']
        tri(batch,name,item['tris'],'Paver')
        counts=Counter()
        for t in item['tris']:
            for a,b in zip(t,t[1:]+t[:1]):
                counts[tuple(sorted([tuple(a),tuple(b)]))]+=1
        for (u,v),n in counts.items():
            if n==1:
                a,b=point(u),point(v)
                batch.face(name,[a,b,b-Z*.28,a-Z*.28],'Kerb')
    for face in plan['deck']['tris']:
        deck=[]
        for v in face:
            pos=point(v)
            hit=asphalt.ray_cast(pos+Z*5,-Z,10)[0]
            deck.append(hit+Z*.001 if hit is not None else pos)
        batch.face('Deck_706995355',deck,'Asphalt')
    for kind,coords in plan['markings']:
        path=[point(v) for v in coords]
        if kind=='kerb':
            for a,b in zip(path,path[1:]):
                batch.beam('Kerb',a+Z*.127,b+Z*.127,.185,.235,'Kerb')
        else:
            for a,b in zip(path,path[1:]):
                offset=Z.cross(b-a).normalized()*.053
                batch.face('Edge_'+kind,[along_ground(p,asphalt,.012) for p in [a-offset,b-offset,b+offset,a+offset]],'Paint')
    # Remove the erroneous centre dashes only inside the reviewed section.
    path=[point(v) for v in plan['rev_axis']]
    for o in sc.objects:
        if o.get('source_layer')!='Marking':continue
        bm=bmesh.new()
        bm.from_mesh(o.data)
        delete=[]
        for f in bm.faces:
            p=o.matrix_world@f.calc_center_median()
            if 780<p.x<854 and -1020<p.y<-973 and any((q.xy-p.xy).length<.72 for q in path):
                delete.append(f)
        if delete:
            bmesh.ops.delete(bm,geom=delete,context='FACES')
            bm.to_mesh(o.data)
            o['dt_removed_paint']=len(delete)
        bm.free()
    built=emit(batch,'Street')
    for ob in built:
        if ob.name.startswith('DT_Walk'):
            ob.data.materials[0]=surface('Sidewalk','Day','#bdb9ac')
        if ob.name.startswith('DT_Deck'):
            ob.data.materials[0]=surface('Asphalt','Day','#e1dddb')
    for item in plan['streams']:
        batch=geo.Geometry()
        tri(batch,'Stream_'+item['id'],item['tris'],'Stream')
        emit(batch,'Watercourse_'+item['id'].split('-')[0])

def fence(row):
    style=row['style']
    h={'HighMesh':3.3,'Timber':1.32,'Mesh':1.5,'LowRail':.82,'Wall':1.55}[style]
    paths=[point(v) for v in row['points']]
    obj=geo.Geometry()
    name='Fence_'+row['id']
    wire=style in ('Mesh','HighMesh')
    for p in paths:
        obj.pipe(name,p-Z*.21,p+Z*(h+.08),.043 if wire else .075,'Wire' if wire else 'Stone',8)
    for a,b in zip(paths,paths[1:]):
        flat=b-a
        flat.z=0
        if flat.length<.01:continue
        if wire:
            for j in range(1,ceil(h/.225)+1):
                z=h*j/ceil(h/.225)
                obj.pipe(name,a+Z*z,b+Z*z,.012 if j in (1,ceil(h/.225)) else .004,'Wire',4)
            count=ceil(flat.length/.17)
            for i in range(1,count):
                p=a.lerp(b,i/count)
                obj.pipe(name,p+Z*.12,p+Z*h,.005,'Wire',4)
        else:
            for z in [.4,h-.15]:
                obj.pipe(name,a+Z*z,b+Z*z,.032,'Steel' if style!='LowRail' else 'Timber',6)
            if style=='LowRail':continue
            base=.46 if style=='Timber' else h
            shift=Z.cross(flat).normalized()*.108
            obj.prism(name,[a-shift-Z*.25,b-shift-Z*.25,b+shift-Z*.25,a+shift-Z*.25],
                      [a-shift+Z*base,b-shift+Z*base,b+shift+Z*base,a+shift+Z*base],'Stone')
            obj.beam(name,a+Z*base,b+Z*base,.235,.075,'Stone2')
            if style=='Wall':continue
            n=ceil(flat.length/.128)
            for i in range(n):
                p=a.lerp(b,(i+.5)/n)
                obj.box(name,p+Z*(base+h)*.5,(flat.length/n*.90,.044,h-base+rng.uniform(-.026,.026)),
                        rng.choice(['Timber','Timber','Faded','Pine']),flat)
    group='Sport_'+row['id'].split('-')[1][:9] if row['id'].startswith('court') else ('West' if row['id'].startswith('rev') else 'Park' if row['id'].startswith('mini') else 'Pond')
    emit(obj,'Fence_'+group)

def accessory(batch,name,kind,coords,axis):
    p=point(coords)
    u=direction(axis)
    v=Z.cross(u)
    at=lambda x,y,h:p+x*u+y*v+h*Z
    def box(x,y,z,w,d,h,key):
        batch.box(name,at(x,y,z),(w,d,h),key,u)
    if kind=='Swing':
        for side in (-1,1):
            for f in (-1,1):
                batch.pipe(name,at(side*1.35,f*.90,-.24),at(side*1.35,0,2.38),.068,'Pine',8)
            box(1.35*side,0,1.08,.105,1.08,.095,'Red')
            for x in (-.20,.20):
                batch.pipe(name,at(side*.59+x,0,.49),at(side*.59+1.35*x,0,2.38),.014,'Steel',6)
            box(.59*side,0,.46,.49,.30,.064,'Rubber')
        box(0,0,2.38,3.05,.14,.15,'Blue')
    elif kind=='Seat':
        for side in (-1,1):
            box(side*.61,0,.18,.082,.48,.58,'Steel')
            box(side*.61,.22,.59,.056,.046,.68,'Steel')
        for i in range(4):box(0,-.18+i*.118,.47,1.62,.105,.047,'Pine')
        for i in range(3):box(0,.19,.63+i*.104,1.62,.042,.087,'Timber')
    elif kind=='Bin':
        batch.pipe(name,at(0,0,-.13),at(0,0,.80),.202,'Steel',16)
        batch.pipe(name,at(0,0,.802),at(0,0,.811),.173,'Rubber',16)
        for i in range(14):
            a=tau*i/14
            batch.box(name,at(.206*sin(a),.206*cos(a),.43),(.069,.025,.66),'Timber',cos(a)*u-sin(a)*v)
    elif kind=='Pole':
        batch.pipe(name,p-Z*.4,p+7.2*Z,.16,'Stone2',10,radius_end=.098)
        batch.pipe(name,at(0,0,5.9),at(0,1.14,6.42),.038,'Steel',6)
        box(0,1.29,6.41,.29,.74,.12,'Steel')
        box(0,1.29,6.34,.235,.65,.035,'Light')
    else:
        box(0,0,.07,2.10,2.10,.29,'Sand')
        for side in (-1,1):
            box(1.09*side,0,.08,.105,2.24,.39,'Timber')
            box(0,1.09*side,.08,2.08,.105,.39,'Timber')
            box(side,0,.302,.31,2.32,.068,'Pine')

def courts():
    for item in plan['grounds']:
        batch=geo.Geometry()
        key=item['id']
        tri(batch,'Court_'+key,item['surface'],item['style'])
        tri(batch,'Lines_'+key,item['lines'],'Paint')
        for center,axis,half in item['goals']:
            c0=point(center)
            u=direction(axis)
            v=Z.cross(u)
            h=2.44 if half>3 else 2.0
            name='Goal_'+key
            def pos(y,z):return c0+y*v+Z*z
            for sign in (-1,1):
                a=pos(sign*half,-.17)
                b=pos(sign*half,h)
                batch.pipe(name,a,b,.059,'Light',10)
                batch.pipe(name,b,a+u*.88,.04,'Steel',8)
                batch.pipe(name,a+Z*.2,a+u*.88+Z*.2,.04,'Steel',8)
            batch.pipe(name,pos(-half,h),pos(half,h),.06,'Light',10)
            for i in range(int(half*12)+1):
                y=-half+2*half*i/int(half*12)
                batch.pipe(name,pos(y,h),pos(y,.04)+u*.86,.007,'Net',3)
            for i in range(15):
                shift=u*(1-i/15)*.86+Z*(.04+(h-.04)*i/15)
                batch.pipe(name,pos(-half,0)+shift,pos(half,0)+shift,.007,'Net',3)
        for typ,p,axis in item['play']:
            accessory(batch,typ+'_'+key,typ,p,axis)
        emit(batch,'Sport_'+key)
    batch=geo.Geometry()
    for i,(typ,p,axis) in enumerate(plan['furniture']):
        accessory(batch,typ+str(i),typ,p,axis)
    emit(batch,'Furniture')
    batch=geo.Geometry()
    # North-east service wing of the school. A shallow cladding strip, not a change to the RÚIAN shell.
    u=Vector((3.71,-7.52,0)).normalized()
    center=Vector((740.895,-1135.68,6.45))+Z.cross(u)*.21
    outward=Z.cross(u)
    batch.box('SchoolInfill',center-outward*.115,(8.20,.20,3.98),'Gutter',u)
    for i in range(7):
        batch.box('SchoolInfill',center+u*(i-3)*1.12-Z*.36,(1.106,.084,2.36),'Sun',u)
        batch.box('SchoolInfill',center+u*(i-3)*1.12+Z*1.35,(1.07,.08,.91),'Blue',u)
    for i in [-1,1]:
        batch.box('SchoolInfill',center+u*4.05*i,(.23,.29,4.0),'Plaster',u)
    for dz in [-1.58,.85,1.84]:
        batch.box('SchoolInfill',center+Z*dz,(7.97,.115,.074),'Gutter',u)
    emit(batch,'School')

def crown(batch,name,origin,radius,base,count):
    # Irregular small branch clusters with paired matte leaves (no billboard cards).
    for i in range(count):
        a=i*2.39996
        z=rng.uniform(-.88,1)
        w=(1-z*z)**.5
        v=Vector((w*cos(a),w*sin(a),z))
        r=radius*rng.uniform(.49,.95)
        p=origin+r*v
        if i%4==0:batch.pipe(name,origin,p,.014*radius,'Bark',4)
        shade=min(4,max(0,base+rng.randint(-1,1)+int(z*1.8)))
        for j in range(6):
            axis=Vector((cos(a+j*1.03),sin(a+j*1.03),rng.uniform(-.55,1))).normalized()
            tangent=Z.cross(axis).normalized()
            scale=radius*rng.uniform(.23,.48)
            q=p+axis*scale*.43
            batch.face(name,[p,q-tangent*scale*.52, p+axis*scale-Z*scale*.22,q+tangent*scale*.52],
                       'L'+str(min(4,max(0,shade+rng.choice([0,0,1,-1])))),smooth=True)

def prototype(kind,k):
    obj=geo.Geometry()
    name=kind+str(k)
    if kind=='Tree':
        top=Z*rng.uniform(6.6,8.1)
        obj.pipe(name,-Z*.35,top,.26,'Bark',10,radius_end=.05)
        for i in range(18+k*3):
            a=2.4*i
            start=top*(.31+.027*i)
            end=start+Vector((cos(a)*(1-.17*k),sin(a)*(1-.17*k),1.0))*rng.uniform(1.62,2.87)
            obj.pipe(name,start,end,.108,'Bark',7,radius_end=.017)
            crown(obj,name,end,rng.uniform(1.53,2.21),1+k%2,94)
    elif kind=='Sedge':
        for _ in range(100):
            a=rng.random()*tau
            u=Vector((cos(a),sin(a),0))
            v=Z.cross(u)*rng.uniform(.008,.025)
            p=u*rng.uniform(.02,.38)-Z*.08
            q=p+u*.09+Z*rng.uniform(.22,.46)
            tip=q+u*rng.uniform(.07,.31)+Z*rng.uniform(.02,.34)
            key=rng.choice(['L2','L3','Reed','Reed','Dry'])
            obj.face(name,[p-v,p+v,q+v,q-v],key)
            obj.face(name,[q-v,q+v,tip],key)
    else:
        obj.pipe(name,-Z*.23,Z*.72,.034,'Bark',6)
        for i in range(6):
            a=i*2.4
            p=Vector((.37*cos(a),.36*sin(a),rng.uniform(.34,.89)))
            crown(obj,name,p,.55 if kind=='Hedge' else .74,1+k%3,48)
    return emit(obj,'Vegetation')[0]

def vegetate():
    originals=[o.location.copy() for o in sc.objects if o.instance_type=='COLLECTION' and o.get('source')]
    proxies={}
    count=Counter()
    def plant(kind,coords,scale):
        p=point(coords)
        if kind in ('Tree','Shrub') and any((q.xy-p.xy).length<(3.9 if kind=='Tree' else 1.05) for q in originals):
            return
        k=count[kind]%3
        id_=(kind,k)
        if id_ not in proxies:
            ob=proxies[id_]=prototype(kind,k)
        else:
            ob=proxies[id_].copy()
            layer('Vegetation').objects.link(ob)
        ob['dt_model']=kind+str(k)
        ob.location=p
        ob.rotation_euler.z=rng.random()*tau
        ob.scale=(scale,scale,scale*(.86+.15*k) if kind=="Tree" else scale)
        count[kind]+=1
    for kind,p,s in plan['foliage']:plant(kind,p,s)
    for hedge in plan['hedges']:
        for p in hedge:plant('Hedge',p,rng.uniform(.92,1.16))
    return dict(count)

def main():
    ART.mkdir(exist_ok=True,parents=True)
    stats=dict(source=baseline, roofs=material_changes(), ponds=shore())
    roadwork()
    for row in plan['borders']:fence(row)
    courts()
    stats['instances']=vegetate()
    sc['v075']='14 Dec 2026 | art pass, not measured construction'
    for name in SHOTS:camera(name)
    sc.camera=camera('Pivovarska')
    bpy.context.view_layer.update()
    stats['terrain_patches']={o.name:o['dt_modified_cells'] for o in sc.objects if o.get('dt_modified_cells')}
    stats['removed_marking_faces']=sum(o.get('dt_removed_paint',0) for o in sc.objects)
    stats['groups']={k:len(v.objects) for k,v in layers.items()}
    stats['scene_objects']=len(sc.objects)
    stats['signature_after']=c.signature(sc)
    c.dump(OUT/'build.json',stats)
    print('V075',stats['instances'],stats['groups'],flush=True)
    c.u.save(TEMP/'Strancice_V075.blend')

if __name__=='__main__':main()
