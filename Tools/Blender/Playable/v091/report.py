"""Report the final game's measured coverage and each original V0.9 finding."""
from base64 import b64decode
from pathlib import Path
import csv
import gzip
import json
from collections import Counter
import numpy as np
from shapely.geometry import box, shape

REVIEW = Path("Saved/Review")
DOCS = Path("docs/v091")
HERE = Path(__file__).resolve().parent
OLD = REVIEW / "Strancice_V09_RC.html"
NEW = REVIEW / "Strancice_V091.html"

CLASS = {"asphalt":"asfalt","blocks":"zámková dlažba","stone":"kamenná dlažba",
         "concrete":"beton","gravel":"štěrk"}

def data(name):
    return json.loads((REVIEW/name).read_text("utf8"))

def table(name, header, rows):
    with (DOCS/name).open("w",encoding="utf-8-sig",newline="") as f:
        writer=csv.writer(f,delimiter=";",lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)

def state(source):
    return json.JSONDecoder().raw_decode(source,source.index("const spec=")+11)[0]

def check_payload():
    a,b=(p.read_text("utf8") for p in (OLD,NEW))
    old,new=map(state,(a,b))
    for k in ("rail83","railways","lifts","route","photo","bounds","barrier_grid"):
        assert old[k]==new[k],k
    assert old["region"]==new["region"]
    def stock(s):
        return s[s.rindex('})({"doors"'):].split("\n jump(0);",1)[0]
    assert stock(a)==stock(b)
    def grid(s):
        return gzip.decompress(b64decode(s.split('const grid=await unzip("',1)[1].split('"',1)[0]))
    g,h=map(grid,(a,b))
    m=new["barrier_grid"]
    n=m["width"]*m["height"]
    assert g[:-n]==h[:-n]
    G,H=(np.frombuffer(v,"u1",count=n,offset=len(v)-n) for v in (g,h))
    changed=G!=H
    assert np.all(H[changed]==0)
    assert int(changed.sum())==sum(data("walk091.json").values())
    print("Unchanged railway, world height model, road axes, lifts and train payload")
    print("Corrected ground mask cells",int(changed.sum()))
    return new

def publish(log, name):
    text=(REVIEW/log).read_text("utf8")
    (DOCS/name).write_text("\n".join(line.rstrip() for line in text.splitlines())+"\n","utf8")
    return text

def geometry_map(spec):
    public=data("public091.json")
    features=public["features"]
    table("plochy.csv",["ID","Místo","Povrch","Plocha [m²]","Podklad"],
        ([f["id"],f["name"],CLASS[f["surface"]],f["area"],f["source"]] for f in features))
    public["lines"]=[[a,b,t] for a,b,_,t,*_ in spec["region"]["lines"]]
    template=(HERE/"map.html").read_text("utf8")
    (DOCS/"mapa.html").write_text(template.replace("/*DATA*/",json.dumps(public,ensure_ascii=False)),"utf8")
    shapes=[(f["id"],shape(f["geometry"])) for f in features]
    zone=data("auditV091.json")["zones"]
    rows=[]
    for i in range(64):
        x,z=i%8*252,i//8*252
        bounds=box(x,z,x+252,z+252)
        areas=[(k,g.intersection(bounds).area) for k,g in shapes if g.intersects(bounds)]
        areas=[(k,a) for k,a in areas if a>.01]
        rows.append([chr(65+i%8)+str(i//8+1),x,z,zone[i]["roads"],zone[i]["walks"],
                     zone[i]["rails"],len(areas),round(sum(a for _,a in areas),2),
                     "Plošná rekonstrukce a ortofoto" if areas else "Ortofoto a kontrola existující mapové vrstvy"])
    table("sektory.csv",["Sektor","X","Z","Silniční vzorky","Pěší vzorky","Kolejové vzorky",
        "Upravené polygony","Upravená plocha v sektoru [m²]","Rozsah"],rows)
    print("Public surface results",len(features),public["added"],public["replaced"])

def findings():
    candidates=data("integrity09.json")["findings"]
    old=data("integrity09.probe.json")["warnings"]
    new=data("integrity091.probe.json")["warnings"]
    askey=lambda q:(q["id"],q["type"])
    before,after=(Counter(askey(q) for q in rows) for rows in (old,new))
    touches=data("walk091.json")
    top={"osa-2619","osa-2620","osa-2621"}
    spiral={"osa-2625","osa-2626","osa-2627","osa-2628"}
    lifts={"osa-2698","osa-2699","osa-3310","osa-3311","osa-3312","osa-3313","osa-3314","osa-3315","osa-3316"}
    slope={"osa-2714","osa-2717","osa-2719","osa-2720"}
    rows=[]
    for item in candidates:
        id,t=askey(item)
        n=after[(id,t)]
        if id in top:
            status="Oddělené úrovně"
            note="Horní lávka má po třech přímých úsecích podlahu −7,55 m. Kontrola zespodu čte terén a ochrannou masku pod lávkou. Provoz lávky ověřen chůzí."
        elif id in spiral:
            status="Oddělené úrovně"
            note="Osa v půdorysu sleduje točité schodiště nad zemí. Schodiště používá samostatný výškový profil. Zábranu u šachty je nutné zachovat."
        elif id in lifts:
            status="Chráněná šachta a nástupy"
            note="Úsek obsahuje šachtu nebo přístup na vyšší úrovni. Přístup přes dveře a výjezd v obou směrech ověřeny ve hře."
        elif id=="osa-2681":
            status="Pevná budova"
            note="Konec mapované pěšiny zasahuje do obrysu Sokolovny 14544661. Obvod domu zůstává uzavřený."
        elif id in touches:
            status="Opraveno" if not n else "Částečně opraveno" if n<before[(id,t)] else "Zbylý bod k ověření"
            note=f"Souvislé zpevnění a ověření malého koridoru proti trojúhelníkům a půdorysům. Upraveno {touches[id]} buněk překážkové masky."
        elif id in slope:
            status="Sklon k terénnímu ověření"
            note="Lesní pěšina po výrazně svažitém úbočí. Ortofoto ukazuje les bez zpevněného schodiště; přesná niveleta není vidět."
        elif id=="osa-3140":
            status="Ponechána výsadba"
            note="Osa protíná lem výsadby u severní strany náměstí. Průchod obchází záhon po navazující dlažbě."
        else:
            status="Podélný profil k ověření"
            note=("Vrbová: prudké napojení při zadním okraji náměstí v blízkosti stínu fasády." if id=="osa-2536" else
                  "Sokolská: prudký svah před napojením na pěší větev Sokolovny. Na ortofotu je část ve stínu stromů.")
        rows.append([id,t,item["x"],item["z"],before[(id,t)],n,status,note])
    assert len(rows)==29
    table("kandidati.csv",["ID","Typ","X","Z","Vzorků V0.9","Vzorků V0.9.1","Vyhodnocení","Zdůvodnění"],rows)
    print("Audit classifications",Counter(q[6] for q in rows))

def tests():
    rides=data("rides091.json")
    assert len(rides)==22 and all(b["status"]=="OK" for _,b in rides)
    table("jizdy.csv",["Ulice","Délka [m]","RMS před [procentní bod]","RMS po [procentní bod]","Příčný sklon [%]","Stav"],
          ([b["street"],b["metres"],a["rms"],b["rms"],b["cross"],b["status"]] for a,b in rides))
    audit=data("integrity091.json")
    table("trat.csv",["LOD","Trojúhelníky","Nulové","Duplicity","Kandidátní testy vlaku","Průniky"],
        ([k,q["triangles"],q["degenerate"],q["duplicates"],q["train_candidate_tests"],q["train_clusters"]] for k,q in audit["summary"].items()))
    table("dvere.csv",["Vůz","Podélná poloha dveří [m]","Odstup [m]","Výškový rozdíl [m]","Přístup"],
        ([d["i"]+1,d["u"],round(d["gap"],5),round(d["vertical"],5),d["walkable"]] for d in audit["doors"]))
    assert all(q["train_clusters"]==0 for q in audit["summary"].values())
    assert len(audit["doors"])==6 and all(q["walkable"] for q in audit["doors"])
    a=data("auditV091.json")
    table("prujezdnost.csv",["Metrika","Hodnota"],[
        ["Silniční vzorky",sum(q["roads"] for q in a["zones"])],
        ["Pěší vzorky",sum(q["walks"] for q in a["zones"])],
        ["Okraj vozidla mimo mapu",len(a["boundsOnly"])],
        ["Vnitřní kolize vozidla",len(a["collisions"])],
        ["Výškové vzorky nad prahem",len(a["steps"])],
        ["Obálky vybavení a překážek na dlažbě",len(a["walls"])],
    ])
    table("pruchody.csv",["Místo","Vzorků","Kolize","První","Poslední"],a["checks"])
    profile=publish("profiles091.txt","profily.txt")
    assert all(f'"profile":{p}' in profile for p in range(5)) and "PASS" in profile
    browser=publish("browser091.txt","provoz.txt")
    assert all(p in browser for p in ("PASS []","LOD 1","Round 2 73","Lift 4","navrat-zapad","navrat-vychod"))
    publish("train091.txt","vlak.txt")
    fps=publish("perf091.txt","fps.txt")
    scenes=[json.loads(line.split(" ",2)[2]) for line in fps.splitlines() if line.startswith("V091 ") and "{" in line]
    assert len(scenes)==6 and all(q["profile"]==2 and q["gl"]==0 for q in scenes)

if __name__=="__main__":
    DOCS.mkdir(exist_ok=True,parents=True)
    geometry_map(check_payload())
    findings()
    tests()
