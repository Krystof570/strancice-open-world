"""Build the V0.9.2 environment over the verified V0.9.1 offline HTML."""
import json
from pathlib import Path
import subprocess
import sys
from aprons import add_paving

HERE = Path(__file__).resolve().parent
REVIEW = Path("Saved/Review")
SOURCE = REVIEW/"Strancice_V091.html"
TARGET = REVIEW/"Strancice_V092.html"

def data(name):
    return json.loads((HERE/name).read_text("utf8"))

def json_text(value):
    return json.dumps(value, ensure_ascii=False, separators=(",",":"))

def build():
    if not SOURCE.is_file():
        subprocess.run([sys.executable, "-X", "utf8", "-B", str(HERE.parent/"v091/build.py")], check=True)
    sys.path.insert(0,str(HERE.parent/"v091"))
    # Load geometry helpers using a distinct module name when the build is imported.
    from importlib.util import module_from_spec, spec_from_file_location
    module = spec_from_file_location("public_spaces", HERE.parent/"v091/build.py")
    public_spaces = module_from_spec(module)
    module.loader.exec_module(public_spaces)
    page = SOURCE.read_text("utf8")
    start = page.index("const spec=")+11
    spec, end = json.JSONDecoder().raw_decode(page, start)
    buildings = data("buildings.json")
    ids = {int(id):ring for ring,id,*_ in spec["region"]["homes"]}
    assert len({q["id"] for q in buildings}) == len(buildings)
    for q in buildings:
        id = q["id"]
        assert id not in spec["arch84"]["custom"] and ids[id] == q["ring"],id
    features = add_paving(spec, data("aprons.json"), public_spaces.encode, public_spaces.polygon)
    removal = {int(i):p for i,p in data("fences.json").items()}
    assert all(spec["gardens"][i] == p for i,p in removal.items())
    spec["gardens"] = [p for i,p in enumerate(spec["gardens"]) if i not in removal]
    paths = data("access.json")
    fields = ("wall","roof","cover","shape","origin","front","skylights","panels","chimneys")
    spec["environment092"] = {
        "buildings":{q["id"]:{k:q[k] for k in fields if k in q} for q in buildings},
        "paths":paths
    }
    page = page[:start].replace("0.9.1","0.9.2")+json_text(spec)+page[end:]

    def swap(old,new):
        nonlocal page
        if page.count(old) != 1:
            raise ValueError(f"V0.9.1 runtime changed at {old[:90]}")
        page = page.replace(old,new,1)

    start_house = "function house(m,[p,id,storeys,use],near){"
    swap(start_house, (HERE/"environment.js").read_text("utf8")+start_house)
    swap(" const school=id==14546574"," const surveyed=surveyedRoofs[id]\n const school=id==14546574")
    swap(" const wall=facadeData(id)?.[0]", " const wall=surveyed?.front?.wall??facadeData(id)?.[0]")
    swap(" const eave=base+.43+levels*2.94", """ const eave=surveyed?Math.min(...surveyed.wall.flatMap(edge=>edge.map(p=>p[1]))):base+.43+levels*2.94""")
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

    # Show the playable alternative in the game map. Retain the source layer.
    swap("  for(const p of geoData.ponds){", """  ctx.strokeStyle='#7ed6d2';ctx.lineWidth=4
  for(const {line} of Object.values(spec.environment092.paths)){
   ctx.beginPath();ctx.moveTo(...line[0]);for(const p of line.slice(1))ctx.lineTo(...p);ctx.stroke()
  }
  for(const p of geoData.ponds){""")

    swap("const layers=spec.paving.tiles", (HERE/"lookup.js").read_text("utf8"))
    swap(" const idx=tileId(x,z),g=layers[idx]\n if(!g)return -1", """ const idx=tileId(x,z)
 if(!layers[idx])return -1""")
    swap(" const end=g[0]+7*g[1]\n for(let j=g[0];j<end;j+=7){", """ const runs=surfaceCells(idx)
 for(const j of runs[(a>>11)+(b>>11)*8]||[]){""")

    # Let depth reject sky pixels covered by opaque geometry before shading.
    # Restore the depth state before rendering the train's blended glass.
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

    target = TARGET.with_suffix(".partial")
    target.write_text(page,"utf8")
    target.replace(TARGET)
    (REVIEW/"environment092.json").write_text(json_text({"features":features}),"utf8")
    print(TARGET,TARGET.stat().st_size,"buildings",len(buildings),
          "aprons",len(features),"new m²",round(sum(q["area"] for q in features),2))

if __name__ == "__main__":
    build()
