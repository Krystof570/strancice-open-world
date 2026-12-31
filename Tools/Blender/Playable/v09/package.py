"""Build the public review and write the offline release outside the Git tree."""
from pathlib import Path
import hashlib
import json
import shutil
import sys
import zipfile

HERE = Path(__file__).resolve().parent
REVIEW = Path("Saved/Review")
DOCS = Path("docs/v09")
SOURCE = REVIEW / "Strancice_V09_RC.html"
ATMOSPHERE = {
    "estate-wet": "K Pískovně · mokré povrchy",
    "school-night": "Mateřská škola · večer",
    "bend-rain": "Ke Školce · déšť",
    "estate-ultra": "K Pískovně · Ultra",
}

def gallery(local=False):
    views = json.loads((HERE / "views.json").read_text("utf8"))
    data = [(key, details["title"], details["references"]) for key, details in views.items()]
    data += [(key,title,[]) for key,title in ATMOSPHERE.items()]
    folder = Path("../V09_KONTROLA") if local else DOCS
    folder.mkdir(parents=True,exist_ok=True)
    order = json.loads(Path("../_v08/order84.json").read_text("utf8")) if local else None
    entries = []
    for key, title, references in data:
        entry = {"title":title}
        for ver in ("prior","rc"):
            source = REVIEW / "qa09" / ver / f"{key}.jpg"
            assert source.stat().st_size>10000, source
            if local:
                entry[ver] = "../hra08/" + source.as_posix()
            else:
                dest = folder / ver / source.name
                dest.parent.mkdir(exist_ok=True)
                shutil.copyfile(source,dest)
                entry[ver] = dest.relative_to(folder).as_posix()
        if local and references:
            entry["refs"] = []
            for n in references:
                section,name = order[n]
                image = f"../STRANCICE_VIDEO_REFERENCE_V08_PLUS/foto/{name}.webp"
                assert (folder / image).is_file()
                entry["refs"].append([section,image])
        entries.append(entry)
    html = (HERE / "compare.html").read_text("utf8")
    (folder / "index.html").write_text(html.replace("/*DATA*/",json.dumps(entries,ensure_ascii=False)),"utf8")
    print(folder,len(entries),sum(len(q.get("refs",[])) for q in entries))

def release():
    game = SOURCE.read_bytes()
    assert b"Stran\xc4\x8dice Online V0.9 RC" in game
    for private in (b"STRANCICE_VIDEO_REFERENCE",b"referenceView=",b"window.atDoor="):
        assert private not in game
    (DOCS / "SHA256.txt").write_text(hashlib.sha256(game).hexdigest()+"  "+SOURCE.name+"\n","utf8")
    standalone = Path("..") / SOURCE.name
    shutil.copyfile(SOURCE,standalone)
    target = Path("../Strancice_V09_RC.zip")
    with zipfile.ZipFile(target,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
        z.write(SOURCE,SOURCE.name)
        for p in sorted(DOCS.rglob("*")):
            if not p.is_file():
                continue
            assert p.suffix in (".md",".csv",".jpg",".txt",".html"),p
            content = p.read_bytes()
            if p.suffix == ".jpg":
                assert content == (REVIEW/"qa09"/p.parent.name/p.name).read_bytes()
            else:
                assert not any(b in content for b in (b".MP4",b".webp",b"STRANCICE_VIDEO_REFERENCE")),p
            z.write(p,"Kontrola/"+p.relative_to(DOCS).as_posix())
    with zipfile.ZipFile(target) as z:
        assert z.testzip() is None
        assert hashlib.sha256(z.read(SOURCE.name)).digest()==hashlib.sha256(standalone.read_bytes()).digest()
    print(target,target.stat().st_size)

if __name__=="__main__":
    gallery()
    if "--local" in sys.argv:
        gallery(local=True)
    if "--release" in sys.argv:
        release()
