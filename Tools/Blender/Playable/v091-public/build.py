"""Assemble V0.9.1 and merge surveyed surfaces into the streamed tile mesh."""
from base64 import b64decode, b64encode
from pathlib import Path
import gzip
import json
import sys
import subprocess
import numpy as np
from shapely import constrained_delaunay_triangles, set_precision, union_all
from shapely.geometry import LineString, Polygon, box
from shapely.strtree import STRtree
from baked import erase_lane
from access import correct

HERE = Path(__file__).resolve().parent
REVIEW = Path("Saved/Review")
SOURCE = REVIEW / "Strancice_V09_RC.html"
TARGET = REVIEW / "Strancice_V091_public.html"
SCALE = 500
KINDS = {"asphalt":10, "blocks":11, "concrete":12, "stone":13, "gravel":14}

def polygon(ring):
    return set_precision(Polygon(ring).buffer(0), 1/SCALE)

def encode(geometry, offset, kind):
    for part in constrained_delaunay_triangles(geometry).geoms:
        points = np.rint((np.asarray(part.exterior.coords)[:3]-offset)*SCALE)
        points = points.astype(int).clip(0, 32*SCALE)
        if len({tuple(p) for p in points})==3:
            yield [kind, *points.ravel().tolist()]

def surfaces(spec):
    region = spec["region"]
    source = json.loads((HERE/"surfaces.json").read_text("utf8"))
    material_order = sorted(source, key=lambda p: p[2]=="asphalt")
    for idx,record in enumerate(spec["arch84"]["parking"]):
        material_order.append([f"station-east-{idx}", "Nádraží · východní parkoviště",
            "blocks" if record["surface"]=="paved" else "asphalt",
            "Hranice z V0.8.4A ověřené na ortofotu",record["ring"]])
    buildings = [polygon(p) for p,*_ in region["homes"]]
    obstacles = buildings + [polygon(p) for p in region["ponds"]]
    obstacles += [LineString([a,b]).buffer(1.13) for a,b,_,kind,*_ in region["lines"]
                  if kind=="rail" and a!=b]
    # Keep the protected planting islands visible on the orthophoto.
    islands = [
        [[918.3,952.06],[919.56,948.39],[921.62,945.68],[923.75,946.52],[924.4,949.48],[921.84,953.59]],
        [[902.98,977.02],[903.29,972.68],[906.57,967.89],[909.62,967.59],[909.41,971.6],[907.03,976.58]],
        [[926.99,969.36],[929.09,966.28],[931.46,966.84],[934.07,969.16],[932.37,972.16],[929.87,972.74]],
        [[1015.77,885.75],[1020.79,886.2],[1028.65,888.11],[1036.64,891.6],[1040.73,894.52],[1039.15,897.48],[1034.09,895.72],[1025.5,892.74],[1019.31,891.49]],
    ]
    obstacles += [polygon(p) for p in islands]
    index = STRtree(obstacles)

    chosen = []
    for key,label,finish,note,ring in material_order:
        plan = polygon(ring).intersection(box(0,0,2016,2016))
        clip = union_all([obstacles[i] for i in index.query(plan,predicate="intersects")],grid_size=1/SCALE)
        owned = union_all([p[-1] for p in chosen if p[-1].intersects(plan)],grid_size=1/SCALE)
        plan = plan.difference(clip,grid_size=1/SCALE).difference(owned,grid_size=1/SCALE)
        if plan.area>.1:
            chosen.append((key,label,finish,note,plan))

    pave = spec["paving"]
    old = np.frombuffer(gzip.decompress(b64decode(pave["raw"])),dtype="<u2").reshape(-1,7)
    by_tile = {}
    geometry = {}
    for key,label,finish,note,plan in chosen:
        a,b,c,d = plan.bounds
        for x in range(int(a//32),int(c//32)+1):
            for z in range(int(b//32),int(d//32)+1):
                cut = plan.intersection(box(x*32,z*32,(x+1)*32,(z+1)*32),grid_size=1/SCALE)
                if cut.area>0:
                    by_tile.setdefault(x+z*128,[]).append((key,finish,cut))
        geometry[key]=(label,finish,note,[])
    out = []
    index = {}
    added = 0.0
    replaced = 0.0
    for tile in sorted(set(map(int,pave["tiles"])) | set(by_tile)):
        start,count = pave["tiles"].get(str(tile),(0,0))
        batch = old[start//7:start//7+count]
        offset = np.array([tile%128*32,tile//128*32])
        plans = by_tile.get(tile,[])
        tile_start = len(out)
        if not plans:
            out.extend(batch.tolist())
        else:
            coverage = union_all([p for _,_,p in plans],grid_size=1/SCALE)
            protected = []
            existing = []
            for t in batch:
                kind = int(t[0])
                points = t[1:].reshape(3,2)/SCALE+offset
                triangle = Polygon(points)
                if not triangle.intersects(coverage):
                    out.append(t.tolist())
                    continue
                if kind<7:
                    protected.append(triangle)
                if kind<8:
                    existing.append(triangle)
                if kind==7:
                    out.extend(encode(triangle.difference(coverage,grid_size=1/SCALE),offset,7))
                else:
                    out.append(t.tolist())
            keep = union_all(protected,grid_size=1/SCALE)
            old_surface = union_all(existing,grid_size=1/SCALE)
            for key,finish,plan in plans:
                paint = plan.difference(keep,grid_size=1/SCALE)
                if paint.area<.00005:
                    continue
                out.extend(encode(paint,offset,KINDS[finish]))
                added += paint.difference(old_surface,grid_size=1/SCALE).area
                replaced += paint.intersection(old_surface,grid_size=1/SCALE).area
                geometry[key][-1].append(paint)
        index[str(tile)]=[tile_start*7,len(out)-tile_start]
    spec["paving"]={
        "tiles":index,
        "raw":b64encode(gzip.compress(np.asarray(out,dtype="<u2").tobytes(),6,mtime=0)).decode()
    }
    # Keep polygon rings in the audit output, with projected coordinates.
    from shapely.geometry import mapping
    features=[]
    for key,(label,finish,note,pieces) in geometry.items():
        poly=union_all(pieces,grid_size=1/SCALE)
        if poly.area>0:
            features.append({"id":key,"name":label,"surface":finish,"source":note,
                             "area":round(poly.area,2),"geometry":mapping(poly)})
    (REVIEW/"public091.json").write_text(json.dumps({
        "features":features,"added":round(added,2),"replaced":round(replaced,2)
    },ensure_ascii=False,separators=(",",":")),"utf8")
    print(len(features),"surfaces",round(added,2),"new m²",round(replaced,2),"replaced m²")

def build():
    if not SOURCE.is_file():
        subprocess.run([sys.executable,"-X","utf8","-B",str(HERE.parent/"v09/build.py")],check=True)
    s=SOURCE.read_text("utf8")
    start=s.index("const spec=")+11
    spec,end=json.JSONDecoder().raw_decode(s,start)
    surfaces(spec)
    grid = s.split('const grid=await unzip("',1)[1].split('"',1)[0]
    erase_lane(spec,grid)
    packed, walk = correct(spec,grid)
    spec["arch84"]["custom"].append(93906404)
    s=s[:start]+json.dumps(spec,ensure_ascii=False,separators=(",",":"))+s[end:]
    s=s.replace('const grid=await unzip("'+grid, 'const grid=await unzip("'+packed,1)
    (REVIEW/"walk091.json").write_text(json.dumps(walk),"utf8")
    def swap(a,b):
        nonlocal s
        if s.count(a)!=1:
            raise ValueError(f"V0.9 source changed at {a[:85]}")
        s=s.replace(a,b)
    def cut(a,b,text=""):
        nonlocal s
        i=s.index(a)
        s=s[:i]+text+s[s.index(b,i):]
    s=s[:start].replace("0.9 RC","0.9.1")+s[start:]
    swap("const paveColors=[0x555755,0x444849,0x9f9e96,0x908c85,0x94826c,0xbbb7ad,0xd4d0c6,0xb0a795,0xe3e1d5,0x897a59]",
         "const paveColors=[0x555755,0x444849,0x9f9e96,0x908c85,0x94826c,0xbbb7ad,0xd4d0c6,0xb0a795,0xe3e1d5,0x897a59,0x777777,0xaaa499,0xaaa69e,0xb6aea1,0x8b857a]")
    swap("const materials=[22,39,40,25,26,23,27,23,0,41]",
         "const materials=[22,39,40,25,26,23,27,23,0,41,39,23,46,25,41]")
    swap("function roadType(x,z){","""function roadType(x,z){
 const kind=surfaceType(x,z)
 return kind>=10?7:kind
}
function surfaceType(x,z){""")
    swap("  if(k>=8)continue\n  const p=sections", "  if(k===8||k===9)continue\n  const p=sections")
    swap("   if(sections[t]>=8)continue","   if(sections[t]===8||sections[t]===9)continue")
    swap("function height(x,z){","""function publicSurfaceY(x,z){
 const ground=core(x,z)?originalGround(x,z):earth(x,z,1009)
 return Math.max(ground+.032,roadBase(x,z)+.139)
}
function height(x,z){""")
    swap(" const kind=roadType(x,z)\n if(kind<0){"," const kind=surfaceType(x,z)\n if(kind>=10)return publicSurfaceY(x,z)\n if(kind<0){")
    swap("  const offset=(u,v)=>roadBase(u,v)-earth(u,v)+deckLift(u,v)+(typeof nominal", "  const offset=kind>=10?(u,v)=>publicSurfaceY(u,v)-earth(u,v):(u,v)=>roadBase(u,v)-earth(u,v)+deckLift(u,v)+(typeof nominal")
    swap("  if(kind>=8)continue\n  for(let i=0;i<3;i++){","  if(kind===8||kind===9)continue\n  for(let i=0;i<3;i++){")
    swap("(walk?'w':kind===7?'p':'r')", "(walk?'w':kind===7||kind>=10?'p':'r')")
    cut(" // Two paved forecourts traced from ČÚZK orthophoto.", " // Ke Školce, bend north of the school.")
    # Replace the V084 strips with the mapped polygon. Keep the separately
    # documented original crossing and use the exact same surface for paint.
    cut("   ribbon(m,at(start,6.35)", "   for(let j=0;j<=n;j++){")
    cut(" for(const i of [-5,-4,-3,-2,-1,0,2,3,4,5]){", " for(const i of [-4,0,4]){")
    swap(" for(const {center,draws} of batches.values())", (HERE/"models.js").read_text("utf8")+"\n for(const {center,draws} of batches.values())")
    swap("  apron(5,1.64,10.22,3.11,0xa39e92)\n","")
    swap("  apron(.78,-1.96,22.72,3.62,0xa69d91)\n","")
    cut(" for(let i=0;i<9;i++){\n  const a=936.6+i*.74", " for(let i=0;i<5;i++){\n  const a=943.5+i*.86")
    swap(" bench(862.27,895.72,.017)\n fixedWalls.push([862.27,895.72,1,.017,.98,.34])",
         " bench(862.27,895.37,.017)\n fixedWalls.push([862.27,895.37,1,.017,.96,.29])")
    swap("post(x,896.3,.77,.069,0x515c60)","post(x,895.98,.77,.069,0x515c60)")
    swap("post(x,895.55,.77,.069,0x515c60)","post(x,895.23,.77,.069,0x515c60)")
    swap("height(x,896.3)+.77,895.925","height(x,895.98)+.77,895.605")
    swap("[x,895.925,1,0,.085,.45]","[x,895.605,1,0,.061,.419]")
    target=TARGET.with_suffix(".partial")
    target.write_text(s,"utf8")
    target.replace(TARGET)
    print(TARGET,TARGET.stat().st_size)

if __name__=="__main__":
    build()
