"""One self-contained file covering both revisions with per-view dates."""
from pathlib import Path
import sys
from school_views import SHOTS
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Centre'))
from gallery import ROOT,template,validate,build,SHOTS as CENTRE
centre=validate(CENTRE,'Centre')
school=validate(SHOTS,'School')
assert len(centre)==8 and len(school)==6
markup=template.replace('STRANČICE · CENTRUM','STRANČICE · V0.7.5').replace('15. 12. 2026','18. 12. 2026')
markup=markup.replace('const [name,note,past,now]=frames[index];',"""const [name,note,past,now]=frames[index];
 const [beforeTag,afterTag]=document.querySelectorAll('figcaption');
 beforeTag.textContent=(index<8?'14. 12.':'15. 12.')+' · Před';
 afterTag.textContent=(index<8?'15. 12.':'18. 12.')+' · Po';""")
markup=markup.replace('Obrazové reference Palickap, Wikimedia Commons (CC BY 4.0).','Obrazové reference centra od Palickapa, Wikimedia Commons (CC BY 4.0). U školy jsou výšky a část vybavení odhadnuté.')
build(ROOT/'Saved/Review/Strancice_14_pohledu.html',centre+school,markup)
