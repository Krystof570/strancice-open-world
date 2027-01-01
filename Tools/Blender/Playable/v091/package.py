"""Publish game-only comparisons and package the tested offline build."""
from pathlib import Path
import hashlib
import json
import shutil
import sys
import zipfile

HERE=Path(__file__).resolve().parent
REVIEW=Path("Saved/Review")
DOCS=Path("docs/v091")
GAME=REVIEW/"Strancice_V091.html"
VERSIONS={"prior":"V09_RC","rc":"V091"}
EXTRA={"zebra-wet":"Náměstí · dlažba za mokra",
       "southlift-night":"Přednádraží · noční osvětlení"}

def gallery(local=False):
    views=json.loads((HERE/"views.json").read_text("utf8"))
    views.update({k:{"title":v,"references":[]} for k,v in EXTRA.items()})
    dest=Path("../V091_KONTROLA") if local else DOCS
    dest.mkdir(exist_ok=True,parents=True)
    order=json.loads(Path("../_v08/order84.json").read_text("utf8")) if local else []
    if local:
        assert len(order)==421
    items=[]
    for key,view in views.items():
        item={"title":view["title"]}
        for state,version in VERSIONS.items():
            src=REVIEW/"qa091"/version/(key+".jpg")
            assert src.stat().st_size>10000,src
            if local:
                item[state]="../hra08/"+src.as_posix()
            else:
                folder=dest/state
                folder.mkdir(exist_ok=True)
                shutil.copyfile(src,folder/src.name)
                item[state]=state+"/"+src.name
        if local and view["references"]:
            item["refs"]=[]
            for n in view["references"]:
                section,name=order[n]
                image=f"../STRANCICE_VIDEO_REFERENCE_V08_PLUS/foto/{name}.webp"
                assert (dest/image).is_file()
                item["refs"].append([section,image])
        items.append(item)
    template=(HERE.parent/"v09/compare.html").read_text("utf8")
    page=template.replace("V0.9 RC","V0.9.1").replace("V0.8.4 · spojená verze","V0.9 RC")
    if not local:
        page=page.replace('<button id="game">','<a style="color:#add0bb" href="mapa.html">Mapa ploch</a><button id="game">')
    Path(dest/"index.html").write_text(page.replace("/*DATA*/",json.dumps(items,ensure_ascii=False)),"utf8")
    print(dest,len(items),sum(len(q.get("refs",[])) for q in items))

def release():
    game=GAME.read_bytes()
    assert "Strančice Online V0.9.1".encode() in game
    assert b"publicSurfaceY" in game and b"station-kiosk" in game
    for private in (b"STRANCICE_VIDEO_REFERENCE",b"referenceView=",b"window.atDoor="):
        assert private not in game
    (DOCS/"SHA256.txt").write_text(hashlib.sha256(game).hexdigest()+"  "+GAME.name+"\n","utf8")
    for p in ["README.md","mapa.html","index.html","kandidati.csv","profily.txt","provoz.txt"]:
        assert (DOCS/p).is_file(),p
    output=Path("..")/GAME.name
    shutil.copyfile(GAME,output)
    zipname=output.with_suffix(".zip")
    with zipfile.ZipFile(zipname,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
        z.write(output,output.name)
        for f in sorted(DOCS.rglob("*")):
            if not f.is_file():
                continue
            assert f.suffix in (".md",".csv",".jpg",".txt",".html"),f
            blob=f.read_bytes()
            if f.suffix==".jpg":
                assert blob==(REVIEW/"qa091"/VERSIONS[f.parent.name]/f.name).read_bytes()
            else:
                assert not any(v in blob for v in (b"STRANCICE_VIDEO_REFERENCE",b".webp",b".MP4")),f
            z.write(f,"Kontrola/"+f.relative_to(DOCS).as_posix())
    with zipfile.ZipFile(zipname) as z:
        assert z.testzip() is None and hashlib.sha256(z.read(output.name)).digest()==hashlib.sha256(game).digest()
        print(zipname,len(z.namelist()),zipname.stat().st_size)

if __name__=="__main__":
    gallery()
    if "--local" in sys.argv:
        gallery(local=True)
    if "--release" in sys.argv:
        release()
