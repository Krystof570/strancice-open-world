"""Generate the private comparison, public audit atlas and checked offline archive."""
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path
import shutil
import sys
import zipfile

HERE=Path(__file__).resolve().parent
REVIEW=Path("Saved/Review")
QA=REVIEW/"qa095"
DOCS=Path("docs/v095")
LOCAL=Path("../V095_KONTROLA")
REFS=Path("../_v08/v095/references")
GAME=REVIEW/"Strancice_V095.html"
VERSIONS={"pred":"V094","po":"V095"}
EXTRA={"forecourt-night":"Přednádraží po setmění","platformnorth-wet":"Nástupiště za mokra"}

def read(path):
    return json.loads(path.read_text("utf8"))

def table(path,columns,rows):
    with path.open("w",encoding="utf-8-sig",newline="") as f:
        writer=csv.writer(f,delimiter=";",lineterminator="\n")
        writer.writerow(columns)
        writer.writerows(rows)

def game_spec(source):
    return json.JSONDecoder().raw_decode(source.read_text("utf8").split("const spec=",1)[1])[0]

def mapping(report, buildings):
    import shapely as sh
    from shapely.geometry import shape
    spec=game_spec(GAME)
    named=[(name,sh.LineString([a,b])) for a,b,name,k,*_ in spec["region"]["lines"] if name and a!=b and k!="rail"]
    names,lines=zip(*named)
    tree=sh.STRtree(lines)
    used=[]
    # Publication map has the actual adopted contours. Preserve holes and parts.
    for f in report["features"]:
        p=f["properties"]
        g=shape(f["geometry"])
        where=names[tree.nearest(g.representative_point())]
        area=p["area_game"]
        old=p["kod"]=="photo-ortho"
        title=p["typ"] if old else where+" · "+p["typ"]
        certainty="Zdroj "+p.get("source","fotografická reference a ortofoto")
        if not old:
            certainty=f"DTM {p['id']} · {p['kod']} · materiál {p['povrch_kod']} · úroveň 0"
        used.append(dict(id=p["id"],title=title,kind="Zpevnění podle fotografií" if old else p["typ"],
                         source="Foto" if old else "DTM",detail=f"{certainty} · {area:.2f} m² v plánu hry",
                         geometry=f["geometry"]))
    for f in report["cleared"]:
        p=f["properties"]
        where=names[tree.nearest(shape(f["geometry"]).representative_point())]
        used.append(dict(id=p["id"],title=where+" · "+p["typ"],kind=p["typ"],source="Odstranění",
                         detail=f'{p["area_game"]:.2f} m² dřívějšího zpevnění odstraněno podle hranic DTM.',
                         geometry=f["geometry"]))
    for b in buildings:
        used.append(dict(id=b["id"],title=b["street"]+" · "+str(b["id"]),kind="Stavba",source="RÚIAN",
                         detail="RÚIAN a DMP OK. Vrchol střechy Bpv "+str(round(b["top"]+425,2))+" m.",
                         geometry=dict(type="Polygon",coordinates=[b["ring"]])))
    heritage=Counter(f["source"] for f in used)
    data=dict(features=used,
              summary=f"{heritage['DTM']} importovaných polygonů DTM, {heritage['Foto']} doložených doplňků a {heritage['RÚIAN']} převzatých staveb. Odstranění zpevnění je zakreslené v {heritage['Odstranění']} dlaždicích.",
              lines=[[a,b,t] for a,b,_,t,*_ in spec["region"]["lines"]])
    html=(HERE/"map.html").read_text("utf8").replace("/*DATA*/",json.dumps(data,ensure_ascii=False,separators=(",",":")))
    (DOCS/"mapa.html").write_text(html,"utf8")

def galleries(local=False):
    dest=LOCAL if local else DOCS
    dest.mkdir(exist_ok=True,parents=True)
    views=read(HERE/"views.json")
    views.update({name:{"title":label,"references":[]} for name,label in EXTRA.items()})
    items=[]
    for key,v in views.items():
        row={"title":v["title"]}
        for state,version in VERSIONS.items():
            src=QA/version/(key+".jpg")
            assert src.stat().st_size>10000,src
            if local:
                path="../hra08/"+src.as_posix()
            else:
                folder=dest/state
                folder.mkdir(exist_ok=True)
                shutil.copyfile(src,folder/src.name)
                path=state+"/"+src.name
            row["prior" if state=="pred" else "rc"]=path
        if local and v["references"]:
            for name in v["references"]:
                image=REFS/"foto"/(name+".webp")
                assert image.is_file(),image
                row.setdefault("refs",[]).append([name,image.as_posix()])
        items.append(row)
    template=(HERE.parent/"v09/compare.html").read_text("utf8")
    template=template.replace("V0.9 RC","V0.9.5").replace("V0.8.4 · spojená verze","V0.9.4")
    template=template.replace("Fotografie · úsek","Fotografie")
    if not local:
        template=template.replace('<button id="game">','<a style="color:#add0bb" href="mapa.html">Mapa úprav</a><button id="game">')
    (dest/"index.html").write_text(template.replace("/*DATA*/",json.dumps(items,ensure_ascii=False)),"utf8")
    print(dest,len(items),"paired views",sum(len(q.get("refs",[])) for q in items))

def register(report):
    columns=["ID","Typ","Kód","Úroveň","Poloha třída","Výška třída","Povrch kód","Datum změny","Stav","Využitá plocha [m²]"]
    table(DOCS/"dtm.csv",columns,([p["id"],p["typ"],p["kod"],p["uroven"],p.get("presnost_poloha",""),
          p.get("presnost_vyska",""),p.get("povrch_kod",""),p.get("datum_zmeny",""),p["status"],p.get("area_game","")]
          for p in report["register"]))
    controls=report["georeference"]["controls"]
    table(DOCS/"transformace.csv",["DTM","RÚIAN","X [m]","Z [m]","Poměr překryvu","Odchylka obrysu [m]"],
          (list(c.values()) for c in controls))
    table(DOCS/"stavby.csv",["RÚIAN","Nejbližší ulice","X [m]","Z [m]","Střecha","Vrchol Bpv [m]","Vzorků DMP OK"],
          ([q["id"],q["street"],*q["anchor"],q["shape"],round(q["top"]+425,2),q["sample"]] for q in read(HERE/"buildings.json")))

def tests():
    for path in ["sektory.csv","upozorneni.csv","surface-summary.json","rail-profile.json"]:
        src=QA/path
        assert src.stat().st_size>20,src
        shutil.copyfile(src,DOCS/path)
    logs={"audit095":"geometrie","rides095":"jizdy","traffic095":"doprava","contact095":"sberac",
          "train095":"vlak","profiles095":"profily","shops095":"obchody","browser095":"hrani","perf095":"vykon",
          "walk095":"pesky","bridge095":"most"}
    data={name:(REVIEW/(source+".txt")).read_text("utf8").strip() for source,name in logs.items()}
    for name,value in data.items():
        assert value,name
        (DOCS/(name+".txt")).write_text(value+"\n","utf8")
    assert len(data["jizdy"].splitlines())==22 and all(s.endswith("OK OK") for s in data["jizdy"].splitlines())
    assert all(f'"profile":{p}' in data["profily"] for p in range(5))
    assert "PASS imported actual V094 save" in data["obchody"] and "S9 departure" in data["obchody"]
    assert all(flag in data["hrani"] for flag in ["PASS []","Lift 4","navrat-zapad","navrat-vychod"])
    assert "Parked and reversed true true" in data["doprava"]
    assert "PASS bridge approach" in data["most"]
    cases=[]
    for line in data["vykon"].splitlines():
        if line.startswith(("V094 ","V095 ")) and "{" in line:
            version,site,blob=line.split(" ",2)
            q=json.loads(blob)
            assert q["gl"]==0 and q["pending"]==0 and q["profile"]==2
            cases.append([version,site,q["width"],q["height"],q["hz"],q["p95ms"],q["draws"]])
    assert len(cases)>=6 and {r[0] for r in cases}=={"V094","V095"}
    table(DOCS/"fps.csv",["Verze","Místo","Šířka","Výška","FPS","P95 [ms]","Volání vykreslení"],cases)

def package():
    content=GAME.read_bytes()
    assert "Strančice Online V0.9.5".encode() in content and b"station-screen-" in content
    (DOCS/"SHA256.txt").write_text(sha256(content).hexdigest()+"  "+GAME.name+"\n","utf8")
    output=Path("..")/GAME.name
    shutil.copyfile(GAME,output)
    zipname=output.with_suffix(".zip")
    prohibited=(".webp".encode(),b".MP4",b"window.referenceView=",b"_v08/v095/references")
    assert not any(token in content for token in prohibited)
    with zipfile.ZipFile(zipname,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
        z.write(output,output.name)
        for f in sorted(DOCS.rglob("*")):
            if not f.is_file():
                continue
            assert f.suffix in {".md",".csv",".jpg",".txt",".html",".json"},f
            blob=f.read_bytes()
            if f.suffix==".jpg":
                assert blob==(QA/VERSIONS[f.parent.name]/f.name).read_bytes()
            else:
                assert not any(v in blob for v in prohibited),f
            z.write(f,"Kontrola/"+f.relative_to(DOCS).as_posix())
    with zipfile.ZipFile(zipname) as z:
        assert z.testzip() is None and sha256(z.read(output.name)).digest()==sha256(content).digest()
        print(output,output.stat().st_size,zipname,zipname.stat().st_size,len(z.namelist()))

if __name__=="__main__":
    DOCS.mkdir(exist_ok=True,parents=True)
    report=read(REVIEW/"environment095.json")
    register(report)
    mapping(report,read(HERE/"buildings.json"))
    galleries()
    if "--local" in sys.argv:
        galleries(local=True)
    if "--release" in sys.argv:
        tests()
        package()
