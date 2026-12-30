"""Rebuild the V083 accuracy snapshot from its QA logs, local game and browser captures.
The Czech commentary and measurement summaries apply to this snapshot only.
Use a fresh output directory and update commentary for any new measurements.
"""
from pathlib import Path
import sys

import csv,shutil,json,html,zipfile,math,hashlib,statistics,collections,re
repo=Path(__file__).resolve().parents[4]
root=Path(sys.argv[1]).resolve()
tmp=Path(sys.argv[2]).resolve()
root.mkdir(parents=True,exist_ok=True)
data=repo/'Saved/Review'
src=repo/'Tools/Blender/Playable/v083'
public=repo/'docs/v083/accuracy'
out=root/'V083_KONTROLA'
public.mkdir(exist_ok=True)
out.mkdir(exist_ok=True)
def write(name,s): (out/name).write_text(s,'utf8')
def sheet(name,head,rows):
 with (out/name).open('w',newline='',encoding='utf-8-sig')as f:
  w=csv.writer(f,delimiter=';');w.writerow(head.split('|'));w.writerows(rows)
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def rows(p):
 with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f,delimiter=';'))
game='Strancice_V083.html'
shutil.copy2(data/game,root/game)
digest=hashlib.sha256((root/game).read_bytes()).hexdigest()
spec=json.loads((root/game).read_text('utf8').split('const spec=')[1].split(';')[0])
current=read(data/'auditV083core.json')
old=read(data/'auditV082.json')
platform=read(data/'platform83.json')
rides=read(tmp/'rides83.json')
cars=read(tmp/'cars83.json')
extra=read(tmp/'car32.json')[0]
third=read(tmp/'through83.json')[0]
assert third['z']>=898 and third['offset']<.4
assert len(rides)==22 and all(q['status']=='OK' for _,q in rides)
assert len(cars)==12 and extra['d']>=13
assert 'PASS []' in (tmp/'ride83.txt').read_text('utf8')
walktime=re.search(r'PASS (\d+) seconds',(tmp/'walk83.txt').read_text('utf8')).group(1)
def zone(x,z):return 'ABCDEFGH'[min(7,max(0,int(x/252)))]+str(1+min(7,max(0,int(z/252))))
def inside(p):return 4<p[0]<2012 and 4<p[1]<2012
def town(p):return p[2]or ('pěší cesta' if p[3]=='paths' else 'místní komunikace')
inc=[]
def add(p,name,level,status,explain):
 x,z=p[:2];inc.append([zone(x,z),round(x,2),round(z,2),name,level,status,explain])
def exists(p,k):return any(math.dist(q[:2],p[:2])<.15 for q in current[k])
for p in old['bad']:
 if not inside(p) or p[4]=='foot' or exists(p,'bad'):continue
 add(p,town(p),'vysoká','průjezd ověřen','Upravená stopa mezi stěnami' if p[2]=='Ulička' else 'Posun sloupků i kolize' if p[0]<1000 else 'Konec osy u MŠ před kolizní maskou')
for p in old['walls']:
 if not exists(p,'walls'):add(p,'Hrdinů','střední','přesunuto','Posun kovového zábradlí za kraj cesty')
for p in old['trees']:
 add(p,'kmen na zpevněné ploše','vysoká','odfiltrováno','Test před sestavením vegetace. Nevznikne překážka.')
for p in old['steps']:
 if p[3]=='tertiary' and not exists(p,'steps'):add(p,'podjezd','vysoká','opraveno','Oddělené výšky konstrukce a silnice')
for p in current['bad']:
 if not inside(p):add(p,town(p),'okraj','hranice výřezu','Do 4 m od konce mapy. Test zasahuje za hranici nebo do jejího ochranného pásma.')
 elif p[4]=='foot':add(p,town(p),'k prověření','otevřené','Bod pěší osy v masce. U stanice může jít o šachtu, podestu nebo trasu na jiné výškové úrovni.')
 else:add(p,town(p),'vysoká','otevřené','Půdorys vozu naráží do statické překážky.')
for p in current['steps']:
 add(p,town(p),'k prověření','otevřené','Rozdíl výšek '+str(p[4])+' m na kroku do 1 m. Prověřit schody, hranu nebo skutečný svah.')
for p in current['walls']:add(p,'pevný prvek','střední','otevřené','Obálka protíná zpevněnou vrstvu. Ověřit nároží, zábradlí a obslužné přístupy.')
for p in current['trees']:add(p,'kmen','vysoká','otevřené','Překryv trasy')
add([1270,863],'Hrdinů · přejezd','střední','otevřené','První rozjezd 4,53 m, samostatný pokus 13,09 m. Zatáčka vyžaduje řízení. Příčina prvního zastavení nezjištěna. S řízením projet celý úsek přes obě koleje (35,03 m).')
for x,z,note in [(126,126,'A1 · Pravidelný vzor půdy je při pohledu shora příliš výrazný.'),(882,126,'D1 · Ostré hranice materiálu mezi poli.'),(630,630,'C3 · Vedlejší ulice má generické fasády a chybí podrobnosti vjezdů.'),(1386,882,'F4 · Ověřit napojení cesty na břeh rybníka.'),(1386,1386,'F6 · Ostrý přechod lesa do pole.')]:
 add([x,z],'vizuální kontrola pole','nižší','otevřené',note+' Souřadnice značí střed pole, nikoli zaměřenou závadu.')
sheet('problemy.csv','Pole|X_m|Z_m|Objekt|Priorita|Stav|Poznámka',sorted(inc))
fixes=[[925,964,'Náměstí · sloupky'],[911,932,'Ulička · stopa auta'],[1425,1022,'MŠ · konec vjezdu'],[958,877,'Nástupiště · šest dveří'],[926,848,'Lávka a dlážděný vstup'],[1023,847,'Hrdinů · zábradlí'],[1273,881,'Automatické závory'],[1966,1258,'Železniční most'],[267,1799,'Podjezd D1'],[173,604,'Rudé armády · most'],[953,706,'U Parku · zeď'],[1214,821,'8. května · galerie a plot'],[838,935,'Sokolovna'],[719,1134,'ZŠ · střecha'],[914,904,'Sokolská · střecha'],[1047,890,'Vlečka a příjezd']]
zones=[]
for i,q in enumerate(current['zones']):
 label=zone(i%8*252,i//8*252)
 zones.append([label,*[q[k]for k in ['roads','walks','rails','houses','trees','fences','asphalt']],sum(p[0]==label and p[5]=='otevřené' for p in inc),', '.join(k for x,z,k in fixes if zone(x,z)==label)])
sheet('oblasti.csv','Pole|Vzorky silnic|Vzorky cest|Vzorky kolejí|Půdorysy|Kandidáti stromů|Pevné prvky|Trojúhelníky povrchů|Podněty|Zásahy',zones)
sheet('jizdy.csv','Ulice|Start_X|Start_Z|Cíl_X|Cíl_Z|Metry|Stav|RMS_082|RMS_083|Maximum_083|Max_příčný_sklon_pct',([q['street'],*q['start'],*q['end'],q['metres'],q['status'],p['rms'],q['rms'],q['max'],q['cross']]for p,q in rides))
sheet('auto_chrome.csv','Místo|Vzdálenost_m|Max_km_h|Snímky|Pokus',([q['name'],q['d'],q['speed'],q['frames'],3 if q is third else 2 if q is extra else 1]for q in cars+[extra,third]))
gaps=[[['471','071','971'][q['i']],q['u'],round(q['x'],2),round(q['z'],2),round(q['gap']*100,2),round(q['dy']*1000,3),'OK'] for q in platform['gaps']]
sheet('nastupiste.csv','Vůz|Podélně_m|X|Z|Mezera_cm|Rozdíl_mm|Nástup a výstup',gaps)
loc=rows(public/'lokality.csv')
assert len(loc)==76 and sum(int(p['Počet referencí'])for p in loc)==421
loc=[list(p.values()) for p in loc]
shutil.copyfile(public/'lokality.csv',out/'lokality.csv')
shutil.copyfile(repo/'docs/v083/stav.csv',out/'karty_1a80fa4.csv')
shutil.copyfile(repo/'docs/v083/koleje.csv',out/'koleje.csv')
for name in ['clearance83','world-83','train-83','sweep-83','ver83','ride83','walk83','basic83','cross83','through83','physics83']:
 text=(tmp/(name+'.txt')).read_text('utf8')
 assert 'Users' not in text and 'Error: ' not in text.replace('gaugeError:', ''),name
 write(name+'.txt',text)
(out/'pole').mkdir(exist_ok=True)
for q in zones:
 label=q[0]+'.jpg'
 shutil.copyfile(data/'qa83/zones'/label,out/'pole'/label)
paths=collections.defaultdict(list)
for a,b,n,k,*_ in spec['region']['lines']:
 kind='rail' if k=='rail' else 'path' if k in ['paths','track'] else 'road'
 paths[kind].append('M%.1f %.1fL%.1f %.1f'%(*a,*b))
svg='<svg viewBox="-54 -54 2090 2090" xmlns="http://www.w3.org/2000/svg"><rect width="2016" height="2016" fill="#e8ede7"/>'
for k,c,w in [('path','#bdc8be',2),('road','#73897c',4),('rail','#26486c',5)]:svg+='<path d="'+''.join(paths[k])+'" fill="none" stroke="'+c+'" stroke-width="'+str(w)+'"/>'
for i in range(8):
 t=i*252+126
 svg+=f'<g font-family="Arial" font-size="40" fill="#355649" text-anchor="middle"><text x="{t}" y="-12">{"ABCDEFGH"[i]}</text><text x="-28" y="{t+11}">{i+1}</text></g>'
for p in inc:
 if p[5]=='otevřené':svg+=f'<circle cx="{p[1]}" cy="{p[2]}" r="7" fill="#e38b45"/>'
for x,z,name in fixes:svg+=f'<circle cx="{x}" cy="{z}" r="12" stroke="white" stroke-width="3" fill="#05795e"><title>{name}</title></circle>'
for i,p in enumerate(zones):svg+=f'<rect class="zone" x="{i%8*252}" y="{i//8*252}" width="252" height="252" stroke="#647c7344" stroke-width="2" fill="transparent" data-num="{i}" tabindex="0"><title>{p[0]}</title></rect>'
svg+='</svg>'
write('mapa.svg',svg)
perf={}
for line in (tmp/'perf83.txt').read_text('utf8').splitlines():
 if '{' in line:
  ver,idx,stats=line.split(' ',2)
  perf[ver,int(idx)]=json.loads(stats)
names={0:'Náměstí',11:'Nástupiště 1',26:'Mateřská škola',32:'Přejezd',35:'K Pískovně',27:'Průmyslová'}
metrics=[]
for i,name in names.items():
 a,b=perf['V082',i],perf['V083',i]
 assert (a['width'],a['height'],a['profile'])==(b['width'],b['height'],b['profile'])==(752,423,1)
 metrics.append([name,a['hz'],b['hz'],a['draws'],b['draws'],b['p95ms']])
sheet('vykon.csv','Místo|FPS_082|FPS_083|Vykreslení_082|Vykreslení_083|P95_ms_083',metrics)
write('perf83.txt',(tmp/'perf83.txt').read_text('utf8'))
gallery=dict(line.split(' ',1)for line in """approach Čelo soupravy
platform První nástupiště
station Pohled na stanici
track Těleso dráhy
platform2 Druhé nástupiště
south Jižní vstup k lávce
bus Severní výtah
gates Přejezd u Hrdinů
road Hrdinů a zábradlí
fence 8. května
park U Parku
square Náměstí Emila Kolbena
alley Ulička
hall Sokolovna
primary Základní škola
school Ke Školce
civic Sokolská
d1 Podjezd pod D1
southwest Dálnice od jihu
bore Východní železniční most
west Západní silniční most
spur Obslužná cesta u vlečky
industry Průmyslová
estate Jižní zástavba
north Sever obce
pond Dolejšák
wood Lesní okraj
east Východní trať
trackWest Západní zhlaví""".splitlines())
live=dict(line.split(' ',1)for line in """prejezd Stažené závory
dolni Spodní oddíl
sedadlo Pohled ze sedadla
schody Schodiště
patro Horní oddíl
motorovy Motorový vůz
kabina Stanoviště
ridici Řídicí vůz
jizda Průjezd
vychod Obrat na východě
navrat-vychod Po návratu z východu
zapad Obrat na západě
navrat-zapad Po návratu ze západu
auto Jízda ve městě
car27 Průmyslová
car31 8. května
car35 K Pískovně
car8 Revoluční
through Po průjezdu obou kolejí
car32 Opakovaný rozjezd u přejezdu
vystup Výstup z výtahu
mapa Mapa ve hře""".splitlines())
for v,items in [('V082',gallery),('V083',gallery|live)]:
 (out/v).mkdir(exist_ok=True)
 for k in items:
  p=data/'qa83'/v/(k+'.jpg')
  assert p.stat().st_size>5000
  shutil.copyfile(p,out/v/p.name)
def table(head,body):
 return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+v+'</th>'for v in head.split('|'))+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+html.escape(str(v))+'</td>'for v in row)+'</tr>' for row in body)+'</tbody></table></div>'
def dec(n):return f'{n:.1f}'.replace('.',',')
def mean(i):return dec(statistics.mean(q[i]for q in metrics))
a,b=mean(1),mean(2)
km=dec(sum(q['metres']for p,q in rides))
nfix=sum(q[5] not in ['otevřené','hranice výřezu'] for q in inc)
pairs=len(gallery)
markup="""<!doctype html><html lang="cs"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Strančice Online · Terénní kontrola 0.8.3</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f4f4ef;color:#173c36;font:16px/1.53 'Segoe UI',sans-serif}main,header>div{max-width:1180px;padding:24px;margin:auto}header{background:#102e2a;color:#fff}header>div,nav,.line{display:flex;align-items:center;gap:14px;flex-wrap:wrap;justify-content:space-between}
header b,small{font:700 12px/1.5 monospace;letter-spacing:1.55px;text-transform:uppercase}small{color:#21755c}a{color:#03654e;text-underline-offset:4px}nav a{color:#e8f4eb;text-decoration:none;font-size:14px}
h1{font-size:clamp(35px,5vw,68px);letter-spacing:-.05em;line-height:1.02;margin:18px 0}h2{font-size:30px;letter-spacing:-1px;margin:6px 0 14px}h3{margin:10px 0}p{max-width:78ch;margin:12px 0 20px}
section{padding:38px 0;border-bottom:1px solid #c7d3c8}button,select,input,.launch{font:inherit;padding:9px 14px;border:1px solid #bdcdc6;background:white;color:#16392f;border-radius:6px;max-width:100%}button,.launch{cursor:pointer;background:#09634e;color:#fff;text-decoration:none;border:none}button:hover,.launch:hover{background:#174539}
img{display:block;width:100%;border-radius:8px}.hero{max-height:405px;object-fit:cover;object-position:50% 59%}.pair,.grid,.cards{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:15px}.cards{grid-template-columns:repeat(4,1fr);margin:22px 0}.cards div,aside{background:white;border:1px solid #dee4de;padding:19px;border-radius:9px}.cards b{display:block;font-size:27px}.pair{margin:16px 0}.pair b{display:block;margin-bottom:8px}.grid{align-items:center;gap:25px}svg{width:100%;display:block}.zone:hover,.zone:focus,.sel{fill:#347c6328;cursor:pointer;stroke:#0c7358;stroke-width:4}
table{width:100%;border-collapse:collapse;font-size:14px;background:white}td,th{padding:10px;text-align:left;border-bottom:1px solid #e6e9e3;vertical-align:top}th{background:#e2ebe5;position:sticky;top:0}.scroll{overflow:auto;max-height:530px;border-radius:6px}details{margin-top:20px}summary{cursor:pointer;font-weight:600;margin:8px 0}.note{border-left:4px solid #da8a3c;background:#fff2df;padding:14px 19px;margin:16px 0}.thumbs{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:16px}.thumbs a{text-decoration:none}footer{font-size:13px;padding:24px 0;overflow-wrap:anywhere}#files a{display:inline-block;margin:5px 16px 5px 0}
@media(max-width:750px){.grid,.pair{grid-template-columns:1fr}.cards{grid-template-columns:1fr 1fr}.cards div{padding:12px}main{padding:15px}}
</style>
<header><div><b>Strančice Online　/　0.8.3</b><nav><a href="#map">Mapa</a><a href="#compare">Porovnání</a><a href="#rail">S9</a><a href="#tests">Jízdy</a><a href="#sites">Lokality</a><a href="#files">Data</a></nav></div></header><main>"""
markup+=f"""<section><small>Protokol vydání　 /　 WebGL 2　 /　 1 : 1</small><h1>Strančice v pohybu</h1>
<p>Projeďte se jednotkou CityElefant, projděte po lávce a prohlédněte si změny od verze 0.8.2. Hra i galerie fungují offline po rozbalení celého archivu. Pro ovládání auta zvolte ulici, stiskněte T a řiďte pomocí WASD. Mezerník brzdí.</p>
<div class="line"><a class="launch" href="../{game}">Spustit hru　↗</a><span>J nebo K · přistavit S9　 E · nastoupit　 G · odjet</span></div>
<div class="cards"><div><b>2 016 × 2 016</b>metrů mapy</div><div><b>64 polí</b>automatický audit</div><div><b>{pairs} dvojic</b>stejná kamera</div><div><b>{b} FPS</b>průměr šesti pohledů</div></div>
<a href="V083/approach.jpg"><img class="hero" src="V083/approach.jpg" alt="CityElefant ze strany nástupiště"></a></section>
<section id="map"><small>01　 /　 Prostorová kontrola</small><h2>Mapa zásahů</h2><div class="grid"><div>{svg}</div><div>
<p>Zelené body označují vybrané zásahy. Oranžové body jsou podněty k prověření. Modré čáry značí koleje. Kliknutím na pole zobrazíte jeho výsledky a ukázkový pohled ze hry. Jeden záběr nepokrývá celé pole.</p><a id="zoom"><img id="zoneShot" alt="Herní pohled do pole"></a><aside id="zone"></aside>
<p>Sever je nahoře. Každé pole má stranu 252 m. X roste k východu, Z k jihu. Poloha je v herním souřadnicovém systému.</p><a href="problemy.csv">Stáhnout evidenci míst</a></div></div>
<p>Vnitřní trasy vykazovaly 16 kolizních vzorků auta. Nyní je jich 0. Změnila se stopa v Uličce, poloha sloupků u náměstí i konec příjezdu u školky. Zábradlí u Hrdinů ustoupilo zpevněnému pásu. Generátor vynechal 22 míst s rizikem kmene na cestě.</p>
<div class="note">Zůstalo 126 vzorků auta v okrajovém pásu 4 m. Uvnitř mapy vyžaduje kontrolu 36 bodů pěších os, 8 přesahů obálek pevných prvků a 67 výškových rozdílů nad 25 cm na pěších či nezpevněných cestách. V okrajových polích se opakuje vzor terénu, hranice materiálů jsou místy ostré a řada domů má generické fasády. Některé body leží u schodů nebo na jiné výškové úrovni. Počty vzorků neznamenají počet samostatných překážek.</div>
<details><summary>Výsledky všech 64 polí</summary>{table('Pole|Silnice|Pěší|Koleje|Domy|Stromy¹|Prvky|Povrchy|Podněty|Zásahy',zones)}<p>Silnice, pěší a koleje udávají počet vzorků, plochy počet trojúhelníků. ¹ Kandidáti před filtrem kmene. Pole ploch odpovídá počátku 32m dlaždice. Prázdná pole zůstávají v přehledu.</p></details>
<details><summary>Problémy a opravy podle souřadnic</summary>{table('Pole|X|Z|Místo|Priorita|Stav|Zjištění',sorted(inc))}</details></section>
<section id="compare"><small>02　 /　 Před a po</small><h2>Stejný pohled v obou verzích</h2><div class="line"><button id="prev">← Zpět</button><select aria-label="Místo" id="place">"""+''.join(f'<option value="{k}">{v}</option>' for k,v in gallery.items())+"""</select><button id="next">Další →</button></div><div class="pair">"""+''.join(f'<div><b>{v}</b><a id="link{i}" href="{k}/approach.jpg"><img id="shot{i}" src="{k}/approach.jpg" alt="{v}"></a></div>' for i,(k,v) in enumerate([('V082','0.8.2　 /　 d318261'),('V083','0.8.3　 /　 sjednocená')]))+"""</div><p>Snímky pocházejí z vykreslování hry v Chromu. Pro párové záběry byla nastavena shodná poloha a orientace kamery a skryto ovládání. Výška očí závisí na povrchu. Některé přehledy využívají let. Kliknutím otevřete plnou velikost.</p></section>"""
markup+=f"""<section id="rail"><small>03　 /　 S9</small><h2>Vlak u prvního nástupiště</h2>
<p>CityElefant má tři vozy po 26,4 m. Délka 79,2 m odpovídá <a href="https://admin.skodagroup.com/wp-content/uploads/2021/06/City-Elefant-cz_en.pdf">údajům výrobce</a>. Vlak stojí mezi X přibližně 918,4 a 997,6. Mapový rozsah <a href="https://www.openstreetmap.org/way/367958157">prvního nástupiště</a> je v ose X 206,27 m, u <a href="https://www.openstreetmap.org/way/367958156">druhého</a> 205,43 m. U X 930 má první po úpravě hrany šířku {platform['measurements'][0]['width']:.2f} m, druhé {platform['measurements'][1]['width']:.2f} m.</p>
<div class="note">U stojící soupravy nebyl nalezen zásah původní statické sítě v pásu X 918–998 m, do 1,55 m od osy a ve výšce 0,05–4,69 m nad kolejí. Výsledek platí pro obě úrovně detailu uložené geometrie. Rozměry nástupišť jsou mapové odhady. Výška 550 mm nad kolejnicí odpovídá vstupu jednotky a je návrhovou hodnotou. Nemáme geodetické zaměření hran ve Strančicích. Tabulka uvádí výpočty v modelu od bodu 1,425 m od osy vozu. Výsledek nepopisuje skutečné mezery na nádraží.</div>
{table('Vůz|Dveře od středu (m)|X|Z|Mezera (cm)|Výška Δ (mm)|Nástup i výstup',gaps)}
<p>Jízda mezi obraty je dlouhá {dec(platform['east']+platform['west'])} m. Na obou koncích zůstává rezerva 44 m od středu soupravy k hraně trasy. Oba směry sdílejí jednu kolej i nástupiště. Výhybky jsou pevné. Provoz je scénář, čas odjezdu neodpovídá živému jízdnímu řádu.</p>
<p>Testovací kopie umístila hráče na nástupiště postupně před každé dveře. K nástupu a výstupu sloužilo E. Zrychlené čekání a několik kroků simulace na snímek umožnilo projet obě větve. Test zahrnul sezení, patro, přechod mezi všemi třemi vozy, výstrahu, závory a oba návraty do stanice. Výpočet ve čtyřech režimech časového kroku ověřil opakované zastavení a zavřené dveře při jízdě.</p>
<p>Celá železniční síť má 10 os a 7 145,03 m včetně souběžných kolejí. Ve vykreslované geometrii bylo zkontrolováno 4 412 hlav kolejnic po úsecích a 10 879 pražců v blízkém detailu. Mimo jádro a vybraná křížení nezasáhl terén nad kontrolní úroveň štěrku v žádné z 21 251 kontrol.</p></section>
<section id="tests"><small>04　 /　 Jízdní zkoušky</small><h2>Automobil, chodci a stabilita</h2>
<p>Na mapě proběhlo 38 534 kontrol podél silnic po nejvýše jednom metru. Herní test používá obdélník 4,46 × 2,08 m a 231 bodů uvnitř vozu. Prověřuje uložené kolize u osy. Neprověřuje každou možnou boční polohu ani pohyb ostatních řidičů. Ověření průniků nezjistilo plošný překryv 1 338 půdorysů ani 2 056 modulů plotu se zpevněnou vrstvou.</p>
<p>Ve fyzice hry dokončilo všech 22 tras celkem {km} m bez provozu. Oproti verzi 0.8.2 klesla na {sum(p['rms']>q['rms'] for p,q in rides)} trasách kvadratická střední hodnota změn podélného sklonu. Hodnoty jsou v procentních bodech po přibližně půl metru.</p>
{table('Ulice|Ujeto (m)|Změna sklonu 0.8.2|Změna sklonu 0.8.3|Výsledek',[[q['street'],q['metres'],p['rms'],q['rms'],q['status']] for p,q in rides])}
<h3>Skutečná jízda v prohlížeči</h3><p>Z 12 krátkých rozjezdů klávesami s provozem jich 11 napoprvé překonalo 13 m. U přejezdu se auto zastavilo po 4,53 m, přesný důvod se nepodařilo zaznamenat. Opakování dalo 13,09 m s otevřenými závorami, při držení plynu bez řízení ale auto vybočilo ze zatáčky. Při třetí zkoušce hráč vyčkal na projetí protijedoucího vozu. Test s řízením klávesami skutečně projel obě koleje z X 1269,97 a Z 863,02 do X 1269,05 a Z 898,03. Přímá vzdálenost mezi startem a cílem je 35,03 m. Odchylka od zvolené stopy dosáhla nejvýše 0,39 m při maximální rychlosti 20,1 km/h.</p>
<details><summary>Rozjezdy s provozem</summary>{table('Ulice|Vzdálenost (m)|Nejvyšší km/h',[[p['name'],p['d'],p['speed']]for p in cars+[extra,third]])}</details>
<p>Čtyři výtahy nahoru i dolů, 10 m po lávce a po 3 m ve třech ulicích. Při kontrole v délce {walktime} s se dvakrát načetlo všech 73 míst bez zachycené chyby JavaScriptu nebo WebGL. Detaily jsou v protokolu walk83.txt. Krátká zkouška neověřuje několik hodin hry ani celkovou spotřebu paměti.</p>
<h2>Výkon na Intel HD 4600</h2><p>Stejný Chrome, režim Low, plátno 752 × 423, bez automatického snižování detailů. Měření po načtení scény, 120 intervalů během otáčení kamery na každém místě. Aritmetický průměr šesti scén je {a} FPS ve V0.8.2 a {b} FPS ve finální V0.8.3. Rozdíly mezi jednotlivými běhy jsou větší než rozdíl průměrů. Cíl 60 FPS zůstává nesplněný.</p>
{table('Místo|FPS 0.8.2|FPS 0.8.3|Volání 0.8.2|Volání 0.8.3|P95 ms 0.8.3',metrics)}
<p>V první sérii před optimalizací mělo nástupiště 21,9 FPS a 103 vykreslovacích volání. Mimo záběr se nyní zahazují celé skupiny objektů a na Low se zkracuje dosah vybavení interiéru. U nádraží a na náměstí zbývá snížit náklady na vykreslení.</p></section>
<section id="sites"><small>05　 /　 Místní podklady</small><h2>76 úseků a 421 referencí</h2>
<p>Přehled navazuje na existující soupis. Nově byly prohlédnuty vybrané série pro stanici, park, školku a 8. května. V ulicích U Parku a 8. května pomohly směry hran z <a href="https://services.cuzk.gov.cz/doc/inspire-cp-download.pdf">ČÚZK INSPIRE CP</a>. Materiály, výška a průběh plotů jsou aproximace. Šest neurčených úseků je ponecháno bez spolehlivého přiřazení. Soukromé záznamy ani panoramata nejsou součástí výstupu.</p>
<input id="filter" type="search" placeholder="Hledat ulici nebo úsek…" aria-label="Filtrovat lokality"><div id="loc">{table('Č.|Oblast|Jistota|Foto|Poslední změna|K ověření',loc)}</div></section>
<section><small>06　 /　 Přímo ze hry</small><h2>Provoz a interiér</h2><div class="thumbs">"""+''.join(f'<a href="V083/{k}.jpg"><img loading="lazy" src="V083/{k}.jpg" alt="{name}">{name}</a>'for k,name in live.items())+'</div></section>'
write('perf83base.txt',(tmp/'perf83base.txt').read_text('utf8'))
markup+='<section id="files"><h2>Data a protokoly</h2>'+''.join(f'<a href="{p.name}">{p.name}</a>' for p in sorted(out.iterdir())if p.suffix in ['.csv','.txt','.svg'])+f'</section><footer>© OpenStreetMap contributors · ČÚZK · S9 CC0 · <a href="https://github.com/Krystof570/strancice-open-world/tree/codex/v083-world-accuracy">Zdrojový kód</a><br>SHA-256 hry　{digest}</footer></main>'
markup+='<script>const rows='+json.dumps(zones,ensure_ascii=False)+"""
const $=s=>document.getElementById(s)
const show=n=>{
 const [key,roads,foot,rail,bld,tree,fences,pave,open,note]=rows[n]
 $('zoom').href=$('zoneShot').src='pole/'+key+'.jpg'
 $('zone').innerHTML='<small>Pole '+key+'</small><h3>'+bld+' půdorysů · '+open+' podnětů</h3>'+roads+' vzorků silnic, '+foot+' pěších tras a '+rail+' na kolejích.<br>'+fences+' pevných prvků a '+pave+' trojúhelníků povrchů.<p>'+(note||'Automatická kontrola bez samostatné značky zásahu.')+'</p>'
 document.querySelectorAll('.zone').forEach((el,i)=>el.classList.toggle('sel',i===n))
}
document.querySelectorAll('.zone').forEach((el,i)=>{el.onclick=el.onfocus=()=>show(i)})
show(27)
function select(i){
 const p=$('place')
 p.selectedIndex=(i+p.length)%p.length
 for(let j=0;j<2;j++)$('link'+j).href=$('shot'+j).src=(j?'V083':'V082')+'/'+p.value+'.jpg'
}
$('place').onchange=()=>select($('place').selectedIndex)
$('next').onclick=()=>select($('place').selectedIndex+1)
$('prev').onclick=()=>select($('place').selectedIndex-1)
const norm=s=>s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'')
$('filter').oninput=e=>document.querySelectorAll('#loc tbody tr').forEach(r=>r.hidden=!norm(r.textContent).includes(norm(e.target.value)))
</script></html>"""
write('index.html',markup)
for name in ['problemy.csv','oblasti.csv','jizdy.csv','auto_chrome.csv','nastupiste.csv','lokality.csv','vykon.csv','mapa.svg','perf83.txt','walk83.txt','ride83.txt','clearance83.txt','through83.txt','train-83.txt']:
 shutil.copyfile(out/name,public/name)
files=[root/game]+[out/name for name in ('mapa.svg','index.html','karty_1a80fa4.csv','koleje.csv','perf83.txt','perf83base.txt','problemy.csv','oblasti.csv','jizdy.csv','auto_chrome.csv','nastupiste.csv','lokality.csv','vykon.csv')]
files+=[out/(key+'.txt')for key in ('clearance83','world-83','train-83','sweep-83','ver83','ride83','walk83','basic83','cross83','through83','physics83')]
files+=[out/'pole'/(q[0]+'.jpg')for q in zones]
files+=[out/v/(k+'.jpg')for v,items in [('V082',gallery),('V083',gallery|live)]for k in items]
with zipfile.ZipFile(root/'Strancice_V083.zip','w',zipfile.ZIP_DEFLATED,compresslevel=5)as z:
 for p in files:z.write(p,p.relative_to(root))
with zipfile.ZipFile(root/'Strancice_V083.zip')as z:assert z.testzip() is None
print(len(files),digest,km,nfix,a,b)
