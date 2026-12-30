"""Layer V084A on the self-contained V083 game. No renderer changes."""
from pathlib import Path
import base64
import gzip
import json
import sys
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates

HERE = Path(__file__).parent
OUT = Path("Saved/Review")
ROW = [115265325, 108114988, 108117421, 107601869, 107603268, 115264612]
CUSTOM = ROW + [14546574, 121427234, 14546451]


def terrain(region):
    dem = np.frombuffer(gzip.decompress(base64.b64decode(region["raw"])),
                        "<u2").reshape(2, 1009, 1009).astype(float)
    # Road and ground share the same displacement. Preserve the longitudinal
    # profile at each projection along the actual polyline, including bends.
    grid = dem[0].copy()
    z, x = np.mgrid[1160:1310:2, 1040:1280:2]
    best = np.full(x.shape, np.inf)
    target = np.zeros_like(best)
    for (a, b), (c, d), name, *_ in region["lines"]:
        if name != "Březová" or b < 1100:
            continue
        u, v = c-a, d-b
        t = np.clip(((x-a)*u+(z-b)*v)/(u*u+v*v), 0, 1)
        X, Z = a+t*u, b+t*v
        dist = np.hypot(X-x, Z-z)
        near = dist < best
        projected = map_coordinates(grid, [Z*.5, X*.5], order=1)
        if a == 1086.07:
            projected = np.where(t == 0, projected - 512*.044*((x-a)*.888-(z-b)*.459), projected)
        target[near] = (projected-512*.015*dist)[near]
        best[near] = dist[near]
    def smooth(w):
        t = np.clip(w, 0, 1)
        return t*t*(3-2*t)
    # At the T junction Na Vráž climbs almost perpendicular to Březová.
    # Fade along the road axis (not world X), and use a longer runout
    # across the junction to avoid introducing a new ridge on Na Vráž.
    along = .888*(x-1086.07)-.459*(z-1249.18)
    across = .459*(x-1086.07)+.888*(z-1249.18)
    main = smooth((13-best)/8)*smooth(along/18)
    crossing = .64*np.exp(-((along/17)**2+(across/19)**2))
    crossing *= smooth((along+12)/12)*smooth((51-np.abs(across))/14)
    weight = (main+(1-main)*crossing)*smooth((1198-x)/23)
    dem[:, 580:655, 520:640] += weight*(target-grid[580:655, 520:640])
    # Isolated spikes away from structures. Do not flatten the wooded hillside.
    for a, b, radius in [(597,768,12),(1787,745,10),(1293,1225,11),
                         (1564,1418,12),(1541,858,9),(1527,1458,9)]:
        i, j = a//2, b//2
        patch = dem[:, j-12:j+13, i-12:i+13]
        Z, X = np.mgrid[-12:13,-12:13]*2
        patch += (gaussian_filter(patch[0], 3.2)-patch[0])*smooth(1-np.hypot(X,Z)/radius)
    assert dem.max() <= 65535 and dem.min() >= 0
    region["raw"] = base64.b64encode(gzip.compress(
        np.rint(dem).astype("<u2").tobytes(), 6, mtime=0)).decode()


def build(src, dest, stage=False, *, edition=None):
    s = src.read_text("utf8")
    def swap(a, b, count=1):
        nonlocal s
        if s.count(a) != count:
            raise ValueError(f"Different source version at {a[:55]}")
        s = s.replace(a,b)
    def replace_section(a, b, txt):
        nonlocal s
        i = s.index(a)
        s = s[:i]+txt+s[s.index(b,i):]
    start = s.index("const spec=")+len("const spec=")
    spec = json.JSONDecoder().raw_decode(s, start)
    data, end = spec
    region = data["region"]
    assert set(CUSTOM) <= {int(h[1]) for h in region["homes"]}
    data["arch84"] = dict(row=ROW, custom=CUSTOM)
    data["arch84"]["parking"] = json.loads((HERE/"parking.json").read_text("utf8"))
    extra = ''
    if edition:
        options = json.loads((edition/'architecture.json').read_text('utf8'))
        added = options['custom']
        assert set(added) <= {int(h[1]) for h in region["homes"]}
        data['arch84']['custom'] += added
        data['arch84']['materials'] = options['materials']
        fence = options['fence']
        x1,z1,x2,z2 = fence['bounds']
        def identified(row):
            x,z,*_ = row
            return row[-1]==fence['street'] and x1<x<x2 and z1<z<z2
        data['arch84']['fence09'] = [p for p in data['gardens'] if identified(p)]
        data['gardens'] = [p for p in data['gardens'] if not identified(p)]
        extra = (edition/'buildings.js').read_text('utf8')
    terrain(region)
    # The terraced homes face an open forecourt. Drop procedural gates only
    # on this side of the street, keeping the opposite parcels.
    def keep(panel):
        x,z,*_ = panel
        t = .817*(x-998.27)+.577*(z-1543.26)
        depth = -.577*(x-998.27)+.817*(z-1543.26)
        return not (panel[-1]=="K Pískovně" and -12<t<48 and 0<depth<14)
    def frontage(panel):
        x,z,*_ = panel
        return panel[-1]=="Průmyslová" and 585<x<620 and 560<z<601
    data["arch84"]["panels"] = list(filter(frontage, data["gardens"]))
    data["gardens"] = [p for p in data["gardens"] if keep(p) and not frontage(p)]
    s = s[:start]+json.dumps(data,ensure_ascii=False,separators=(',',':'))+s[end:]
    if not stage:
        s = s[:start].replace('0.8.3','0.8.4A')+s[start:]
    head = 'function house(m,[p,id,storeys,use],near){'
    swap(head, head+'\n if(spec.arch84.custom.includes(+id))return')
    swap('if(L<3.6)continue\n   const n=west?', 'if(L<3.6||(west&&i===4))continue\n   const n=west?')
    swap('[850.1,897.66],[867.82,897.9]', '[850.1,899.24],[867.82,899.63]')
    swap('frontage(m,748,981.5,-.677)','frontage(m,747.75,981.19,-.677)',2)
    # Move the four hoops, two of which intersected the station wall,
    # to the freestanding rack west of the bench.
    swap('const x=868.2+i*.8','const x=855.7+i*.8')
    # East railing crosses the OSM footpath at Z 573.22. Split both the
    # visible guard and its OBB on the same stationing interval.
    swap("const a=571.38+j*54.93/20,b=a+54.93/20","let a=571.38+j*54.93/20,b=a+54.93/20")
    swap("const w=s<0?-4.79:3.36", "if(s>0&&j===0)continue\n   if(s>0&&j===1)a=574.48\n   const w=s<0?-4.79:3.36")
    swap(".02075,.999785,1.41,.138",".02075,.999785,(b-a)/2+.035,.138")
    # Retain openings from the inferred fence layout. Rebuild only the
    # panels between them and omit the duplicated railing at the park.
    replace_section(' railings(m,[952.87,714.82]', ' for(const [a,b,h] of [[918,768', '')
    replace_section(' railings(m,[818,990.1]', ' ribbon(m,[813.4,988.79]', '')
    # Replace the gated line with surveyed alignment, retaining play equipment.
    replace_section(' for(let j=-5;j<=6;j++){\n  const t=2.75*j', ' paint(0,-3.96', '')
    replace_section('district(918,904,35,m=>{', 'district(1966,1258', '')
    hook = 'const train=await (async function(unit,line){'
    architecture = (HERE/'architecture.js').read_text('utf8')
    insertion = ' for(const {center,draws} of batches.values())'
    assert architecture.count(insertion)==1
    architecture = architecture.replace(insertion,extra+'\n'+insertion)
    swap(hook,architecture+'\n'+hook)
    dest.write_text(s,'utf8')
    print(dest, dest.stat().st_size)


if __name__ == '__main__':
    build(Path(sys.argv[1]) if len(sys.argv)>1 else OUT/'Strancice_V083.html',
          Path(sys.argv[2]) if len(sys.argv)>2 else OUT/'Strancice_V084A.html')
