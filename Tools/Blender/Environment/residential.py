"""Fit modular modelled elevations and roof typologies to the real RÚIAN footprints."""
from random import Random

import numpy as np
from mathutils import Vector

from common import Geometry
from architecture import Opening, gutter, roof, wall_cap, wall_list

SPEC={
    # levels requested, roof, facade color, roof finish, style at street-facing edge
    "Starsi_Sedlova":(2,"gable","LimeWhite","RoofRed","period"),
    "Mestsky_Sedlovy":(2,"gable","Ochre","RoofRed","period"),
    "Mansarda":(2,"mansard","LimeWhite","RoofRed","period"),
    "Prizemni_Valba":(1,"hip","SokolGrey","RoofRed","house"),
    "Patrova_Valba":(2,"hip","LimeWhite","RoofRed","house"),
    "Polovalba":(2,"halfhip","Ochre","RoofRed","house"),
    "Novostavba_Flat":(1,"flat","StationWhite","RoofGrey","modern"),
    "Vila_Valba":(2,"hip","BlueGrey","RoofRed","villa"),
    "Bytovy_Dum":(3,"flat","SokolGrey","RoofGrey","apt"),
    "Mensich_Blok":(2,"gable","Ochre","RoofRed","apt"),
    "Garaz_Pultova":(1,"shed","SokolGrey","RoofGrey","garage"),
    "Zahradni_Zazemi":(1,"gable","WoodBrown","RoofGrey","shed"),
}


def main_axes(ring):
    a=np.asarray(ring,dtype=float)
    u,v=np.linalg.eigh(np.cov(a.T))
    long=v[:,int(np.argmax(u))]
    if long[0]<0:
        long=-long
    cross=np.array((-long[1],long[0]))
    p,q=a@long,a@cross
    return long,cross,(float(p.min()),float(p.max())),(float(q.min()),float(q.max()))


def centres(w,left,right,spacing):
    count=max(1,int((right-left)/spacing)+1)
    if right-left<.01:
        return []
    return [w.length/2+(j-(count-1)/2)*spacing for j in range(count)]


def build(rec):
    rings=rec["rings"]
    if len(rings)!=1:
        raise ValueError(f"{rec['id']}: this facade fitting path expects an exterior ring")
    ring=rings[0]
    g=Geometry()
    levels,profile,paint,roof_mat,style=SPEC[rec["type"]]
    cue=rec["observed_roof_color"]
    if cue:
        if profile in {"gable","hip","halfhip","mansard"}:
            roof_mat="RoofRed" if cue["warm_fraction_of_inner_polygon"]>.46 else "RoofGrey"
    existing=rec["floor_count_file"]
    if existing is not None and style not in {"garage","shed"}:
        levels=min(4,max(1,int(existing)))
    ls,cs,e,n=main_axes(ring)
    width=min(16.0,n[1]-n[0])
    # Existing DMP estimates are rough but useful as a ceiling constraint.
    target=rec["height_est_m"]
    eave=(.40+2.52*levels)
    if style in {"garage","shed"}:
        eave=2.38 if style=="garage" else 2.19
    if profile=="flat":
        rise=.26
    elif profile=="shed":
        rise=.65
    else:
        rise=max(.77,min(width*.39,max(1.05,target-eave)))
    mid_e=(e[1]+e[0])/2;mid_n=(n[1]+n[0])/2
    hx=(e[1]-e[0])/2;hy=(n[1]-n[0])/2
    def roof_height(x,y):
        along=abs(x*ls[0]+y*ls[1]-mid_e) / hx
        lat=(x*cs[0]+y*cs[1]-mid_n) / hy
        cross=1-min(1,abs(lat))
        if profile=="flat":
            return eave+.08
        if profile=="shed":
            return eave+rise*(.5+.5*lat)
        if profile=="hip":
            cross=min(cross,max(0,1.30*(1-along)))
        if profile=="halfhip":
            cross=min(cross,.36+max(0,1.65*(1-along)))
        if profile=="mansard":
            cross=min(1.,cross*1.94) if cross<.41 else .795+(cross-.41)*.348
        return float(eave+rise*cross)
    walls=wall_list(g,ring)
    road=Vector((*rec["street_direction"],0))
    if road.length>.0001:
        road.normalize()
    rank=sorted((i for i,w in enumerate(walls) if w.length>2.65),
                key=lambda i:walls[i].normal.dot(road)+min(0.35,walls[i].length*.025),reverse=True)
    front=rank[0] if rank else 0
    rng=Random(int(rec["id"].partition("_")[0]))
    for i,w in enumerate(walls):
        openings=[]
        focal=i==front
        modern=style in {"modern","apt"}
        frame="WoodBrown" if style in {"period","shed"} else "RailBlack" if style=="modern" else "WhiteFrame"
        if style in {"garage","shed"} and focal and w.length>2.78:
            openings=[Opening(w.length*.50,.06,min(2.42,w.length-.35),1.87 if style=="shed" else 2.02,"door")]
        elif style in {"garage","shed"} and w.length>2.6:
            openings=[Opening(w.length*.5,1.33,.81,.62)]
        elif w.length>2.39:
            wid=min(1.52 if modern else 1.18,w.length*.41)
            margin=.38+wid/2
            steps=2.16 if style=="apt" else 2.46
            cs0=centres(w,margin,max(margin+.1,w.length-margin),steps)
            if w.length<2*margin:
                cs0=[w.length/2]
            for floor_no in range(levels):
                z=.88+floor_no*2.52
                for cx in cs0:
                    if cx-wid/2<.10 or cx+wid/2>w.length-.10:
                        continue
                    it=Opening(cx,z,wid,1.08 if modern else 1.28,"window")
                    if z+it.height<eave-.07:
                        openings.append(it)
            if focal:
                cx=min(max(.73,w.length*.62),w.length-.67)
                d=Opening(cx,.11,1.09,2.14,"door")
                openings=[o for o in openings if o.z>2.4 or abs(o.x-cx)>((o.width+d.width)*.5+.1)]
                openings.append(d)
            if focal and style in {"villa","apt"} and levels>1:
                for o in [x for x in openings if x.z>3.1][::3]:
                    w.bar("Balcony slab",o.x,o.z-.19,min(w.length*.80,1.72),.16,.41,"WornConcrete",.99)
                    for k in range(8):
                        xx=o.x+(k-3.5)*.177
                        g.pipe("Balcony balusters",w.point(xx,o.z-.08,.85),w.point(xx,o.z+.54,.85),
                               .016,"RailBlack",7)
                    g.pipe("Balcony handrail",w.point(o.x-.68,o.z+.57,.85),w.point(o.x+.68,o.z+.57,.85),
                           .024,"RailBlack",8)
        valid=w.build(-.79,eave,openings,paint,frame,"WornConcrete","street")
        if w.length>1.0:
            w.edge_trim(.09,"DarkStone",.20,.025,.077)
            w.edge_trim(eave-.095,paint,.105,.04,.126)
            if style=="period" and focal:
                for o in valid:
                    w.bar("Simple rendered hood",o.x,o.z+o.height+.098,o.width+.23,.112,.029,paint,.14)
            if w.length>2.5:
                gutter(g,w,eave-.035,down=(i%2==0))
        wall_cap(g,w,roof_height,eave,paint)
    roof(g,"Metrically fitted roof skin",ring,roof_height,roof_mat,max(.45,min(.83,width*.10)))
    if style not in {"garage","shed","modern"}:
        c=np.array(ring).mean(axis=0)
        x,y=map(float,c)
        z=roof_height(x,y)
        d=.45+rng.uniform(0,.15)
        g.box("Chimney stem",(x,y,z+.30),(.55,d,1.09),"Quoin")
        g.box("Chimney cap",(x,y,z+.88),(.659,d+.103,.13),"KerbEdge")
    return g,{"applied_levels":levels,"typology":rec["type"],"form":profile,
              "eaves_above_dmr_origin_m":round(eave,3),"roof_fitted_rise_m":round(rise,3),
              "roof_visual_material":roof_mat,"color_evidence":cue,
              "dimensions_precision":"fit to RÚIAN outline; normative rather than photogrammetric detailing"}
