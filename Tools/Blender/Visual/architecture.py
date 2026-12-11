"""Model visible Strančice elevations on the surveyed plan outlines."""
from dataclasses import dataclass
from math import ceil, cos, pi, sin, tau

import bpy
import bmesh
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

from mesh import material


@dataclass(frozen=True)
class Opening:
    x: float
    z: float
    width: float
    height: float
    kind: str = "window"


class Wall:
    def __init__(self, g, a, b, ccw, group="Facade"):
        self.g = g
        self.a = Vector((*a,0))
        v = Vector((*b,0))-self.a
        self.length = v.length
        self.u = v.normalized()
        self.normal = Vector((self.u.y,-self.u.x,0)) * (1 if ccw else -1)
        self.group = group
        self.ccw = ccw

    def point(self, x, z, depth=0):
        return self.a+self.u*x+self.normal*depth+Vector((0,0,z))

    def quad(self, name, x0, x1, z0, z1, material, depth=0):
        pts = [self.point(x0,z0,depth),self.point(x1,z0,depth),
               self.point(x1,z1,depth),self.point(x0,z1,depth)]
        self.g.face(name, pts if self.ccw else pts[::-1], material)

    def bar(self, name, x, z, width, height, depth, mat, thickness=.09):
        self.g.box(name,self.point(x,z,depth),(width,thickness,height),mat,self.u)

    def sill(self, op, mat, ext=.10):
        self.bar("Sills",op.x,op.z-.045,op.width+ext*2,.09,.024,mat,.19)
        self.bar("Sills",op.x,op.z-.115,op.width+.085,.065,.028,mat,.12)

    def edge_trim(self, z, mat, h=.10, offset=.06, thickness=.12):
        self.bar("Cornices",self.length/2,z,self.length+.018,h,offset,mat,thickness)

    def trim_opening(self, op, frame, head, pane, style):
        x,z,w,h = op.x,op.z,op.width,op.height
        jamb = .073 if op.kind not in {"curtain","shop"} else .098
        x0,x1 = x-w/2,x+w/2
        g = self.g
        # The opening is cut out of the wall mesh and these four faces expose real depth.
        m = "DarkStone" if style == "station" else "LimeWhite"
        outer = tuple(self.point(a,b) for a,b in [(x0,z),(x1,z),(x1,z+h),(x0,z+h)])
        inner = tuple(self.point(a,b,-.19) for a,b in [(x0,z),(x1,z),(x1,z+h),(x0,z+h)])
        for i in range(4):
            j = (i+1)%4
            pts = [outer[j],outer[i],inner[i],inner[j]]
            g.face("Reveals",pts if self.ccw else pts[::-1],m)
        if op.kind == "door":
            self.bar("Door leaves",x,z+h/2,w-.08,h-.07,-.12,frame,.075)
            for x1 in [x-w*.25,x+w*.25]:
                for z1 in [z+h*.21,z+h*.48]:
                    self.bar("Raised door panels",x1,z1,w*.37,h*.18,-.075,head,.038)
            self.bar("Transom glass",x,z+h*.83,w-.18,h*.21,-.076,pane,.035)
            self.bar("Door join",x,z+h/2,.055,h,-.064,frame,.055)
            for dx in [-.10,.10]:
                self.g.pipe("Door hardware",self.point(x+dx,z+.97,-.005),self.point(x+dx+.075,z+.97,-.005),.018,"Alloy",8)
        else:
            self.bar("Glazing",x,z+h/2,w-.07,h-.07,-.164,pane,.021)
        for xx in [x-w/2+jamb/2,x+w/2-jamb/2]:
            self.bar("Jambs",xx,z+h/2,jamb,h,-.10,frame,.092)
        for zz in [z+jamb/2,z+h-jamb/2]:
            self.bar("Frames",x,zz,w,jamb,-.10,frame,.092)
        if op.kind in {"window","tall","curtain","shop"}:
            count = 3 if op.kind == "curtain" else 2
            for i in range(1,count):
                self.bar("Mullions",x0+w*i/count,z+h/2,.054,h-.06,-.085,frame,.055)
            if op.kind in {"tall","curtain","shop"} or style == "sokol":
                levels = [.35,.67] if op.kind == "curtain" else [.64]
                for frac in levels:
                    self.bar("Transoms",x,z+h*frac,w-.05,.055,-.083,frame,.060)
        if op.kind in {"window","tall"} and style not in {"curtain","school","sokol"}:
            self.sill(op,head)
        if style == "station" and op.kind in {"tall","door"}:
            # Segmental voussoirs follow the shallow rise visible over the platform
            # and street ground-floor openings, including a wider central stone.
            rise = .15 if op.kind == "door" else .13
            span = w+.15
            for i in range(7):
                t = (i-3)/3
                self.bar("Segmental voussoirs",x+t*span*.427,z+h+.11+rise*(1-t*t),
                         span/7-.014,.22,.025,"QuoinLight" if i%2 else "Quoin",.14)
        elif style == "station":
            self.bar("Window hood",x,z+h+.105,w+.25,.13,.06,head,.15)

    def build(self, low, high, openings, mat, frame, lintel, style, pane="GlassBlue"):
        valid = [op for op in openings if op.x-op.width/2 > .015
                 and op.x+op.width/2 < self.length-.015 and op.z >= low-.001 and op.z+op.height < high-.015]
        x = sorted({0.,self.length,*(k for op in valid for k in (op.x-op.width/2,op.x+op.width/2))})
        bands = sorted({low,high,*(k for op in valid for k in (op.z,op.z+op.height))})
        for a,b in zip(x,x[1:]):
            for c,d in zip(bands,bands[1:]):
                u,v = (a+b)/2,(c+d)/2
                if any(abs(u-op.x)<op.width/2 and op.z<v<op.z+op.height for op in valid):
                    continue
                self.quad(self.group,a,b,c,d,mat)
        for op in valid:
            self.trim_opening(op,frame,lintel,pane,style)
        return valid


def area(ring):
    return sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(ring,ring[1:]+ring[:1]))/2


def wall_list(g, ring, name="Facade"):
    return [Wall(g,a,b,area(ring)>0,name) for a,b in zip(ring,ring[1:]+ring[:1])]


def roof(g, group, ring, height, mat, grid=.0, skip=None):
    lo = [min(p[i] for p in ring) for i in range(2)]
    hi = [max(p[i] for p in ring) for i in range(2)]
    poly = [Vector(v) for v in ring] if area(ring)>0 else [Vector(v) for v in ring[::-1]]
    points = list(poly)
    if grid:
        def inside(x,y):
            return sum(1 for (a,b) in zip(poly,poly[1:]+poly[:1])
                       if (a.y>y)!=(b.y>y) and x<(b.x-a.x)*(y-a.y)/(b.y-a.y)+a.x)%2
        points += [Vector((x,y)) for k in range(1,ceil((hi[0]-lo[0])/grid))
                   for l in range(1,ceil((hi[1]-lo[1])/grid))
                   if inside(x:=lo[0]+k*grid,y:=lo[1]+l*grid)]
    sequence = list(range(len(poly)))
    verts, _, faces, _, _, _ = delaunay_2d_cdt(points,[],[sequence],1,.00002)
    for face in faces:
        p = [(*verts[i],height(*verts[i])) for i in face]
        if skip and skip(sum(v[0] for v in p)/len(p),sum(v[1] for v in p)/len(p)):
            continue
        if (Vector(p[1])-Vector(p[0])).cross(Vector(p[2])-Vector(p[0])).z < 0:
            p.reverse()
        tile = 3.2 if mat == "RoofRed" else 2.
        uv = [(a/tile,b/tile) for a,b,_ in p]
        g.face(group,p,mat,uv)


def wall_cap(g, wall, height, z, mat, steps=1):
    for i in range(steps):
        a,b = wall.length*i/steps,wall.length*(i+1)/steps
        za,zb = height(*wall.point(a,0)[:2]),height(*wall.point(b,0)[:2])
        if max(za,zb)<z+.005:
            continue
        p = [wall.point(a,z),wall.point(b,z)]
        if zb>z+.002:
            p.append(wall.point(b,zb))
        if za>z+.002:
            p.append(wall.point(a,za))
        g.face("Gables",p if wall.ccw else p[::-1],mat)


def row(wall, z, height, width, step, kind="window", margin=.65):
    n = max(0, int((wall.length-2*margin+step-width)/step))
    return [Opening(wall.length/2+(i-(n-1)/2)*step,z,width,height,kind) for i in range(n)]


def gutter(g,w,h,mat="MetalGrey",down=False):
    a,b=w.point(0,h,.18),w.point(w.length,h,.18)
    g.pipe("Half-round gutter channel",a,b,.065,mat,10)
    if down:
        x = min(.30,w.length*.25)
        p=[w.point(x,h,.18),w.point(x,h-.16,.118),w.point(x,.37,.11),w.point(x,.14,.23)]
        for a,b in zip(p,p[1:]):
            g.pipe("Rainwater pipes",a,b,.051,mat,10)
        for z in [1.05,2.4,4.6]:
            if z<h:
                g.pipe("Rainwater clamps",w.point(x,z,.002),w.point(x,z,.145),.025,mat,8)


def lettering(name,value,loc, size, normal, mat):
    curve=bpy.data.curves.new(name,"FONT")
    curve.body=value
    curve.size=size
    curve.extrude=.004
    curve.align_x="CENTER"
    curve.align_y="CENTER"
    obj=bpy.data.objects.new(name,curve)
    bpy.context.collection.objects.link(obj)
    obj.location=loc
    obj.rotation_euler=Vector(normal).to_track_quat("Z","Y").to_euler()
    curve.materials.append(material(mat))
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    bpy.ops.object.convert(target="MESH")
    mesh=bpy.context.object.data
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00001)
    bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=.00001)
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-10],context="FACES")
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    degenerate = [face.index for face in mesh.polygons if face.area < 1e-10]
    if degenerate:
        bm=bmesh.new()
        bm.from_mesh(mesh)
        bm.faces.ensure_lookup_table()
        bmesh.ops.delete(bm,geom=[bm.faces[i] for i in degenerate],context="FACES")
        bm.to_mesh(mesh)
        bm.free()
        mesh.update()
    if not mesh.uv_layers:
        mesh.uv_layers.new(name="Meters")
    return bpy.context.object


def station(g, ring):
    walls=wall_list(g,ring)
    minx,maxx=min(x for x,y in ring),max(x for x,y in ring)
    miny,maxy=min(y for x,y in ring),max(y for x,y in ring)
    mid=(maxy+miny)/2+.35
    eave=7.04
    for i,w in enumerate(walls):
        openings=[]
        if i in {0,1,3,5,7,9}:
            openings+=row(w,4.20,1.77,.91,2.37,margin=.38)
            opens=row(w,.79,2.32,1.12,2.57,"tall",.38)
            if i==5:
                opens=[
                    Opening(w.length*.20,.72,1.04,2.35,"tall"),
                    Opening(w.length*.51,.13,1.77,3.0,"door"),
                    Opening(w.length*.82,.72,1.04,2.35,"tall"),
                ]
            elif i==0 and len(opens)>2:
                p=opens[len(opens)//2]
                opens[len(opens)//2]=Opening(p.x,.17,1.49,2.92,"door")
            openings+=opens
        elif i in {2,8}:
            openings+= [Opening(w.length*.82,1.55,.60,1.12)]
            if i==8:
                openings += [Opening(w.length*.35,.21,1.10,2.19,"door")]
        w.build(-.72,eave,openings,"StationWhite","WoodBrown","Quoin","station","GlassDark")
        w.edge_trim(.31,"DarkStone",.33,.047,.14)
        for z in (3.53,3.68,6.80,6.98):
            w.edge_trim(z,"Quoin",.086,.092,.17)
        if w.length>2:
            for z in (.52, .94, 1.36, 1.78, 2.20, 2.62, 3.04):
                boundaries = [(0,w.length)]
                for op in openings:
                    if op.z<z<op.z+op.height+.25:
                        left,right=op.x-op.width*.5-.07,op.x+op.width*.5+.07
                        boundaries=[piece for a,b in boundaries for piece in
                                    ([(a,b)] if left>=b or right<=a else [(a,min(left,b)),(max(right,a),b)])]
                for a,b in boundaries:
                    if b-a>.04:
                        w.bar("Ground-storey rustication",(a+b)/2,z,b-a,.017,.007,"QuoinLight",.017)
        if i in {0,1,2,3,5,7,8,9} and w.length>2:
            corners = [w.length-.13] if i in {1,2,7,8,9} else [.13] if i in {3,5} else []
            for pivot in corners:
                for j in range(18):
                    w.bar("Stone corner quoins",pivot,.47+j*.349,.31+(.16 if j%2==0 else 0),.296,
                          .055,"Quoin" if j%3 else "QuoinLight",.22)
    # Main timber roof with a street-facing cross gable and exposed verge trim.
    x0,x1,y0,y1=minx-.51,maxx+.52,miny+.60,maxy+.49
    ridge=9.95
    for z_edge in (y0,y1):
        g.panel("Main tiled roof",[(x0,z_edge,eave),(x1,z_edge,eave),(x1,mid,ridge),(x0,mid,ridge)],.16,"RoofGrey")
        g.pipe("Metal gutter",(x0,z_edge,eave-.07),(x1,z_edge,eave-.07),.077,"MetalGrey",12)
    g.pipe("Ridge cap",(x0,mid,ridge),(x1,mid,ridge),.115,"MetalGrey",10)
    y_projection=miny-.54
    beam_half=5.28
    pitch_ends=[(-beam_half,y_projection,eave),(beam_half,y_projection,eave),(0,y_projection,9.78)]
    for p,q in (((-beam_half,y_projection,eave),(0,y_projection,9.78)),
                ((0,y_projection,9.78),(beam_half,y_projection,eave))):
        g.panel("Street cross-gable roof",[p,q,(q[0],mid+.10, max(q[2],8.94)),(p[0],mid+.10,max(p[2],8.94))],.15,"RoofGrey")
        g.beam("Timber verge",p,q,.205,.135,"TimberGrey")
    g.face("Street gable infill",pitch_ends,"TimberGrey")
    for x in range(-19,20):
        u=x*.25
        height=9.78-(9.78-eave)*abs(u)/beam_half
        g.box("Gable weatherboards",(u,y_projection-.019,(eave+height)/2),(.215,.045,height-eave),
              "TimberGrey" if x%4 else "WoodBrown")
        if abs(u)<.65:
            g.box("Gable attic openings",(u,y_projection-.058,8.20),(.150,.058,.72),"GlassDark")
    for x in (minx,maxx):
        outward=-1 if x==minx else 1
        g.face("End timber gables",[(x,y0,eave),(x,y1,eave),(x,mid,ridge)],"TimberGrey")
        for j in range(42):
            y=y0+.12+j*(y1-y0-.24)/41
            cap=ridge-(ridge-eave)*abs(y-mid)/max(mid-y0,y1-mid)
            g.box("End board battens",(x+outward*.024,y,(cap+eave)/2),(.071,.058,max(.01,cap-eave)),"TimberGrey")
        for eave_line in (y0,y1):
            g.beam("Timber verge",(x+outward*.48,eave_line,eave),(x+outward*.48,mid,ridge),.18,.16,"TimberGrey")
    for j in range(22):
        x=minx+.30+j*(maxx-minx-.6)/21
        for y in (y0,y1):
            sd=1 if y==y0 else -1
            g.beam("Exposed rafter ends",(x,y,6.93),(x,y+sd*.69,6.48),.106,.108,"TimberGrey")
    for x,y in [(-3.45,.32),(3.86,.94)]:
        g.box("Chimneys",(x,y,9.85),(.69,.61,1.78),"Quoin")
        g.box("Chimney stone cap",(x,y,10.76),(.82,.74,.15),"DarkStone")
        g.box("Chimney vent",(x,y,10.855),(.36,.25,.06),"Black")
    def canopy(target, length, depth, name):
        w=walls[target]
        center=w.length*.51
        x0,x1=center-length/2,center+length/2
        g.panel(name,[w.point(x0,3.49,0),w.point(x1,3.49,0),w.point(x1,3.14,depth),w.point(x0,3.14,depth)],.095,"MetalGrey")
        for xx in [x0+.2,x1-.2]:
            g.beam(name,w.point(xx,.12,depth-.08),w.point(xx,3.25,depth-.08),.09,.09,"RailBlack")
            g.beam(name,w.point(xx,2.6,.03),w.point(xx,3.25,depth-.08),.067,.067,"RailBlack")
        return w,center
    out=[("Street_Canopy",lambda x: canopy(5,3.65,1.64,x)),
         ("Platform_Canopy",lambda x: canopy(0,5.3,1.48,x))]
    w=walls[5]
    w.bar("Original game sign",w.length*.51,3.85,3.07,.42,.19,"BacklitSign",.09)
    titles=[("Strancice type","STRANČICE",w.point(w.length*.51,3.85,.244),.34,w.normal,"Linen")]
    return out,titles,{
        "eaves_above_dmr_datum_m":7.04,"ridge_above_dmr_datum_m":9.95,
        "public_door_width_m":1.77,"street_threshold_above_datum_m":.13,
        "platform_threshold_above_datum_m":.17,"threshold_method":"photo ratio, not surveyed",
        "footprint_plan_uncertainty":"official outline; eaves and attachments based on photographic ratios",
    }


def sokol(g,ring):
    walls=wall_list(g,ring)
    for i,w in enumerate(walls):
        ops=[]
        if i==14:
            ops=[Opening(w.length*j,1.04,1.02,3.24,"tall") for j in (.10,.19,.32,.41,.55,.64,.77,.86,.95)]
        elif i==20:
            ops=[Opening(w.length*.50,1.07,2.26,2.75,"door")]
            ops += [Opening(w.length*k,4.31,.84,1.89,"tall") for k in (.19,.5,.81)]
        elif i in (1,3,5,11,16,24):
            ops=row(w,1.53,2.63,1.04,3.75,"tall",.62)
            if i in (16,24):
                ops=[Opening(w.length*.49,1.36,.98,1.29),Opening(w.length*.49,4.49,.98,1.34)]
        w.build(-1.92,7.63,ops,"SokolGrey","WoodBrown","Concrete","sokol")
        if w.length>1.25:
            w.edge_trim(-.38,"DarkStone",.86,.02,.055)
            w.edge_trim(7.43,"SokolGrey",.14,.093,.23)
            w.edge_trim(7.60,"MetalGrey",.089,.10,.245)
            if i in (3,5,11,14,16,20,24):
                w.edge_trim(6.99,"SokolGrey",.073,.063,.17)
        if i in (14,3,16):
            gutter(g,w,7.56,down=True)
    along=Vector((.746,.666))
    def h(x,y):
        return 7.64 + max(0,.40-abs(Vector((x,y)).dot(along))*0.013)
    roof(g,"Shallow main roof",ring,h,"RoofGrey",1)
    w=walls[20]
    ctr=w.length*.5
    w.bar("Entrance parapet",ctr,7.91,min(w.length,4.75),.74,.10,"SokolGrey",.57)
    w.bar("Projecting portico roof",ctr,4.26,4.98,.33,.32,"Concrete",1.01)
    w.bar("Facade cornice",ctr,4.41,5.11,.12,.32,"SokolGrey",1.15)
    for dx in (-2.03,2.03):
        w.bar("Entrance pilasters",ctr+dx,2.48,.31,3.44,.15,"SokolGrey",.37)
        w.bar("Terrace end pier",ctr+dx,4.67,.37,.61,.64,"WoodRed",.42)
    for z in (4.62,4.84,5.0):
        g.pipe("Terrace railing",w.point(ctr-1.94,z,.70),w.point(ctr+1.94,z,.70),.022,"SokolRed",8)
    for d in (-1.82,-.94,0,.94,1.82):
        g.pipe("Terrace posts",w.point(ctr+d,4.38,.71),w.point(ctr+d,5.02,.71),.024,"SokolRed",8)
    def steps(name):
        for i in range(7):
            top=1.05-i*.166
            w.bar(name,ctr,(top-.14)/2,4.31-.04*i,top+.14,.37+i*.30,"Concrete",.335)
        for dx in (-2.20,2.2):
            for d,z in ((.36,1.96),(2.05,.96)):
                g.pipe(name,w.point(ctr+dx,z-.91,d),w.point(ctr+dx,z,d),.039,"RailBlack",8)
            g.pipe(name,w.point(ctr+dx,1.94,.34),w.point(ctr+dx,.95,2.08),.04,"RailBlack",10)
    title=("Sokol lettering","SOKOL",w.point(ctr,6.70,.022),.58,w.normal,"SokolRed")
    return [("Entry_Stairs",steps)],[title],{
        "cornice_height_m":7.63,"main_opening_width_m":2.26,"threshold_m":1.07,
        "entrance_steps_m":"7 visual risers; estimated dimensions; optional separate mesh",
    }


def cone(g,ring,center,base,top,rad, mat):
    n=len(ring)
    lo=[(*a,base) for a in ring]
    hi=[(center[0]+rad*cos(tau*i/n),center[1]+rad*sin(tau*i/n),top) for i in range(n)]
    for i in range(n):
        j=(i+1)%n
        g.panel("Tower tiled roof",[lo[i],lo[j],hi[j],hi[i]],.10,mat)
    g.prism("Tower zinc cap",hi,[(x,y,z+.13) for x,y,z in hi],"MetalGrey")


def town(g,ring):
    walls=wall_list(g,ring)
    p=Vector((476912.3-476916.147,5533006.1-5533022.769))
    filter_indices=set(range(23,43))
    def h(x,y):
        distance=(Vector((x,y))-p).length
        if distance<4.2:
            return 4.20
        rise=max(0.,2.15-abs(y-4.1-x*.24)*.29)
        north=max(0.,2.0-abs(x-10.0)*.20-abs(y-14.)*.085)
        return 5.86+max(rise,north)
    for i,w in enumerate(walls):
        pos=w.point(w.length*.5,0)
        round_wing=i in filter_indices
        glass=i in {4,8,12,15,17,20,42,45,46,47,50,51,53,55,56,63,64,65,66}
        wall_height=4.18 if round_wing else 5.83 if glass else 5.53
        ops=[]
        if glass and w.length>2:
            ops=[Opening(w.length*.50,.28,w.length-.38,5.30,"curtain")]
        elif w.length>3:
            if i in {48,49,42,45}:
                ops=[Opening(w.length*.49,.14,1.63,2.86,"door")]
            elif round_wing:
                ops=[Opening(w.length*.5,.92,.78,1.58)]
            else:
                ops=row(w,2.44,1.31,1.14,2.25,margin=.5)
        w.build(-1.80,wall_height,ops,"LimeWhite","WoodRed","DarkStone","curtain")
        if not round_wing:
            wall_cap(g,w,h,wall_height,"LimeWhite")
        if w.length>1.35:
            w.edge_trim(-.14,"DarkStone",.43,.017,.07)
            if glass:
                w.edge_trim(wall_height-.05,"MetalGrey",.15,.064,.24)
                if i in {4,15,17,47,53,64,66} and w.length>2.65:
                    for side in (-1,1):
                        z0,z1=(.36,5.90) if side==1 else (5.90,.36)
                        g.beam("Exposed timber braces",w.point(.11,z0,.13),
                               w.point(w.length-.11,z1,.13),.245,.24,"WoodBrown")
            elif round_wing:
                w.edge_trim(4.09,"WoodBrown",.143,.047,.20)
            elif w.length>2:
                gutter(g,w,wall_height-.05,down=i%3==0)
    # Tapered, tiled tower is a recognizable corner of the present civic complex.
    r=4.49
    base_ring=[(p.x+r*cos(tau*i/12),p.y+r*sin(tau*i/12)) for i in range(12)]
    cone(g,base_ring,p,4.21,10.02,1.13,"RoofRed")
    for phi in [-1.12,-.46,2.77]:
        angle=Vector((cos(phi),sin(phi),0))
        normal=Vector((-sin(phi),cos(phi),0))
        c=Vector((p.x,p.y,6.00))+angle*3.48
        for offset in (-.43,.43):
            u=c+normal*offset
            a=u-normal*.36+Vector((0,0,-.55))+angle*.28
            b=u+normal*.36+Vector((0,0,-.55))+angle*.28
            c2=u+normal*.36+Vector((0,0,.54))-angle*.19
            d=u-normal*.36+Vector((0,0,.54))-angle*.19
            g.panel("Tower roof glazing frames",[a,b,c2,d],.084,"MetalGrey")
            inset=[v*.85+(a+b+c2+d)*.0375+angle*.051 for v in (a,b,c2,d)]
            g.panel("Tower roof glazing",[v for v in inset],.035,"GlassBlue")
    roof(g,"Civic pitched roof wings",ring,h,"RoofRed",.55,
         skip=lambda x,y:(Vector((x,y))-p).length<4.27)
    for x,y in [(-9.0,4.8),(9.3,15.)]:
        h0=h(x,y)
        g.box("Vent stacks",(x,y,h0+.16),(.68,.56,.95),"LimeWhite")
        g.box("Vent stacks",(x,y,h0+.65),(.78,.68,.093),"MetalGrey")
    return [],[],{"visible_corner_roof_height_m":10.15,"glazing_height_m":5.30,"public_door_width_m":1.63,
                  "ridge_and_entrance_uncertainty":"photographic proportions; north and service elevations incomplete"}


def school(g,ring,anchor):
    walls=wall_list(g,ring)
    def modern(x,y):
        return x > -3.4 or (x>-12.5 and y>5.4)
    for i,w in enumerate(walls):
        pt=w.point(w.length/2,0)
        is_new=modern(pt.x,pt.y)
        eave = 11.46 if is_new else 7.82
        ops=[]
        if w.length > 4 and i not in (8,9,20,21,35,36,37,42,44,48,53,59):
            if is_new:
                for z in (1.3,4.16,7.02,9.83):
                    values=row(w,z,1.23,1.82,2.62,"tall",.72)
                    ops+=values
                    for op in values:
                        w.bar("Reddish-brown window surrounds",op.x,op.z+op.height+.11,
                              op.width+.41,.22,.024,"SchoolClad",.092)
                        w.bar("Window apron cladding",op.x,op.z-.21,op.width+.40,.38,.024,"SchoolClad",.091)
            else:
                for z in (1.16,4.35):
                    ops+=row(w,z,1.74,1.20,2.72,"tall",.62)
        if i in (47,57):
            ops=[o for o in ops if o.z>3]
            ops+=[Opening(w.length*.51,.13,1.78,2.59,"door")]
        w.build(-3.20,eave,ops,"StationWhite" if is_new else "LimeWhite",
                "RailBlack" if is_new else "WhiteFrame","DarkStone","school")
        if w.length>2:
            w.edge_trim(.06,"DarkStone",.39,.022,.07)
            w.edge_trim(eave-.09,"MetalGrey",.125,.14,.30)
            if is_new:
                w.edge_trim(eave-.38,"LimeWhite",.17,.029,.15)
    def h(x,y):
        if modern(x,y):
            return 11.46
        key = -1.65-(x+18.3)*.47
        return 7.84 + max(0.,3.41-abs(y-key)*.35)
    for w in walls:
        p0=w.point(w.length*.5,0)
        wall_cap(g,w,h,11.46 if modern(p0.x,p0.y) else 7.82,
                 "StationWhite" if modern(p0.x,p0.y) else "LimeWhite")
    roof(g,"School roof massing",ring,h,"Concrete",1.1)
    # Actual dark solar banks are visible in the orthophoto. The module geometry
    # and spacing are estimates rather than a count of the installed panels.
    for e,n,nx,ny in [(476695.1,5532813.6,4,4),(476702.0,5532817.4,4,4),
                       (476700.6,5532802.9,4,5),(476708.6,5532807.5,4,5),
                       (476728.3,5532787.3,5,4),(476735.6,5532793.7,4,4),
                       (476724.5,5532778.4,5,4),(476716.4,5532785.1,4,4)]:
        ax=Vector((.895,.446,0))
        dy=Vector((-.446,.895,0))
        base=Vector((e-anchor[0],n-anchor[1],11.46))
        for i in range(nx):
            for j in range(ny):
                p=base+ax*(i-(nx-1)/2)*1.09+dy*(j-(ny-1)/2)*1.82
                if not modern(p.x,p.y):
                    continue
                a,b,c,d=[p+ax*u+dy*v+Vector((0,0,z)) for u,v,z in
                         [(-.51,-.82,.14),(.51,-.82,.14),(.51,.82,.39),(-.51,.82,.39)]]
                g.panel("Photovoltaic glass",(a,b,c,d),.045,"Solar")
                for q,r in ((a,b),(b,c),(c,d),(d,a)):
                    g.beam("Solar rail frames",q,r,.032,.031,"Alloy")
    return [],[],{"modern_parapet_m":11.46,"historic_eaves_m":7.82,"public_entry_width_m":1.78,
                  "facades":"visual allocation of openings and colors provisional; roof solar banks from orthophoto"}


def square(g,ring,anchor,storeys,kind):
    floors=max(3,min(storeys or 4,4))
    eave=3.12+(floors-1)*2.63
    walls=wall_list(g,ring)
    for i,w in enumerate(walls):
        point=w.point(w.length/2,0)
        courtyard=Vector((476940-anchor[0],5532956-anchor[1],0))
        front=(courtyard-point).dot(w.normal)>0
        trim="Ochre" if (i%2 and kind!="27498506") else "LimeWhite"
        openings=[]
        if w.length>3.1:
            ground=row(w,.12,2.50,1.65,2.76,"shop",.52)
            # Paving-level entrances are predominantly glazed.
            openings+=ground
            for f in range(1,floors):
                values=row(w,3.32+(f-1)*2.63,1.54,1.02,2.78,"window",.60)
                openings+=values
                if front:
                    for op in values[1::2]:
                        w.bar("Balcony concrete slab",op.x,op.z-.14,1.94,.165,.49,"Concrete",1.31)
                        w.bar("Painted balcony rail",op.x,op.z+.68,1.91,.039,1.02,"SquareGreen",.042)
                        for j in range(11):
                            x=op.x-.88+j*.175
                            g.pipe("Vertical balcony pickets",w.point(x,op.z-.035,1.03),
                                   w.point(x,op.z+.67,1.03),.013,"SquareGreen",6)
            if front:
                for op in ground:
                    for j in range(9):
                        a=pi*j/9
                        mid=(a+pi*(j+1)/9)/2
                        w.bar("Ground arcade arch voussoir",op.x+cos(mid)*.92,op.z+op.height+sin(mid)*.38,
                              .27,.19,.05,"SchoolClad",.115)
        w.build(-1.8,eave,openings,trim,"WhiteFrame","Concrete","street")
        if w.length>2:
            w.edge_trim(.065,"DarkStone",.29,.033,.12)
            w.edge_trim(3.00,"SchoolClad",.16,.024,.10)
            gutter(g,w,eave-.16,down=i%3==0)
        if front and w.length>6.6 and i%2==0:
            tip=eave+1.95
            cx=w.length/2
            pts=[w.point(cx-2.23,eave-.35,.039),w.point(cx+2.23,eave-.35,.039)]
            pts+= [w.point(cx+cos(pi*j/20)*2.23,eave+sin(pi*j/20)*1.95,.039) for j in range(21)]
            g.face("Curved central pediment",pts if w.ccw else pts[::-1],"BlueGrey")
            for a,b in zip(pts[2:],pts[3:]):
                g.pipe("Curved pediment edge",a,b,.081,"Concrete",8)
            if kind=="26715031":
                x,z=cx,eave+1.02
                g.pipe("Clock frame",w.point(x,z,.042),w.point(x,z,.135),.416,"RailBlack",30)
                g.pipe("Clock dial",w.point(x,z,.135),w.point(x,z,.156),.381,"Linen",30)
                for j in range(12):
                    t=tau*j/12
                    g.pipe("Hour marker",w.point(x+.310*sin(t),z+.310*cos(t),.170),
                           w.point(x+.354*sin(t),z+.354*cos(t),.170),.017,"RailBlack",7)
                g.beam("Clock hands",w.point(x,z,.17),w.point(x-.119,z+.18,.17),.034,.027,"RailBlack")
                g.beam("Clock hands",w.point(x,z,.17),w.point(x+.229,z+.13,.17),.025,.027,"RailBlack")
    def h(x,y):
        return eave+max(.0,2.30-abs(y)*.34)
    for w in walls:
        wall_cap(g,w,h,eave,"LimeWhite")
    roof(g,"Tiled roof",ring,h,"RoofRed",.75)
    for x,y in ((-2.,1.),(3.2,-1.7)):
        g.box("Rendered chimney",(x,y,eave+1.8),(.61,.51,1.78),"LimeWhite")
        g.box("Chimney cap",(x,y,eave+2.72),(.72,.62,.11),"MetalGrey")
    return [],[],{"estimated_eaves_m":eave,"storeys_ruian_including_lower_levels":storeys,
                  "frontage_uncertainty":"arcades, window rhythm and balcony types sampled from the 2026 photos; bay matching provisional"}
