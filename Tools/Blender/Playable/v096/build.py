"""Build the V096 development version over the tested standalone V095."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
REVIEW = Path("Saved/Review")


def build(page):
    def replace(old, new):
        nonlocal page
        if page.count(old) != 1:
            raise ValueError(f"V095 compatibility check failed at {old[:85]}")
        page = page.replace(old, new, 1)

    replace("let busMesh\nfunction drawBus(span){",
            (HERE/"signals.js").read_text("utf8")+"\nlet busMesh\nfunction drawBus(span){"
            "\n const m=builder()\n let drawn=false")
    replace(" const m=builder(),yaw=r.y-Math.PI/2,y=height(r.x,r.s),grade=road.slope(r);",
            " drawn=true\n const yaw=r.y-Math.PI/2,y=height(r.x,r.s),grade=road.slope(r);")
    replace(" for(const f of [-1,1])part(4.55,f*.87,.82,.08,.18,.39,0xffedb5)"
            "\n busMesh=m.upload(busMesh);display(busMesh)\n }",
            " for(const f of [-1,1]){\n"
            "  part(4.55,f*.87,.82,.08,.18,.39,0xffedb5,37)\n"
            "  part(-4.522,f*.912,.83,.035,.16,.29,0x972d2d,38)\n"
            " }\n lampBoxes(signals.get(r)??noSignals,sim,true,part)\n }\n"
            " if(drawn){busMesh=m.upload(busMesh);display(busMesh)}")
    replace(" const crowd=activeWalkers().map(pedestrian).concat(localWalk).filter(visible)",
            " drawCarSignals(vehicles)\n const crowd=activeWalkers().map(pedestrian).concat(localWalk).filter(visible)")
    replace(" color+=pools*(1.-day)+emit;", """ if(kind==62.)emit=vec3(1.05,.029,.012);
 if(kind==63.)emit=vec3(1.06,.40,.021);
 if(kind==64.)emit=vec3(.69,.73,.77);
 color+=pools*(1.-day)+emit;""")
    replace(" if(!drivingNow&&(cars.some", " updateRoadSignals(dt,a)\n if(!drivingNow&&(cars.some")
    replace("        if(e.code==='KeyC'&&drivingNow&&!e.repeat)",
            """        const switchSignal={KeyU:-1,KeyI:1,KeyB:2}[e.code]
        if(switchSignal&&drivingNow&&!e.repeat){showSignal(switchSignal);return}
        if(e.code==='KeyC'&&drivingNow&&!e.repeat)""")
    replace("+' km/h':flight?", "+' km/h'+(['','   ▶','   ◀ ▶'][playerSignal]??'   ◀'):flight?")
    replace("Mezerník   Ruční brzda   ·   Myš   Rozhlédnutí",
            "Mezerník   Ruční brzda   ·   U/I   Směrovky   ·   B   Výstražná světla   ·   Myš   Rozhlédnutí")
    replace("Strančice Online V0.9.5</title>", "Strančice Online V0.9.6 DEV</title>")
    replace("Strančice • V0.9.5</h1>", "Strančice • V0.9.6 DEV</h1>")
    replace("STRANČICE   /   0.9.5</small>", "STRANČICE   /   0.9.6 DEV</small>")
    return page


if __name__ == "__main__":
    source = (REVIEW/"Strancice_V095.html").read_text("utf8")
    output = REVIEW/"Strancice_V096.html"
    output.write_text(build(source),"utf8")
    print(output,output.stat().st_size)
