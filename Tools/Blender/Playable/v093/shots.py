"""Reproducible comparison with identical cameras. No external images."""
import sys,json
from pathlib import Path
here=Path(__file__).parent
sys.path.insert(0,str(here.parent/'v085'))
from capture import run
public=json.loads((here.parent/'v091-public/views.json').read_text())
views={
 'partyzanska':('Partyzánská · zahrady',[1081,1062,1092,1031,.079,0]),
 'garaz':('Partyzánská · garáž',[1118,1057,1107,1067,.023,0]),
 'dvojdum':('Ke Skále · dvojdům',[1118,1118,1122,1134,.19,0]),
 'blok':('Krátká a Partyzánská',[1096,1083,1099,1048,-.81,43]),
 'prujezd':('Ke Školce · po dešti',[1402,961.02,1385,946,.10,0],[3,15.2,'wet']),
 'nastup':('Nástupiště · S9',[946,874,955,879,-.095,0]),
 'vecer':('Nádraží · večerní provoz',[894,900,908,886,-.14,1],[3,20.7,'wet']),
 'silnice':('Povrch u náměstí',[917.4,937.2,917.7,947,-.38,0],[3,14.4,'clear']),
 'obchod':('Obchodní areál · vjezd',[329,1201,349,1214,.04,0]),
}
for key in ['shop','forecourt','southlift','ms','crossing']:
 views[key]=(public[key]['title'],public[key]['camera'])
if __name__=='__main__':
    ver=sys.argv[1]
    work=Path('docs/v093')/('pred' if ver=='092' else 'po')
    active={k:(r[1],r[2] if len(r)>2 else [2,14.4,'clear']) for k,r in views.items() if not sys.argv[2:] or k in sys.argv[2:]}
    run(Path('Saved/Review/Strancice_V'+ver+'.html'),work,active,960,544)
