"""Publish the offline map, before/after gallery, object register and release ZIP."""
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import shutil
import sys
import zipfile

HERE = Path(__file__).resolve().parent
REVIEW = Path("Saved/Review")
DOCS = Path("docs/v092")
LOCAL = Path("../V092_KONTROLA")
SOURCES = Path("../STRANCICE_VIDEO_REFERENCE_V08_PLUS")
GAME = REVIEW/"Strancice_V092.html"
VARIANTS = {"pred":"V091","po":"V092"}
ROOF = {"gable":"sedlová","hip":"valbová","shed":"pultová","flat":"plochá"}

def data(p):
    return json.loads(p.read_text("utf8"))

def table(path, columns, rows):
    with path.open("w",encoding="utf-8-sig",newline="") as file:
        writer = csv.writer(file,delimiter=";",lineterminator="\n")
        writer.writerow(columns)
        writer.writerows(rows)

def make_map(buildings,walks):
    features = data(REVIEW/"environment092.json")["features"]
    total = sum(v["area"] for v in features)
    for f in features:
        f["source"] += f" · nově zpevněno {f['area']:.2f} m²"
    for b in sorted(buildings,key=lambda q:(q["street"],q["id"])):
        status = "Fotografie uliční strany, umístění a rozměry detailů přibližné." if "front" in b else "Výškový model a ortofoto. Členění zakrytých stran je schématické."
        features.append(dict(id=b["id"],name=f"{b['street']} · {b['id']}",surface="building",
          source=f"{ROOF[b['shape']].capitalize()} střecha · vrchol {b['top']+425:.2f} m Bpv. {status}",
          geometry=dict(type="Polygon",coordinates=[b["ring"]])))
    for id,route in walks.items():
        features.append(dict(id=id,name=route["name"],surface="walk",
          source="Ověřený průchod podél původní osy. Zaznamenáno také na mapě ve hře.",
          geometry=dict(type="LineString",coordinates=route["line"])))
    page = GAME.read_text("utf8")
    spec,_ = json.JSONDecoder().raw_decode(page,page.index("const spec=")+11)
    lines = [[a,b,t] for a,b,_,t,*_ in spec["region"]["lines"]]
    template = (HERE.parent/"v091/map.html").read_text("utf8")
    template = template[:template.index("const kinds=")]
    template = template.replace("V0.9.1","V0.9.2").replace("Mapa povrchů","Mapa úprav")
    template = template.replace("Zpevněné plochy","Stavby, zpevněné plochy a pěší obchůzky")
    template = template.replace("Povrch <select","Zobrazit <select")
    detail = dict(features=features,lines=lines,
                  summary=f"{len(buildings)} staveb · {len(walks)} pěší obchůzky · {total:.1f} m² nových ploch")
    (DOCS/"mapa.html").write_text(template.replace("/*DATA*/",json.dumps(detail,ensure_ascii=False))+
      (HERE/"map.js").read_text("utf8")+"\n</script>\n</html>\n","utf8")

def register(buildings):
    columns=["RÚIAN ID","Ulice nebo nejbližší komunikace","X [m]","Z [m]","Půdorys [m²]",
       "Střecha","Výška vrcholu Bpv [m]","Nad okolním terénem [m]","Vzorků DMP OK","P90 odchylky [m]",
       "Jistota","Priorita další úpravy","Dokončená práce a otevřené detaily"]
    table(DOCS/"stavby.csv",columns,(
       [b["id"],b["street"],*b["anchor"],b["area"],ROOF[b["shape"]],round(b["top"]+425,2),
        b["ground_clearance"],b["sample"],b["deviation"],
        "Vysoká pro půdorys, střední pro střechu a fotografovanou stranu" if "front" in b
        else "Vysoká pro půdorys, střední pro střechu, nízká pro fasády",
        "P2" if "front" in b else "P1",
        "Střecha a uliční strana. Zakryté strany a přesné kóty otevřené." if "front" in b
        else "Nový výškový průřez a střecha. Neověřená okna, dveře a sokly podle dosavadního stylu."]
       for b in buildings))

def gallery(local=False):
    views = data(HERE/"views.json")
    dest = LOCAL if local else DOCS
    dest.mkdir(exist_ok=True,parents=True)
    order = data(Path("../_v08/order84.json")) if local else []
    items = []
    for key,v in views.items():
        item = {"title":v["title"]}
        for state,version in VARIANTS.items():
            src = REVIEW/"qa092"/version/(key+".jpg")
            assert src.stat().st_size>10000,src
            if local:
                url = "../hra08/"+src.as_posix()
            else:
                folder = dest/state
                folder.mkdir(exist_ok=True)
                shutil.copyfile(src,folder/src.name)
                url = state+"/"+src.name
            item["prior" if state=="pred" else "rc"] = url
        if local and v["references"]:
            item["refs"] = []
            for n in v["references"]:
                section,name = order[n]
                image = SOURCES/"foto"/(name+".webp")
                assert image.is_file(),image
                item["refs"].append([section,image.as_posix()])
        items.append(item)
    template = (HERE.parent/"v09/compare.html").read_text("utf8")
    template = template.replace("V0.9 RC","V0.9.2").replace("V0.8.4 · spojená verze","V0.9.1")
    if not local:
        template = template.replace('<button id="game">','<a style="color:#add0bb" href="mapa.html">Mapa lokality</a><button id="game">')
    (dest/"index.html").write_text(template.replace("/*DATA*/",json.dumps(items,ensure_ascii=False)),"utf8")

def private_index(buildings):
    lookup = {}
    for b in buildings:
        for photo in b.get("refs",[]):
            lookup.setdefault(photo,[]).append(str(b["id"]))
    order = data(Path("../_v08/order84.json"))
    with (SOURCES/"katalog.csv").open(encoding="utf-8-sig",newline="") as f:
        rows = {r["ID"]:r for r in csv.DictReader(f,delimiter=";")}
    assert len(rows)==len(order)==421
    table(LOCAL/"reference.csv",
      ["Zdroj","Pozice","Úsek","Ulice nebo okolí","Místo","Jistota úseku","RÚIAN ID z této iterace","Role","Soubor"],
      ([rows[id]["zdroj"],rows[id]["MP4"],section,rows[id]["ulice a okolí"],rows[id]["lokalita"],
        rows[id]["jistota úseku"],", ".join(lookup.get(i,[])),"Ověření uliční strany" if i in lookup else "Kontext úseku",
        (SOURCES/"foto"/(id+".webp")).as_posix()]
       for i,(section,id) in enumerate(order)))

def package():
    content = GAME.read_bytes()
    assert "Strančice Online V0.9.2".encode() in content and b"surveyedRoofs" in content
    (DOCS/"SHA256.txt").write_text(hashlib.sha256(content).hexdigest()+"  "+GAME.name+"\n","utf8")
    output = Path("..")/GAME.name
    shutil.copyfile(GAME,output)
    zipname = output.with_suffix(".zip")
    prohibited = (b"STRANCICE_VIDEO_REFERENCE",b".webp",b".MP4",b"window.referenceView=")
    assert not any(token in content for token in prohibited)
    with zipfile.ZipFile(zipname,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
        z.write(output,output.name)
        for f in sorted(DOCS.rglob("*")):
            if not f.is_file():
                continue
            assert f.suffix in {".md",".csv",".jpg",".txt",".html"},f
            blob = f.read_bytes()
            if f.suffix==".jpg":
                assert blob==(REVIEW/"qa092"/VARIANTS[f.parent.name]/f.name).read_bytes()
            else:
                assert not any(t in blob for t in prohibited),f
            z.write(f,"Kontrola/"+f.relative_to(DOCS).as_posix())
    with zipfile.ZipFile(zipname) as z:
        assert z.testzip() is None and hashlib.sha256(z.read(output.name)).digest()==hashlib.sha256(content).digest()
        print(output,output.stat().st_size,zipname,zipname.stat().st_size,len(z.namelist()))

def publish():
    for src,dst in [("validator092-final.txt","geometrie.txt"),("profiles092.txt","profily.txt"),
                    ("browser092.txt","hrani.txt"),("train092.txt","vlak.txt"),
                    ("rides092.txt","jizdy.txt"),("perf092.txt","vykon.txt")]:
        p = REVIEW/src
        content = p.read_text("utf8")
        assert content.strip(),p
        (DOCS/dst).write_text(content.strip()+"\n","utf8")
    browser = (DOCS/"hrani.txt").read_text("utf8")
    assert all(mark in browser for mark in ("PASS []","Round 2 73","Lift 4","navrat-zapad","navrat-vychod"))
    profiles = (DOCS/"profily.txt").read_text("utf8")
    assert all(f'"profile":{p}' in profiles for p in range(5)) and "PASS" in profiles
    rides = (DOCS/"jizdy.txt").read_text("utf8").splitlines()
    assert len(rides)==22 and all(s.endswith("OK OK") for s in rides)
    for source,destination in [("perf092-resolution.txt","rozliseni.txt"),
                               ("perf092-hrdinu.txt","vykon-hrdinu.txt")]:
        trial = REVIEW/source
        if trial.is_file() and trial.stat().st_size:
            (DOCS/destination).write_text(trial.read_text("utf8"),"utf8")
    fps = (REVIEW/"perf092.txt").read_text("utf8").splitlines()
    measured = {(version,site):json.loads(blob) for version,site,blob in
                (line.split(" ",2) for line in fps if line.startswith(("V091 ","V092 ")) and "{" in line)}
    matrix = []
    for site in ("0","11","26","32","35","27"):
        a,b = (measured[v,site] for v in ("V091","V092"))
        assert a["profile"]==b["profile"]==2
        assert (a["width"],a["height"])==(b["width"],b["height"])==(1152,648)
        assert a["pending"]==b["pending"]==a["gl"]==b["gl"]==0
        matrix.append([site,a["hz"],b["hz"],a["p95ms"],b["p95ms"],a["cpuMs"],b["cpuMs"],a["draws"],b["draws"]])
    table(DOCS/"fps.csv",
          ["Místo","V091 FPS","V092 FPS","V091 P95 [ms]","V092 P95 [ms]",
           "V091 CPU [ms]","V092 CPU [ms]","V091 volání vykreslení","V092 volání vykreslení"],matrix)
    candidate = data(REVIEW/"integrity092-final.json")
    base = data(REVIEW/"integrity091.json")
    kinds = lambda q:{(r["id"],r["type"]) for r in q["findings"]}
    added = kinds(candidate)-kinds(base)
    assert not added,added
    assert all(not q["train_clusters"] for q in candidate["summary"].values())
    assert all(q["walkable"] for q in candidate["doors"])
    rows = (("V0.9.1",Counter(r["type"] for r in base["findings"])),
            ("V0.9.2",Counter(r["type"] for r in candidate["findings"])))
    print("Findings",list(rows))

if __name__=="__main__":
    DOCS.mkdir(exist_ok=True,parents=True)
    models = data(HERE/"buildings.json")
    make_map(models,data(HERE/"access.json"))
    register(models)
    gallery()
    if "--local" in sys.argv:
        gallery(local=True)
        private_index(models)
    if "--release" in sys.argv:
        publish()
        package()
