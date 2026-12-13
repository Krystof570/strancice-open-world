"""Generate original tileable photometric approximations for outdoor PBR surfaces."""
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

OUT=Path(__file__).resolve().parents[3]/"Assets/Source/RealisticWorld/Materials"
N=768
Y,X=np.mgrid[0:N,0:N]/N


def signal(rng,scale):
    a=gaussian_filter(rng.normal(size=(N,N)),scale,mode="wrap")
    return a/max(a.std(),1e-8)


def write(name,data):
    pix=np.uint8(np.clip(data,0,1)*255+.5)
    Image.fromarray(pix).save(OUT/name,optimize=True)


def main():
    OUT.mkdir(exist_ok=True,parents=True)
    rng=np.random.default_rng(763923)
    grain=rng.normal(size=(N,N))
    fine=signal(rng,.59)
    soft=signal(rng,3.)
    patches=signal(rng,21.)
    aggregates=np.clip(fine-1.09,0,2.)
    warp=.012*signal(rng,26)
    masonry_x=np.mod(X*8+.5*(np.floor(Y*7)%2),1)
    masonry_y=np.mod(Y*7,1)
    blocks=np.clip(np.minimum(np.minimum(masonry_x,1-masonry_x),np.minimum(masonry_y,1-masonry_y))*57,0,1)
    roofrows=np.mod(Y*12+warp,1)
    channels=np.cos(2*np.pi*(X*10+.04*soft))**6
    wash=np.maximum(-.6,.33*patches+.14*soft)
    seams=(abs(np.sin(np.pi*(4.0*X+warp)))<.03)&(patches>.37)
    surfaces={
        "Asphalt":((.257,.259,.257),.87,.038*fine+.023*soft+.017*patches+.044*aggregates-.036*seams,
                   .012*soft+.048*aggregates-.018*seams,3.8),
        "Sidewalk":((.635,.613,.551),.87,.060*blocks+.012*patches+.020*fine,.012*fine+.13*blocks,2.4),
        "Plaster":((.968,.951,.917),.82,.017*fine+.014*soft+.017*wash,.022*fine+.009*soft,3.8),
        "RoofCeramic":((.886,.781,.692),.74,.048*soft+.062*channels-.053*(roofrows<.075),
                       .019*fine+.083*channels-.115*(roofrows<.075),3.6),
        "RoofMetal":((.905,.921,.933),.52,.021*fine+.030*patches+.039*(masonry_x<.055),
                     .013*fine+.088*(masonry_x<.055),4.4),
        "RailGravel":((.523,.500,.444),.89,.038*fine+.068*soft+.040*patches+.044*aggregates,
                     .041*fine+.084*soft+.053*aggregates,3.3),
        "Grass":((.590,.643,.458),.92,.025*grain+.028*soft+.041*patches,.015*fine+.019*soft,4.0),
    }
    meta={}
    for name,(color,rough,value,h,tile) in surfaces.items():
        rgb=np.asarray(color)[None,None,:]+value[...,None]
        du=(np.roll(h,-1,1)-np.roll(h,1,1))
        dv=(np.roll(h,-1,0)-np.roll(h,1,0))
        normals=np.stack((-du,dv,np.ones(h.shape)),axis=-1)
        normals/=np.linalg.norm(normals,axis=-1,keepdims=True)
        for label,array in (("Color",rgb),("Roughness",rough+value*.21),("NormalGL",.5+.5*normals)):
            write(f"{name}_{label}.png",array)
        meta[name]={"meters_per_tile":tile,"size_px":N,"normal":"OpenGL +Y","source":"original procedural artwork"}
    (OUT/"surfaces.json").write_text(json.dumps(meta,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    main()
