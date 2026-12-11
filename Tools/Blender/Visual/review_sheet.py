"""Lay out unmodified Blender renders as a compact contact sheet."""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ITEMS=(
    ("Station_Street","Nádraží od ulice"),
    ("Station_Platform","Nádraží od kolejí"),
    ("Sokolovna","Sokolovna"),
    ("Obecni_Dum","Obecní dům"),
    ("Skola","Škola Emila Kolbena"),
    ("Namesti_Vychod","Náměstí"),
    ("Lipa_16","Lípa 1.6"),
    ("Broadleaf_Tall","Listnatý strom"),
    ("Mobiliar","Mobiliář"),
)


def make(renders,destination):
    ink="#192723"
    canvas=Image.new("RGB",(1760,1440),"#eeeee8")
    d=ImageDraw.Draw(canvas)
    base="/usr/share/fonts/truetype/dejavu/"
    title=ImageFont.truetype(base+"DejaVuSans-Bold.ttf",54)
    body=ImageFont.truetype(base+"DejaVuSans.ttf",24)
    label=ImageFont.truetype(base+"DejaVuSans-Bold.ttf",23)
    d.text((43,27),"Strančice Open World",fill=ink,font=title)
    d.text((46,96),"Náhled 3D podkladů z Blenderu",fill=ink,font=body)
    w,h=540,373
    for i,(name,text) in enumerate(ITEMS):
        x=45+(i%3)*565
        y=146+(i//3)*427
        with Image.open(renders/f"{name}.jpg") as frame:
            img=frame.resize((w,h),Image.Resampling.LANCZOS)
            canvas.paste(img,(x,y))
        d.text((x+1,y+h+9),text,fill=ink,font=label)
    destination.parent.mkdir(parents=True,exist_ok=True)
    canvas.save(destination,quality=91,optimize=True)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--renders",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    make(a.renders,a.output)
