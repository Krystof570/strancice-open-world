"""Make a portable before/after viewer from two capture.py directories."""
from pathlib import Path
import base64,json,sys
from capture import views

notes="""most|Most v Rudé armády|Místo sjezdu do zářezu samostatná mostovka nad tratí, boční římsy a zábradlí.
rez|Zářez západně od obce|Kolejnice zůstávají na terénu pod mostem. Tvar nosné konstrukce a barevnost jsou odhadnuté.
revolucni|Revoluční k náměstí|Odstranění odstaveného vozidla z osy silnice. Směrem do náměstí je otevřený průjezd.
jednotka|Čelo patrové jednotky|Nová kabina, čelní světla, červené dveře a dvě podlaží. Vlastní statická aproximace řady 471.
souprava|Tři vozy u nástupiště|Sestava 471 + 071 + 971 v jedné ose. Původní krátký vůz se už pod ní nevykresluje.
vlak|Z nástupiště|Bok jednotky, převýšené dveře a pruh pod okny. Vpravo je dobře vidět odstup od hrany.
koleje|Krytá nástupiště|Souprava pod trolejí, štěrk a podélné žlaby. Stávající most a zastřešení zůstaly zachované.
zapad|Západní křídlo stanice|Podklad OSM a ortofoto. Půdorys měří přibližně 17,36 × 10,12 m. Výška římsy a členění oken jsou odhady.
stanice|Přednádraží|Nová budova uzavírá západní průhled. Před ní přibyl chodník, stojany, osvětlení a lavička.
strecha|Střechy obchodu|Hnědé šikmé střechy se napojují na světlé západní křídlo. Z tohoto pohledu je vidět i přechod přes Zahradní.
obchod|Rudé armády 85|Přístřešek, parapet a členění výlohy. Z úrovně očí skrývá část valeb horní hrana fasády.
stity|Štíty nad náměstím|Hlavní hřeben sleduje uliční hranu. V rohu se napojuje druhé křídlo, do náměstí vybíhají příčné štíty.
valby|Náměstí od severu|Dvě různě orientované hmoty na každém z domů. Tvary vycházejí z obrysů registru a interpretace ortofota.
namesti|Podloubí|Tři pole původní arkády se zvýrazněnou obrubou. Srovnávací pohled z úrovně chodce.
naves|Náves Četníka J. Bojase|Větší koruny a skupiny nižších keřů na místě geometrické řady. Lavička a lampa jsou návrhové.
sad|Ostrov zeleně|Pohled shora ukazuje nový okraj, průchozí světlý pás a rozmístění stromů mezi větvemi komunikace.
prejezd|Hrdinů u závor|Oba stojany stojí vně asfaltu i chodníku. Stopčára patří do příslušného směru. Panely mezi kolejnicemi jsou součástí 3D scény.
voda|Dolejšák|Rovina hladiny, upravený podklad, štěrkový okraj a břehová vegetace. Absolutní výška hladiny je odhad.
sever|Severní okraj jádra|K10. Obnova chybějících výšek a odstranění druhé, oříznuté části domu.
hrana|Aloise Nováka|K11. Rozdíl je patrný hlavně v měření při průchodu přes hranici rastru.
prumyslova|Průmyslová|Kontrolní pohled podél chodníku a přes zpomalovací polštáře. Profil silnice se mění jemně.
sidle|Na Sídlišti|Porovnejte průjezdný pruh mezi ploty. Prostorová kontrola vynechala kolidující díly.
vyhlidka|Na Vyhlídce|Pojmenování navazující větve aktivovalo odpovídající typ zástavby u silnice. Poloha bran je typová.
domy|Obytná ulice|Generátor vybírá delší stěnu směrem do ulice. Rytmus oken, svody a parapety jsou odhady.
skolka|Ke Školce|Kontrola specializované fasády a okolí. Skutečné rozmístění všech otvorů zůstává bez přímého ověření.
rev|Revoluční|Kontrolní pohled na chodník a přechod z V0.8.1. Sledujte napojení povrchů a změnu osvětlení.
lavka|Uvnitř lávky|Regresní záběr krytého průchodu. Stávající konstrukce a výšková vrstva lávky zůstávají zachované.
park|Severní předpolí|Regresní záběr od autobusových zastávek. Přesná poloha přístřešků a stojanů zůstává k ověření."""
def make(before,after,dest):
    rows=[]
    for line in notes.splitlines():
        key,title,note=line.split('|')
        images=['data:image/jpeg;base64,'+base64.b64encode((src/(key+'.jpg')).read_bytes()).decode() for src in [before,after]]
        rows.append([key,title,note,views[key],*images])
    assert {r[0] for r in rows}==set(views)
    html=Path(__file__).with_name('gallery.html').read_text('utf8')
    dest.write_text(html.replace('/*DATA*/',json.dumps(rows,ensure_ascii=False)),'utf8')
if __name__=='__main__':make(*map(Path,sys.argv[1:]))
