"""Integrate the surveyed environment into the V094 game without changing its save contract."""
import argparse
import json
from pathlib import Path
import sys

import shapely as sh

HERE=Path(__file__).resolve().parent
REVIEW=Path("Saved/Review")
sys.path.insert(0,str(HERE.parent/"v086"))
from baked import trim
from dtm import load_dtm
from surfaces import merge
from mesh import clean

def read(name, folder=HERE):
    return json.loads((folder/name).read_text("utf8"))

def project_rows():
    legacy = read("surfaces.json",HERE.parent/"v091-public")
    rows = read("aprons.json")
    slots = {"asphalt":10,"blocks":13,"stone":12,"concrete":11,"gravel":14}
    return [(dict(id="photo-"+i,typ=label,kind=slots[material],povrch_kod="",
                  uroven="0",kod="photo-ortho",source=note),
             sh.make_valid(sh.Polygon(ring))) for i,label,material,note,ring in [*legacy,*rows]]

def change(page,old,new):
    if page.count(old)!=1:
        raise ValueError(f"V094 compatibility check failed at {old[:85]}")
    return page.replace(old,new,1)

def runtime(page):
    def swap(old,new):
        nonlocal page
        page=change(page,old,new)

    swap("return kind===10?0:kind>10?7:kind;", "return kind===18?5:kind===19?6:kind===10?0:kind>10?7:kind;")
    swap("0xa0937f,0x8c7d64]", "0xa0937f,0x8c7d64,0,0,0x777676,0x9a8b76]")
    swap("0,41,49,50,51,52,26,53]", "0,41,49,50,51,52,26,53,0,0,49,26]")

    swap("function house(m,[p,id,storeys,use],near){",
         (HERE/"environment.js").read_text("utf8")+"\nfunction house(m,[p,id,storeys,use],near){")
    swap(" const school=id==14546574"," const surveyed=surveyedRoofs[id]\n const school=id==14546574")
    swap(" const wall=facadeData(id)?.[0]", " const wall=surveyed?.front?.wall??facadeData(id)?.[0]")
    swap(" const eave=base+.43+levels*2.94", " const eave=surveyed?Math.min(...surveyed.wall.flatMap(edge=>edge.map(p=>p[1]))):base+.43+levels*2.94")
    swap(" const bottom=Math.min(...z)-.37",""" const bottom=Math.min(...z)-.37
 if(surveyed){
  surveyedWalls(m,surveyed,bottom,wall)
  if(near&&surveyed.front)surveyedFront(m,surveyed.front,surveyed.origin)
 }""")
    swap("  m.quad([x,bottom,s],[u,bottom,v],[u,eave,v],[x,eave,s],wall)",
         "  if(!surveyed)m.quad([x,bottom,s],[u,bottom,v],[u,eave,v],[x,eave,s],wall)")
    swap("  if(!near||d<2.1)continue","""  if(!near||d<2.1||eave-base<2.15)continue
  if(surveyed?.front?.edge.some(a=>a[0]===x&&a[1]===s)&&
     surveyed.front.edge.some(a=>a[0]===u&&a[1]===v))continue""")
    swap("   const f=(j+.5)/count,h=base+1.96+level*2.94","""   const f=(j+.5)/count,h=base+1.96+level*2.94
   if(surveyed&&h+.84>eave-.07)continue""")
    swap(" if(near)customFront(m,id,p,base,eave);if(!gable){",
         " if(surveyed)return\n if(near)customFront(m,id,p,base,eave);if(!gable){")
    swap("ctx.fillStyle=spec.fronts92[key]?", "ctx.fillStyle=(spec.fronts92[key]||surveyedRoofs[key])?")

    # Keep the parking manoeuvre inside the bay, as seen on the orthophoto.
    swap("}),[345,1192.52]])","})])")
    # Keep the mechanical stair nosings and clear the inherited ground markings.
    a=page.index(" for(let i=0;i<9;i++){\n  const a=936.6+i*.74")
    b=page.index(" for(let i=0;i<5;i++){\n  const a=943.5+i*.86",a)
    page=page[:a]+page[b:]
    # The edge kit stays on the validated platform plane and footprint.
    swap("   return [l,l+.27,l+.32,l+.46,h-.46,h-.32,h-.27,h].map(z=>[x,platformY(x),z])", """   const s=Math.min(1,(h-l)/1.20),d=[.22,.29,.42,.55].map(t=>t*s)
   return [l,...d.map(t=>l+t),...d.slice().reverse().map(t=>h-t),h].map(z=>[x,platformY(x),z])""")
    swap("""   for(let k=0;k<7;k++){
    const warn=k===2||k===4,slab=k===0||k===6
    m.quad(a[k],a[k+1],b[k+1],b[k],warn?0xe8c23e:slab?0xc0beb8:0xa7a49d,warn?0:slab?27:23)
   }
   for(const k of [0,7]){""", """   for(let k=0;k<9;k++){
    const warn=k===2||k===6,slab=k===0||k===8, tactile=k===3||k===5
    m.quad(a[k],a[k+1],b[k+1],b[k],warn?0xe3bd40:slab?0xb7b6ac:tactile?0x777775:0x9d9b91,slab?27:23)
   }
   for(const k of [0,9]){""")
    marker=" for(const {center,draws} of batches.values())"
    swap(marker,(HERE/"station.js").read_text("utf8")+"\n"+marker)

    # Reuse the primary branch's early depth test on the unmodified sky shader.
    swap("""   gl.disableVertexAttribArray(0);gl.disableVertexAttribArray(1);gl.disable(gl.DEPTH_TEST);environment.background(w,h);
   gl.drawArrays(gl.TRIANGLES,0,3);
   gl.enable(gl.DEPTH_TEST);gl.useProgram(view);""",
         """   gl.enable(gl.DEPTH_TEST);gl.useProgram(view);""")
    swap("drawActors(span);train.draw", """    drawActors(span)
    gl.disableVertexAttribArray(0);gl.disableVertexAttribArray(1);
    gl.depthRange(1,1);gl.depthFunc(gl.LEQUAL);gl.depthMask(false)
    environment.background(w,h);gl.drawArrays(gl.TRIANGLES,0,3)
    gl.depthRange(0,1);gl.depthFunc(gl.LESS);gl.depthMask(true)
    train.draw""")
    return page.replace("0.9.4","0.9.5")

def main(source):
    text=(REVIEW/"Strancice_V094.html").read_text("utf8")
    a,b=text.split("const spec=",1)
    spec,end=json.JSONDecoder().raw_decode(b)
    page=a+"const spec=@spec@"+b[end:]
    houses=read("buildings.json")
    home={int(id):ring for ring,id,*_ in spec["region"]["homes"]}
    assert len({q["id"] for q in houses})==42
    fields=("wall","roof","cover","shape","origin","front","skylights","panels","chimneys")
    for q in houses:
        id=q["id"]
        assert id not in spec["arch84"]["custom"] and str(id) not in spec["fronts92"] and home[id]==q["ring"],id
    spec["environment092"]=dict(buildings={q["id"]:{k:q[k] for k in fields if k in q} for q in houses})
    remove = {tuple(p) for p in read("fences.json").values()}
    original = spec["gardens"]
    spec["gardens"]=[p for p in original if tuple(p) not in remove]
    fences=len(original)-len(spec["gardens"])
    data,geo=load_dtm(source,spec)
    print("Georeference",geo,flush=True)
    prior=project_rows()
    features,cleared,new_cover,changes=merge(spec,data,prior)
    counts={}
    for f in features:
        key=f["properties"]["typ"] if f["properties"]["kod"]!="photo-ortho" else "Fotografie a ortofoto"
        counts[key]=counts.get(key,0)+1
    print("Surface contributions",counts,changes,flush=True)
    changed=trim(spec,new_cover) if new_cover else []
    # Apply the verified primary-branch cut to older near-floor lane fragments.
    import importlib.util
    source_lane=importlib.util.spec_from_file_location("public_lane",HERE.parent/"v091-public/baked.py")
    lane=importlib.util.module_from_spec(source_lane)
    source_lane.loader.exec_module(lane)
    grid=page.split('const grid=await unzip("',1)[1].split('"',1)[0]
    lane.erase_lane(spec,grid)
    duplicates=clean(spec)
    print("Adjusted baked mesh",changed,"fences",fences,flush=True)
    report=dict(georeference=geo,treatments=counts,changes=changes,trimmed=changed,fences=fences,features=features,cleared=cleared,duplicate_baked_faces_removed=duplicates)
    included={q["properties"]["id"]:q["properties"] for q in features}
    report["register"]=[included.get(r["id"],dict(r,status=r.get("status") or ("Oddělená výšková úroveň" if r["uroven"]!="0"
        else "Podklad hranic, materiálu nebo pokrytí"))) for r,g in data]
    (REVIEW/"environment095.json").write_text(json.dumps(report,ensure_ascii=False,separators=(",",":")),"utf8")
    output=REVIEW/"Strancice_V095.html"
    tmp=output.with_suffix(".partial")
    tmp.write_text(runtime(page).replace("@spec@",json.dumps(spec,ensure_ascii=False,separators=(",",":"))),"utf8")
    tmp.replace(output)
    print(output,output.stat().st_size,flush=True)

if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--dtm", type=Path, default=Path("../_v08/v095/dtm"))
    main(cli.parse_args().dtm)
