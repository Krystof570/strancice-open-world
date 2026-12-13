"""Tailor fictional residents from the CC0 MakeHuman mesh with one player-compatible rig."""
import argparse
from collections import defaultdict
from dataclasses import dataclass
import hashlib
import json
from math import cos, exp, pi, sin, tau
from pathlib import Path
import sys

import bpy
import numpy as np
from mathutils import Quaternion, Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
import asset_util as u

PIN="a8bc2d54ff0ac92e78ff71431b1023eda42bf482"
SOURCE="https://github.com/makehumancommunity/makehuman/tree/"+PIN+"/makehuman/data"
INPUTS=("base.obj","default_weights.mhw","default.mhskel")


@dataclass(frozen=True)
class Wardrobe:
    title:str
    source:str
    blend:float
    skin:str
    hair:str
    jacket:str
    pants:str
    shoes:str
    cut:str="short"
    eyewear:bool=False
    age_scale:float=1.
    role:str="civilian"


CAST={
    "Student_15":Wardrobe("Student, 15 let","caucasian-male-young",.46,"#c28e73","#473526","#697e52","#343f53","#ddd7c8","crop",False,.949,"student"),
    "Player_30":Wardrobe("Hráč, 30 let","caucasian-male-young",.80,"#bc886e","#352a22","#4a624e","#323439","#303232","short"),
    "Mother":Wardrobe("Matka","caucasian-female-old",.55,"#bf8e77","#5b4439","#90634b","#43353a","#535153","bob"),
    "Father":Wardrobe("Otec","caucasian-male-old",.67,"#b68b73","#535456","#60716a","#44484a","#48382c","receded"),
    "Partner":Wardrobe("Partnerka","asian-female-young",.65,"#bc9676","#342b29","#785766","#34333c","#332932","bob"),
    "Teacher":Wardrobe("Učitel","caucasian-male-old",.29,"#c39984","#5a4741","#534f56","#5e5a56","#382e29","short",True,1.,"teacher"),
    "Shopkeeper":Wardrobe("Prodavač","caucasian-male-young",.38,"#bd8b69","#533925","#69504a","#3c4d53","#5e5046","crop",False,1.,"apron"),
    "Police":Wardrobe("Policista","asian-male-young",.54,"#b48869","#38332e","#303f54","#303d50","#292c2d","short",False,1.,"police"),
    "Walker_01":Wardrobe("Chodec 01","african-male-young",.84,"#936344","#302722","#a37949","#4e595f","#333c45","crop"),
    "Walker_02":Wardrobe("Chodkyně 02","caucasian-female-young",.67,"#c59174","#9c6042","#4c6978","#555152","#614b39","bob"),
    "Walker_03":Wardrobe("Chodec 03","asian-male-young",.77,"#b48b69","#31302d","#665877","#474b4b","#383638","short",True),
}
BONES={
    "root":(None,None),
    "pelvis":("spine05","root"),
    "spine_01":("spine04","pelvis"),
    "spine_02":("spine03","spine_01"),
    "spine_03":("spine02","spine_02"),
    "neck_01":("neck01","spine_03"),
    "head":("head","neck_01"),
}
for side in ("l","r"):
    tag="."+side.upper()
    BONES.update({
        "clavicle_"+side:("clavicle"+tag,"spine_03"),
        "upperarm_"+side:("upperarm01"+tag,"clavicle_"+side),
        "lowerarm_"+side:("lowerarm01"+tag,"upperarm_"+side),
        "hand_"+side:("wrist"+tag,"lowerarm_"+side),
        "thigh_"+side:("upperleg01"+tag,"pelvis"),
        "calf_"+side:("lowerleg01"+tag,"thigh_"+side),
        "foot_"+side:("foot"+tag,"calf_"+side),
        "ball_"+side:("toe1-1"+tag,"foot_"+side),
    })


def keep_source_bone(name):
    side=name.rsplit(".",1)[-1].lower()
    base=name.split(".")[0]
    for prefix,to in (("clavicle","clavicle"),("shoulder","clavicle"),("upperarm","upperarm"),
                      ("lowerarm","lowerarm"),("wrist","hand"),("finger","hand"),("metacarpal","hand"),
                      ("upperleg","thigh"),("lowerleg","calf"),("foot","foot"),("toe","ball")):
        if base.startswith(prefix) and side in {"l","r"}: return to+"_"+side
    if base.startswith(("pelvis","root","special")): return "pelvis"
    if base in {"spine04","spine05"}: return "spine_01"
    if base=="spine03": return "spine_02"
    if base.startswith(("spine","breast")): return "spine_03"
    if base.startswith("neck"): return "neck_01"
    return "head"


def objs(path):
    v,uv,body=[],[],[]
    group=""
    with path.open(encoding="utf-8") as file:
        for line in file:
            pieces=line.strip().split()
            if not pieces: continue
            key, *row=pieces
            if key=="v": v.append(tuple(map(float,row[:3])))
            elif key=="vt": uv.append(tuple(map(float,row[:2])))
            elif key=="g": group=row[0]
            elif key=="f" and group=="body":
                body.append(tuple(tuple(int(p)-1 for p in s.split("/")[:2]) for s in row))
    return np.array(v),uv,body


class HumanSource:
    def __init__(self,src):
        self.src=src
        self.original,self.uv,self.faces=objs(src/"base.obj")
        self.rig=json.loads((src/"default.mhskel").read_text())
        self.body_indices={i for face in self.faces for i,_ in face}
        self.base_height=max(self.original[i][1] for i in self.body_indices)
        self.floor_y=min(self.original[i][1] for i in self.body_indices)
        self.scale=1.765/(self.base_height-self.floor_y)
        raw=json.loads((src/"default_weights.mhw").read_text())["weights"]
        self.weights=defaultdict(lambda:defaultdict(float))
        for name, entries in raw.items():
            dest=keep_source_bone(name)
            for i,value in entries:
                if i in self.body_indices:
                    self.weights[i][dest]+=value
        self.joints={}
        for name,(origin,parent) in BONES.items():
            if origin is None:
                self.joints[name]=(Vector((0,0,0)),Vector((0,0,.20)))
                continue
            basename=origin
            if basename+"____head" not in self.rig["joints"]:
                basename="metacarpal2"+origin[-2:]
            p,q=(self.map(self.original[self.rig["joints"][basename+"____"+side]].mean(axis=0))
                 for side in ("head","tail"))
            self.joints[name]=(p,q)
        next_tip={"pelvis":"spine_01","spine_01":"spine_02","spine_02":"spine_03","spine_03":"neck_01","neck_01":"head"}
        for s in ("l","r"):
            next_tip.update({a+"_"+s:b+"_"+s for a,b in (("clavicle","upperarm"),("upperarm","lowerarm"),
                ("lowerarm","hand"),("thigh","calf"),("calf","foot"),("foot","ball"))})
        for name,next_ in next_tip.items():
            self.joints[name]=(self.joints[name][0],self.joints[next_][0])

    def map(self,point):
        x,z,y=point
        return Vector((y*self.scale,x*self.scale,(z-self.floor_y)*self.scale))

    def shape(self,wardrobe):
        new=self.original.copy()
        path=self.src/(wardrobe.source+".target")
        for l in path.read_text().splitlines():
            if l.startswith("#") or not l.strip():continue
            i,x,y,z=l.split()[:4]
            i=int(i)
            amount=wardrobe.blend*(.72 if self.original[i,1]<5.9 else 1.)
            new[i]+=np.array([float(x),float(y),float(z)])*amount
        # The limbs remain close to the authored shared bind skeleton.
        new[:,1]=np.clip(new[:,1],self.floor_y,self.base_height+.17)
        if wardrobe.role=="student":
            centre=(self.floor_y+self.base_height)*.5
            new[:,0]*=1-.065*np.clip((new[:,1]-centre)/5,0,1)
        return [self.map(p) for p in new],new


def armature(src):
    d=bpy.data.armatures.new("StranciceResidents")
    ob=bpy.data.objects.new("StranciceResidents",d)
    bpy.context.collection.objects.link(ob)
    u.original.select([ob])
    bpy.ops.object.mode_set(mode="EDIT")
    for n,(_,parent) in BONES.items():
        bone=d.edit_bones.new(n)
        bone.head,bone.tail=src.joints[n]
        if parent: bone.parent=d.edit_bones[parent]
        bone.align_roll(Vector((1,0,0)))
    bpy.ops.object.mode_set(mode="OBJECT")
    return ob


def bind(obj,rig,rows):
    maps={}
    for i,weights in enumerate(rows):
        selected=sorted(((n,w) for n,w in weights.items() if w>.00001),key=lambda p:-p[1])[:4]
        total=sum(w for _,w in selected)
        for n,w in selected:
            if n not in maps: maps[n]=obj.vertex_groups.new(name=n)
            maps[n].add([i],w/total,"REPLACE")
    obj.parent=rig
    mod=obj.modifiers.new("Resident skin","ARMATURE")
    mod.object=rig


def create_surface(label,entries,co,uv,smooth,rig,skin_weights):
    if not entries: return None
    ids={}
    loops=[]
    for face in entries:
        for v,_ in face:
            if v not in ids: ids[v]=len(ids)
        loops.append([ids[v] for v,_ in face])
    med=bpy.data.meshes.new(label)
    med.from_pydata([co[i] for i in ids],[],loops)
    med.update()
    ob=bpy.data.objects.new(label,med)
    bpy.context.collection.objects.link(ob)
    med.materials.append(u.material(label))
    us=med.uv_layers.new(name="MakeHuman UV")
    for polygon,face in zip(med.polygons,entries):
        polygon.use_smooth=smooth
        for loop,(_,uid) in zip(polygon.loop_indices,face):
            us.data[loop].uv=uv[uid]
    weights=[]
    for i in ids:
        ws=skin_weights.get(i)
        weights.append(ws if ws else {"head":1.})
    bind(ob,rig,weights)
    return ob


def acc_materials(w):
    extra={
        "Skin":(w.skin,.53,0,None,0),"Hair":(w.hair,.48,.0,"Polymer",0),
        "Jacket":(w.jacket,.74,0,"Textile",0),"Collar":(w.jacket,.64,0,"Textile",0),
        "Pants":(w.pants,.78,0,"Textile",0),"Shoes":(w.shoes,.48,0,"Polymer",0),
        "Iris":("#62523d" if w.cut in {"bob","crop"} else "#516660",.24,0,None,0),
        "Pupil":("#12171b",.18,0,None,0),"Sclera":("#d7cabe",.38,0,None,0),
        "Canvas":("#675e54",.71,0,"Textile",0),"Badge":("#ccad64",.37,.54,None,0),
    }
    u.FINISH.update(extra)
    hair=u.material("Hair")
    hair_nodes=hair.node_tree.nodes
    hair_links=hair.node_tree.links
    strands=hair_nodes.new("ShaderNodeTexNoise")
    strands.inputs["Scale"].default_value=112
    grain=hair_nodes.new("ShaderNodeBump")
    grain.inputs["Strength"].default_value=.31
    grain.inputs["Distance"].default_value=.0007
    hair_links.new(strands.outputs["Fac"],grain.inputs["Height"])
    hair_shader=hair_nodes.get("Principled BSDF")
    hair_links.new(grain.outputs["Normal"],hair_shader.inputs["Normal"])
    roughness=hair_shader.inputs["Roughness"]
    for link in list(roughness.links):
        hair_links.remove(link)
    roughness.default_value=.74
    skin=u.material("Skin")
    bs=skin.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Subsurface Weight"].default_value=.11
    bs.inputs["Subsurface Radius"].default_value=(1,.38,.20)
    bs.inputs["Subsurface Scale"].default_value=.013
    ns=skin.node_tree.nodes
    lk=skin.node_tree.links
    rough=ns.new("ShaderNodeTexNoise")
    rough.inputs["Scale"].default_value=235
    bump=ns.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value=.16
    bump.inputs["Distance"].default_value=.002
    lk.new(rough.outputs["Fac"],bump.inputs["Height"])
    lk.new(bump.outputs["Normal"],bs.inputs["Normal"])


def soften_cut_edges(faces, coordinates):
    """Round the garment cut without moving the underlying anatomical surfaces."""
    edges=defaultdict(int)
    for face in faces:
        ids=[i for i,_ in face]
        for a,b in zip(ids,ids[1:]+ids[:1]):
            edges[tuple(sorted((a,b)))]+=1
    adjacent=defaultdict(list)
    for (a,b),total in edges.items():
        if total==1:
            adjacent[a].append(b)
            adjacent[b].append(a)
    for _ in range(7):
        update={i:coordinates[i].lerp(sum((coordinates[j] for j in neighbors),Vector())/len(neighbors),.42)
                for i,neighbors in adjacent.items() if len(neighbors)==2}
        for i,p in update.items():
            coordinates[i]=p


def outfit(src,w,rig):
    acc_materials(w)
    co,new=src.shape(w)
    hood=src.joints["neck_01"][0].z
    fingers=(src.joints["hand_l"][0].y+src.joints["lowerarm_l"][0].y)*.55
    category=defaultdict(list)
    normals=defaultdict(Vector)
    head_pts=[]
    for face in src.faces:
        indices=[i for i,_ in face]
        pts=[co[i] for i in indices]
        p=sum(pts,Vector())/len(pts)
        n=(pts[1]-pts[0]).cross(pts[2]-pts[0]).normalized()
        for i in indices:
            if i not in normals: normals[i]=Vector((0,0,0))
            normals[i]+=n
        is_hand=abs(p.y)>fingers and p.z>.98
        top_shirt=hood+.031
        if p.z>top_shirt or is_hand:
            category["Skin"].append(face)
            if p.z>top_shirt: head_pts.extend(pts)
        elif p.z<.099:
            continue
        elif p.z<.962 and abs(p.y)<.305:
            category["Pants"].append(face)
        else:
            category["Jacket"].append(face)
            if (abs(p.y)>fingers-.042 and p.z>1.0) or (p.z>top_shirt-.040 and abs(p.y)<.15):
                category["Skin"].append(face)
        if p.z>hood+.17 and not is_hand:
            hairline=hood+(.295 if w.cut=="receded" else .256)
            hairline-=max(0,.1-p.x)*(.68 if w.cut=="bob" else .48)
            hairline+=.009*cos(p.y*38)+(.013*p.y/.083 if w.cut in ("short","bob") else 0)
            if p.z>hairline:
                category["Hair"].append(face)
    objects=[]
    for label,faces in category.items():
        inflate=0.0 if label=="Skin" else {"Jacket":.025,"Pants":.014,"Hair":(.006 if w.cut=="crop" else .012)}[label]
        points=[p+normals[i].normalized()*inflate if i in normals else p for i,p in enumerate(co)]
        if label in ("Jacket","Pants","Hair"):
            soften_cut_edges(faces,points)
        obj=create_surface(label,faces,points,src.uv,True,rig,src.weights)
        if label in ("Jacket","Pants"):
            layer=obj.modifiers.new("Finished fabric edge","SOLIDIFY")
            layer.thickness=.003
            u.original.select([obj])
            bpy.ops.object.modifier_move_up(modifier=layer.name)
            bpy.ops.object.modifier_apply(modifier=layer.name)
        objects.append(obj)
    g=u.Geometry()
    for side in ("l","r"):
        foot=src.joints["foot_"+side][0]
        u.capsule(g,"shoe_"+side,(foot.x+.077,foot.y,.050),(.260,.120,.095),"Shoes",24)
        u.capsule(g,"shoe_"+side,(foot.x+.067,foot.y,.012),(.276,.124,.021),"Trim",22)
        u.capsule(g,"shoe_"+side,(foot.x,foot.y,.086),(.117,.108,.107),"Shoes",18)
        for t in (0,.021,.042,.063):
            g.beam("shoe_"+side,(foot.x+t,foot.y-.029,.086),(foot.x+t-.008,foot.y+.028,.086),.006,.006,"FabricTrim")
        head_key="eye."+side.upper()+"____head"
        inds=src.rig["joints"][head_key]
        eye=src.map(new[inds].mean(axis=0))
        g.pipe("eyes",eye-Vector((.004,0,0)),eye+Vector((.011,0,0)),.0117,"Sclera",22)
        g.pipe("eyes",eye+Vector((.011,0,0)),eye+Vector((.0122,0,0)),.0050,"Iris",16)
        g.pipe("eyes",eye+Vector((.0122,0,0)),eye+Vector((.0125,0,0)),.0025,"Pupil",12)
        sign=1 if side=="l" else -1
        eyebrow=[Vector((eye.x+.019,eye.y+sign*(t-.5)*.032,eye.z+.025+.006*sin(pi*t))) for t in (0,.25,.5,.75,1)]
        for a,b in zip(eyebrow,eyebrow[1:]): g.pipe("eyes",a,b,.0025,"Hair",7)
        if w.eyewear:
            pts=[(eye.x+.031,eye.y+.023*cos(tau*i/20),eye.z+.016*sin(tau*i/20)) for i in range(20)]
            for a,b in zip(pts,pts[1:]+pts[:1]): g.pipe("eyes",a,b,.0017,"Trim",6)
            g.beam("eyes",(eye.x+.031,eye.y-sign*.023,eye.z+.003),(eye.x+.031,0,eye.z+.004),.003,.003,"Trim")
    # Tailored placket and independent accessories.
    def jacket_x(z):
        return max((co[i].x for i in src.body_indices if abs(co[i].y)<.030 and abs(co[i].z-z)<.028),default=.122)+.027
    if w.role=="apron":
        for z,wh in ((1.38,.26),(1.15,.42),(.91,.42),(.85,.37)):
            if z==1.38: panels=[]
            panels.append([(jacket_x(z),wh*.5*t,z) for t in (-1,-.5,0,.5,1)])
        u.strip(g,"torso_trim",panels,"Canvas")
        for side in (-1,1):
            g.beam("torso_trim",(.10,side*.132,1.38),(.03,side*.098,1.46),.026,.009,"Canvas")
    else:
        zipper=[(jacket_x(z),0,z) for z in np.linspace(.995,1.414,17)]
        for a,b in zip(zipper,zipper[1:]):
            g.pipe("torso_trim",a,b,.005,"Trim",6)
        u.capsule(g,"torso_trim",(jacket_x(1.37)+.003,0,1.37),(.017,.014,.025),"Aluminum",12)
    if w.role=="police":
        g.box("torso_trim",(jacket_x(1.31)+.009,.095,1.31),(.018,.056,.031),"Badge")
        u.label(g,"torso_trim","POLICIE",(jacket_x(1.26)+.018,-.095,1.26),(1,0,0),.097,"Plate")
        for side in (-1,1):
            g.box("torso_trim",(.09,side*.116,1.378),(.046,.070,.020),"Trim")
    if w.role=="student":
        u.capsule(g,"backpack",(-.157,0,1.228),(.148,.315,.373),"Canvas",26)
        u.capsule(g,"backpack",(-.228,0,1.177),(.040,.243,.151),"Trim",18)
        for sign in (-1,1):
            for a,b in zip(((.116,sign*.107,1.434),(.13,sign*.175,1.24),(-.084,sign*.146,1.064)),
                           ((.13,sign*.175,1.24),(-.084,sign*.146,1.064),(-.149,sign*.118,1.120))):
                g.beam("backpack",a,b,.047,.015,"Canvas")
    for o in g.build():
        bone=("foot_"+o.name[-1] if o.name.startswith("shoe_") else
              "head" if o.name.startswith("eyes") else "spine_03")
        bind(o,rig,[{bone:1.} for _ in o.data.vertices])
        objects.append(o)
    return objects


def rotate(rig,name,degrees):
    p=rig.pose.bones[name]
    q=p.bone.matrix_local.to_quaternion()
    turn=Quaternion()
    for axis,ang in zip(((1,0,0),(0,1,0),(0,0,1)),degrees):
        if ang: turn=Quaternion(axis,ang*pi/180)@turn
    p.rotation_mode="QUATERNION"
    p.rotation_quaternion=q.inverted()@turn@q


def pose(rig,action,t):
    for pb in rig.pose.bones:
        pb.rotation_mode="QUATERNION"
        pb.rotation_quaternion=Quaternion()
        pb.location=(0,0,0)
    rotations=defaultdict(lambda:[0.,0.,0.])
    wave=sin(t*tau)
    for side,sign in (("l",1),("r",-1)):
        rotations["upperarm_"+side]=[-sign*26,-sign*3,0]
        rotations["thigh_"+side]=[sign*6,0,0]
        rotations["lowerarm_"+side]=[0,-11,0]
    z=.006*wave
    if action in {"Walk","Run"}:
        speed=1 if action=="Walk" else 1.53
        z=.019*speed*(.5+.5*cos(tau*t*2))
        for side,sign in (("l",1),("r",-1)):
            a=wave*sign
            rotations["thigh_"+side]=[sign*3,-a*28*speed,0]
            rotations["calf_"+side]=[0,max(0,a)*53*speed,0]
            rotations["foot_"+side]=[0,max(0,-a)*18*speed,0]
            rotations["upperarm_"+side]=[-sign*30,a*19*speed,0]
            rotations["lowerarm_"+side]=[0,-(29 if speed==1 else 67),0]
        rotations["spine_03"]=[0,-3*speed,4*wave]
    if action in {"Sit","EnterCar","ExitCar"}:
        q=1 if action=="Sit" else (t if action=="EnterCar" else 1-t)
        blend=q*q*(3-2*q)
        z=-.43*blend
        for side in ("l","r"):
            rotations["thigh_"+side][1]=-79*blend
            rotations["calf_"+side][1]=83*blend
            rotations["foot_"+side][1]=-8*blend
            rotations["upperarm_"+side][1]=-16*blend
        rotations["spine_03"][1]=8*sin(pi*q)
        rotations["pelvis"][2]=35*sin(pi*q)
        rotations["head"][2]=-22*sin(pi*q)
    if action in {"Phone","Talk","OpenDoor"}:
        q=.86+.14*wave if action!="OpenDoor" else sin(pi*t)**1.4
        rotations["upperarm_r"]=[29,-(33 if action=="Phone" else 28)*q,14*q]
        rotations["lowerarm_r"]=[0,-(99 if action=="Phone" else 61 if action=="Talk" else 28)*q,9*q]
        rotations["head"]=[2*wave,13*q if action=="Phone" else 3*wave,6*wave]
        if action=="Talk": rotations["lowerarm_l"]=[0,(-27+20*cos(t*tau))*q,-8*q]
    else:
        rotations["head"][2]=4*wave
    for part,values in rotations.items(): rotate(rig,part,values)
    root=rig.pose.bones["root"]
    root.location=root.bone.matrix_local.to_quaternion().inverted()@Vector((0,0,z))


ACTIONS={"Idle":96,"Walk":28,"Run":18,"Sit":60,"Phone":72,"EnterCar":48,"ExitCar":48,"OpenDoor":40,"Talk":68}


def animate(rig):
    sc=bpy.context.scene
    sc.render.fps=30
    rig.animation_data_create()
    actions={}
    for name,length in ACTIONS.items():
        action=bpy.data.actions.new(name)
        action.use_fake_user=True
        actions[name]=action
        rig.animation_data.action=action
        sc.frame_start=1
        sc.frame_end=length+1
        for k in range(13):
            pose(rig,name,k/12)
            frame=1+length*k/12
            for b in rig.pose.bones:
                b.keyframe_insert("rotation_quaternion",frame=frame,group=b.name)
            rig.pose.bones["root"].keyframe_insert("location",frame=frame,group="root")
    rig.animation_data.action=None
    pose(rig,"Idle",0)
    return actions


def decimate(objects,rig,ratio):
    result=[]
    for mesh in objects:
        obj=mesh.copy()
        obj.data=mesh.data.copy()
        bpy.context.collection.objects.link(obj)
        if len(obj.data.polygons)>60:
            u.original.select([obj])
            mod=obj.modifiers.new("Simplify","DECIMATE")
            mod.ratio=ratio
            obj.modifiers.move(len(obj.modifiers)-1,0)
            bpy.ops.object.modifier_apply(modifier=mod.name)
        obj.parent=rig
        # Re-normalize skin weights after edge collapse.
        for v in obj.data.vertices:
            weights=sorted([(g.group,g.weight) for g in v.groups if g.weight>.00001],key=lambda p:-p[1])
            kept=weights[:4]
            total=sum(w for _,w in kept)
            for gid in [g.group for g in v.groups if g.group not in {n for n,_ in kept}]:
                obj.vertex_groups[gid].remove([v.index])
            for gid,w in kept:
                obj.vertex_groups[gid].add([v.index],w/total,"REPLACE")
        result.append(obj)
    return result


def group(objects,name):
    col=bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    for ob in objects:
        for folder in list(ob.users_collection): folder.objects.unlink(ob)
        col.objects.link(ob)
    return col


def build(name,w,src,clips):
    sc=u.start()
    rig=armature(src)
    objects=outfit(src,w,rig)
    out=u.OUT/"People"/name
    out.mkdir(exist_ok=True,parents=True)
    stats=[]
    for level, ratio in enumerate((1,.53,.27)):
        result=objects if level==0 else decimate(objects,rig,ratio)
        col=group(result,f"LOD{level}")
        path=out/f"SK_{name}_LOD{level}.fbx"
        u.export(path,[rig,*result],skeletal=True)
        for o in result: o.data.calc_loop_triangles()
        stats.append(dict(lod=level,file=path.name,triangles=sum(len(o.data.loop_triangles) for o in result)))
        if level:
            col.hide_viewport=True
            col.hide_render=True
    all_actions=animate(rig)
    if clips:
        animations=u.OUT/"People"/"Animations"
        animations.mkdir(exist_ok=True)
        for name_a,act in all_actions.items():
            rig.animation_data.action=act
            sc.frame_start=1; sc.frame_end=ACTIONS[name_a]+1
            u.export(animations/(name_a+".fbx"),[rig],skeletal=True,animation=True)
    rig.animation_data.action=all_actions["Idle"]
    sc.frame_start=1; sc.frame_end=ACTIONS["Idle"]+1
    sc.frame_set(9)
    u.stage(1.8,[("Portrait",(3.53,1.49,1.42),(0,0,.87),52),("Head",(1.42,.51,1.71),(.048,0,1.55),62)])
    bpy.context.scene.render.resolution_x=830
    bpy.context.scene.render.resolution_y=920
    for light in bpy.data.lights:
        light.energy*=.61
    u.save(out/(name+".blend"))
    info=dict(role=w.title,lod=stats,rig_bones={n:p for n,(_,p) in BONES.items()},actor_scale=w.age_scale,
              editable=name+".blend",reference_size="shared 1.765 m adult-sized bind pose",
              source=SOURCE,source_license="CC0-1.0",source_target=w.source+".target",actions=list(ACTIONS),
              player_compatibility="same 23 bone names and parents, MakeHuman-fitted rest transforms; use IK retarget for other skeletons")
    assert stats[0]["triangles"]>stats[1]["triangles"]>stats[2]["triangles"],stats
    (out/"asset.json").write_text(json.dumps(info,ensure_ascii=False,indent=2)+"\n")
    print("BUILT",name,[x["triangles"] for x in stats],flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source",type=Path,required=True)
    parser.add_argument("--roles",nargs="+",choices=CAST,default=list(CAST))
    parser.add_argument("--animations",action="store_true")
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    src=HumanSource(args.source)
    for role in args.roles:
        build(role,CAST[role],src,args.animations and role=="Player_30")
    source_hashes={name:hashlib.sha256((args.source/name).read_bytes()).hexdigest() for name in
                   [*INPUTS,*sorted({CAST[r].source+".target" for r in args.roles})]}
    manifest=u.OUT/"People"/"source.json"
    if manifest.is_file():
        source_hashes={**json.loads(manifest.read_text())["files_sha256"],**source_hashes}
    manifest.write_text(json.dumps({"repository":SOURCE,"revision":PIN,"license":"CC0-1.0",
                   "license_page":"https://static.makehumancommunity.org/about/license.html",
                   "files_sha256":source_hashes},indent=2)+"\n")


if __name__=="__main__":
    main()
