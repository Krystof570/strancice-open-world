"""Audit all 441 sectors of the assembled V095, including DTM mesh/height agreement."""
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

HERE=Path(__file__).resolve().parent
REVIEW=Path("Saved/Review")
QA=REVIEW/"qa095"
sys.path.insert(0,str(HERE.parent/"v086"))
from validate import plans, area_in, read_game, legacy_validate
from rail_profile import upper_profile

def read(path):
    return json.loads(path.read_text("utf8"))

def write(path,data):
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2),"utf8")

def csv_table(path, data):
    if not data:
        return
    with path.open("w",encoding="utf-8-sig",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=data[0],delimiter=";",lineterminator="\n")
        writer.writeheader()
        writer.writerows(data)

def class_note(id,kind):
    n=int(id[4:]) if id.startswith("osa-") else -1
    if n in (2619,2620,2621,2625,2626,2627,2628,2698,2699,3310,3311,3312,3313,3314,3315,3316):
        return "Průmět lávky, schodiště nebo chráněné šachty. Rozhoduje praktický test vyšší úrovně."
    if n in (2690,3066,2681,3140):
        return "Osa zasahuje překážku. Prověřená obchůzka V092 používá navazující průchozí plochu."
    if n in (2536,2797,2714,2717,2719,2720):
        return "Sklon je doložen DMR 5G. Přesná niveleta cesty v terénu vyžaduje místní podklad."
    if n==2902:
        return "Napojení na severozápadní most má vlastní výškový profil. Při importu byl zachován po celé spojovací pěšině."
    return "Přehodnoceno stejným vzorkováním kolizní a výškové sítě."

def main():
    before,after=(REVIEW/f"Strancice_V{v}.html" for v in ("094","095"))
    QA.mkdir(exist_ok=True,parents=True)
    raw=QA/"runtime.json"
    stamp=QA/"build.sha256"
    digest=sha256(after.read_bytes()).hexdigest()
    if not (raw.exists() and raw.with_name("runtime-surface.json").exists() and stamp.exists() and stamp.read_text()==digest):
        subprocess.run(["node",str(HERE.parent/"v086/probe.cjs"),str(after),str(raw)],check=True)
        stamp.write_text(digest)
    a,old_page=read_game(before)
    b,new_page=read_game(after)
    assert all(a[k]==b[k] for k in ("railways","rail83","lifts","route","footprints","region",
                                    "routes93","walk92","fronts92","green93","photo"))
    cut=lambda s,key,tail:s[s.index(key):s.index(tail,s.index(key))]
    assert cut(old_page,'const train=await (async function(unit,line){',' jump(0);quality(2);begin();')==cut(
        new_page,'const train=await (async function(unit,line){',' jump(0);quality(2);begin();')
    assert cut(old_page,'function makeMarket(', "const saveKey='strancice-play-v094'")==cut(
        new_page,'function makeMarket(', "const saveKey='strancice-play-v094'")
    print("PASS rail, lifts, occupancy, routes, shops and save data contract",flush=True)
    old,dup_a,bad_a,over_a=plans(a)
    new,dup_b,bad_b,over_b=plans(b)
    print("Paving plan",dup_a,dup_b,bad_a,bad_b,"overlap",sum(v for k,v in over_b),flush=True)
    mesh=read(raw.with_name("runtime-surface.json"))
    probe=read(raw)
    assert len(mesh["sectors"])==len(probe["sectors"])==441
    summary=dict(physical_facets=mesh["physical"],max_grade_delta=max(s["maxDelta"] for s in mesh["sectors"]),
                 overlays_unknown=sum(s["negativeCover"] for s in mesh["sectors"]),
                 sum_overlap=round(sum(v for _,v in over_b),10),duplicates=dup_b,
                 invalid=bad_b,roads=sum(s["roads"] for s in probe["sectors"]),
                 walks=sum(s["walks"] for s in probe["sectors"]),
                 heights=sum(s["heights"] for s in probe["sectors"]))
    print("Sector sample",summary,flush=True)
    write(QA/"surface-summary.json",summary)
    write(QA/"surface-warnings.json",mesh["warnings"])
    sectors=[]
    for i,(draw,collision) in enumerate(zip(mesh["sectors"],probe["sectors"])):
        sectors.append(dict(id=f"{i%21:02d}-{i//21:02d}",x=i%21*100,z=i//21*100,
                            paved_before=round(area_in(i,old),3),paved_after=round(area_in(i,new),3),
                            roads=collision["roads"],walks=collision["walks"],heights=collision["heights"],
                            mesh_faces=draw["faces"],grade_delta=round(draw["maxDelta"],6)))
    csv_table(QA/"sektory.csv",sectors)
    full=QA/"integrity.json"
    if not (full.exists() and (QA/"checked-integrity.sha256").exists() and (QA/"checked-integrity.sha256").read_text()==digest):
        legacy_validate(after,full,raw)
        (QA/"checked-integrity.sha256").write_text(digest)
    rail=upper_profile(after.read_text("utf8"),probe)
    write(QA/"rail-profile.json",rail)
    print("Rail upper profile",json.dumps(rail,ensure_ascii=False),flush=True)
    findings=read(full)["findings"]
    old_rows=read(Path("docs/v093/kontrola-trasy.json"))["findings"]
    current={(q["id"],q["type"]):q for q in findings}
    previous={(q["id"],q["type"]):q for q in old_rows}
    print("Before",Counter(k[1] for k in previous),"after",Counter(k[1] for k in current),flush=True)
    bridge_approach=("osa-2902","skok_vysky")
    assert bridge_approach not in current,"Height discontinuity on the north-west bridge approach"
    checks=[]
    for key in sorted(previous.keys()|current.keys()):
        data=previous.get(key,current.get(key))
        state="Přetrvává" if key in previous and key in current else "Odeznělo" if key in previous else "Nový nález"
        checks.append(dict(id=key[0],kind=key[1],x=data["x"],z=data["z"],state=state,note=class_note(*key)))
    csv_table(QA/"upozorneni.csv",checks)
    assert not dup_b and not bad_b,summary
    assert summary["sum_overlap"]<.0005 and summary["overlays_unknown"]==0 and summary["max_grade_delta"]<.012,summary

if __name__=="__main__":
    main()
