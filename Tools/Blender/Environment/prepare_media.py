"""Install new CC0 PBR maps and curated PCM24 environmental audio."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import io
import json
from pathlib import Path
import re
import subprocess
from urllib.request import Request, urlopen
from urllib.parse import unquote

import numpy as np
from PIL import Image

ROOT=Path(__file__).resolve().parents[3]
TEXTURES={
    "DepotAsphalt":("asphalt_02",3.0),
    "WornConcrete":("concrete_floor_worn_001",2.0),
    "TrackGravel":("gravel_floor",2.0),
    "TreeBark":("bark_brown_02",1.0),
}
AUDIO=[
    ("Forest_Rain_Birds","larspriebe","629003","2022-04","Germany, forest","ambience",2,22.,18.),
    ("Forest_Wind_Birdsong","ZHR%C3%98","753418","2024-09 publication","Eupen, Belgium","ambience",2,1.3,17.),
    ("Vehicle_Wet_Pass","RoxanneFelsner","837114","2025-12 publication","Tampere, Finland","pass-by",2,0.,5.35),
    ("Rail_Train_Pass","migweis","713387","2023-11-20","Tampere, Finland","pass-by",1,0.,5.25),
    ("Distant_Road_Cologne","Pfannkuchn","384476","2017-03 publication","Cologne, Germany","ambience",2,15.,18.),
    ("Car_Door_Open_Close","mincedbeats","630562","2022-04 publication","not stated; Porsche 911","door sequence",1,0.,11.65),
    ("Grass_Footsteps","nincamindza07","849568","2026-04 publication","not stated","grass foley",1,0.,4.90),
    ("Concrete_Footsteps","JamGrif","554380","2021-01 publication","not stated","concrete paving foley",1,0.,13.30),
]
RATE=48000


def request(url):
    with urlopen(Request(url,headers={"User-Agent":"StranciceOpenWorld/1.0 visual asset preparation"}),timeout=55) as r:
        return r.read()


def cached(path, url):
    if not path.exists():
        path.write_bytes(request(url))
    return path.read_bytes()


def materials(directory, output, asset_list):
    output.mkdir(parents=True,exist_ok=True)
    records={}
    def one(spec):
        name,(slug,estimated)=spec
        file_url=f"https://api.polyhaven.com/files/{slug}"
        catalog=json.loads(cached(directory/(slug+".json"),file_url))
        info=asset_list.get(slug,{})
        author=list(info.get("authors",{}))
        channels={}
        for semantic,key in [("Color","Diffuse"),("Roughness","Rough"),("NormalGL","nor_gl")]:
            url=catalog[key]["2k"]["jpg"]["url"]
            data=cached(directory/f"{slug}_{semantic}.jpg",url)
            im=Image.open(io.BytesIO(data))
            if im.size!=(2048,2048):
                raise ValueError(f"{slug}/{key}: source size {im.size}")
            if semantic=="Color":
                im=im.convert("RGB").quantize(colors=256,dither=Image.Dither.NONE)
            elif semantic=="Roughness":
                im=im.convert("L")
            else:
                im=Image.fromarray(np.asarray(im.convert("RGB")) & 254,"RGB")
            dest=output/f"{name}_{semantic}.png"
            im.save(dest,compress_level=7,optimize=True)
            channels[semantic]={"file":dest.name,"source_url":url,"source_sha256":sha256(data).hexdigest(),
                                "space":"sRGB" if semantic=="Color" else "linear"}
        dims=info.get("dimensions")
        metres=[i/1000 for i in dims] if dims and len(dims)==2 else [estimated,estimated]
        return name,{"publisher":"Poly Haven","authors":author,"source_id":slug,
                     "url":f"https://polyhaven.com/a/{slug}","license":"CC0-1.0",
                     "rights":"https://polyhaven.com/license","asset_version":info.get("files_hash"),
                     "meters_per_repeat":metres,"resolution_px":[2048,2048],
                     "processed":"2K source JPG to game PNG; color palette and normal low-bit adjustment",
                     "retrieved":"2026-12-11","channels":channels}
    with ThreadPoolExecutor(max_workers=4) as executor:
        for name,value in executor.map(one,TEXTURES.items()):
            records[name]=value
    (output/"materials.json").write_text(json.dumps(records,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")


def sound_clip(spec,cache,out):
    name,author,id,date,loc,role,chs,start,duration=spec
    page=f"https://freesound.org/people/{author}/sounds/{id}/"
    html=cached(cache/f"{id}.html",page).decode("utf-8")
    if "creative commons 0" not in html.lower() or "creativecommons.org/publicdomain/zero/1.0" not in html.lower():
        raise ValueError(f"License needs review for {page}")
    matches=list(dict.fromkeys(re.findall(r"https://(?:cdn\.)?freesound\.org/(?:data/)?previews/[^\s\"<>]+-hq\.(?:mp3|ogg)",html)))
    if not matches:
        raise ValueError(f"No public HQ source found: {page}")
    link=matches[0]
    raw=cached(cache/f"{id}.{link.rsplit('.',1)[1]}",link)
    inp=cache/f"{id}.{link.rsplit('.',1)[1]}"
    start=str(start)
    extra=1.28 if role=="ambience" else 0
    decoded=subprocess.check_output(["ffmpeg","-v","error","-ss",start,"-i",str(inp),"-t",str(duration+extra),
                                   "-af","highpass=f=45","-ar",str(RATE),"-ac",str(chs),"-f","f32le","-"])
    data=np.frombuffer(decoded,dtype="<f4").reshape(-1,chs).copy()
    if extra:
        n=int(extra*RATE);span=int(duration*RATE)
        if len(data)<span+n:
            raise ValueError(f"Short source: {name}")
        theta=np.linspace(0,np.pi/2,n,dtype=np.float32)[:,None]
        mix=data[span:span+n]*np.cos(theta)+data[:n]*np.sin(theta)
        data=np.concatenate((data[n:span],mix))
        change=np.abs(np.diff(data[:5000],axis=0)).max(axis=1)
        data=np.roll(data,-(int(np.argmin(change))+1),axis=0)
    else:
        n=int(.095*RATE)
        data[:n]*=np.linspace(0,1,n)[:,None]
        data[-n:]*=np.linspace(1,0,n)[:,None]
    data*=min(12.,.67/max(.00003,float(np.max(np.abs(data)))))
    file=out/f"{name}.wav"
    subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(RATE),"-ac",str(chs),"-i","-",
                    "-c:a","pcm_s24le",str(file)],input=data.astype("<f4").tobytes(),check=True)
    return {"file":file.name,"author":unquote(author),"page":page,"source_id":id,"recording_or_publication_date":date,
            "actual_location":loc,"source_url":link,"source_sha256":sha256(raw).hexdigest(),"license":"CC0-1.0",
            "source_format":"public HQ compressed listening copy","channels":chs,"hertz":RATE,"bits":24,
            "seconds":len(data)/RATE,"loop":bool(extra),"use":role,"peak":float(np.abs(data).max()),
            "boundary_jump":float(np.abs(data[0]-data[-1]).max())}


def sounds(cache,out):
    out.mkdir(parents=True,exist_ok=True)
    records=[]
    with ThreadPoolExecutor(max_workers=4) as pool:
        results=[pool.submit(sound_clip,spec,cache,out) for spec in AUDIO]
        for spec,future in zip(AUDIO,results):
            try:
                records.append(future.result())
            except Exception as e:
                print(f"Skipped {spec[0]}: {e}")
    if not records:
        raise RuntimeError("No licensed recording could be downloaded")
    (out/"audio.json").write_text(json.dumps(records,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache",type=Path,required=True)
    p.add_argument("--output",type=Path,default=ROOT/"Assets/Source/Environment")
    p.add_argument("--only",choices=("material","audio","all"),default="all")
    args=p.parse_args()
    args.cache.mkdir(parents=True,exist_ok=True)
    if args.only in {"material","all"}:
        index=json.loads(cached(args.cache/"poly_assets.json","https://api.polyhaven.com/assets?t=textures"))
        materials(args.cache,args.output/"Materials",index)
    if args.only in {"audio","all"}:
        sounds(args.cache,args.output/"Audio")
