"""Prepare the release QA tables from the recorded test results."""
from pathlib import Path
import csv
import json
import statistics

review=Path("Saved/Review")
docs=Path("docs/v09")

def publish(log, name):
    text=(review/log).read_text("utf8")
    (docs/name).write_text("\n".join(line.rstrip() for line in text.splitlines())+"\n","utf8")
    return text

def table(name, header, rows):
    with (docs/name).open("w",encoding="utf-8-sig",newline="") as file:
        csvwriter=csv.writer(file,delimiter=";",lineterminator="\n")
        csvwriter.writerow(header)
        csvwriter.writerows(rows)

def audit():
    baseline=json.loads((review/"auditV084A.json").read_text("utf8"))
    candidate=json.loads((review/"auditV09_RC.json").read_text("utf8"))
    for key in ("boundsOnly","collisions"):
        assert baseline[key]==candidate[key],key
    assert all(not q[2] for q in candidate["checks"])
    assert not candidate["trees"]
    summary=[
        ["Vzorky silničních os",sum(q["roads"] for q in candidate["zones"])],
        ["Vzorky pěších tras",sum(q["walks"] for q in candidate["zones"])],
        ["Okraj vozidla mimo mapu",len(candidate["boundsOnly"])],
        ["Vnitřní kolize vozidla na ose",len(candidate["collisions"])],
        ["Výšková upozornění",len(candidate["steps"])],
        ["Přesahy pevných obálek na zpevněnou plochu",len(candidate["walls"])],
        ["Kontrolní spojnice",len(candidate["checks"])],
    ]
    table("audit.csv",["Metrika","Hodnota"],summary)

def integrity():
    result=json.loads((review/"integrity09.json").read_text("utf8"))
    assert len(result["sectors"])==441
    table("k-overeni.csv",["ID","Typ","X","Z","Zjištění","Jistota","Priorita","Stav"],
        ([q[k] for k in ("id","type","x","z","detail","confidence","severity","status")]
         for q in result["findings"]))
    table("trat.csv",["LOD","Trojúhelníky","Nulové","Duplicity","Kandidátní testy vlaku","Průniky"],
        ([key,item["triangles"],item["degenerate"],item["duplicates"],
          item["train_candidate_tests"],item["train_clusters"]] for key,item in result["summary"].items()))
    table("dvere.csv",["Vůz","Podélná poloha dveří [m]","Odstup [m]","Výškový rozdíl [m]","Pěší přístup"],
        ([d["i"]+1,d["u"],round(d["gap"],5),round(d["vertical"],5),d["walkable"]] for d in result["doors"]))
    assert all(v["train_clusters"]==0 for v in result["summary"].values())
    assert len(result["doors"])==6 and all(q["walkable"] for q in result["doors"])

def rides():
    rows=json.loads((review/"rides09.json").read_text("utf8"))
    assert len(rows)==22 and all(b["status"]=="OK" for _,b in rows)
    table("jizdy.csv",["Ulice","Délka [m]","Převýšení [m]","Příčný sklon [%]",
        "RMS změny sklonu [p. b.]","Výsledek"],
        ([b["street"],b["metres"],b["rise"],b["cross"],b["rms"],b["status"]] for a,b in rows))

def performance():
    rows=[]
    for line in (review/"perf09.txt").read_text("utf8").splitlines():
        if " {" not in line:
            continue
        version,place,result=line.split(maxsplit=2)
        frame=json.loads(result)
        assert not frame["pending"] and not frame["gl"] and frame["rotation"] > 0
        rows.append([version,place,frame["profile"],frame["width"],frame["height"],
                     frame["hz"],frame["p95ms"],frame["draws"]])
    assert len(rows)==12
    table("fps.csv",["Verze","Místo","Profil","Šířka","Výška","FPS","P95 [ms]","Vykreslovací volání"],rows)
    for version in ("V084_combined","V09_RC"):
        group=[q for q in rows if q[0]==version]
        hz=[q[5] for q in group]
        print(version,round(statistics.mean(hz),1),min(hz),max(hz),sum(q[7] for q in group))

if __name__=="__main__":
    audit()
    rides()
    integrity()
    grounds=json.loads(publish("grounds09.txt","geometrie.txt"))
    assert grounds["road"]==0 and grounds["blockedGround"]==0 and not any(grounds["open"])
    profiles=publish("qa09-final.txt","profily.txt")
    assert all(f'"profile":{p}' in profiles for p in range(5)) and "PASS" in profiles
    operations=publish("browser09.txt","provoz.txt")
    assert all(mark in operations for mark in ("PASS []","LOD 1","Round 2 73","Lift 4","navrat-zapad","navrat-vychod"))
    performance()
