"""Matching eye-level and elevated shots, same lens in each version."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'v085'))
from capture import run
views={
 'partyzanska':[1081,1062,1092,1031,.079,0],
 'garaz':[1118,1057,1107,1067,.023,0],
 'kratka':[1086,1119,1069,1101,.12,0],
 'dvojdum':[1118,1118,1122,1134,.19,0],
 'brezova':[1111,1225,1098,1211,.092,0],
 'blok':[1096,1083,1099,1048,-.81,43],
}
ver=sys.argv[1]
folder=Path(sys.argv[2])
run(Path('Saved/Review/Strancice_V'+ver+'.html'),folder,{k:(v,[2,14.4,'clear']) for k,v in views.items() if not sys.argv[3:] or k in sys.argv[3:]},960,544)
