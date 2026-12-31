"""Export the interactive atlas, covered sectors and portable offline release."""
from pathlib import Path
import argparse
import base64
import csv
import hashlib
import json
import shutil
import zipfile

HERE=Path(__file__).parent
DOCS=Path('docs/v085')
FINDINGS=[
    ('ZEB-01','Náměstí · severní zebra',917.44,942.36,'P1','zebra_horni','Starší značení bylo přítomné zároveň v dlaždicích i ve výkrese. Nové vychází ze sedmi pásů v ortofotu a zpevněných nástupů.'),
    ('ZEB-02','Náměstí · příjezd k parkování',925.69,953.25,'P1','zebra_park','Střed upraven na 925,69 / 953,25 m. Osa bílých pásů −0,76 rad místo −1,052 rad. Odstraněné oba staré výkresy. Zpevněný nástup sdílí výšku s fyzikou a barva je součástí povrchu.'),
    ('ZEB-03','Náměstí · jižní zebra',893.6,987.96,'P1','zebra_jih','Upravené pruhy a lokální rozhraní vozovky a chodníku podle ortofota. Obruba se v místě přechodu snižuje.'),
    ('ZEB-04','Rudé armády · přechod u obchodu',760.79,972.3,'P2','zebra_obchod','Opravené založení pruhů na zpevnění. Druhé bílé značení na rameni kolem 771,55 / 971,02 v dostupném ortofotu není patrné.'),
    ('ZEB-05','Zahradní · druhý přechod u obchodu',731.65,1001.96,'P2','zahradni','Střed přesazen podle ortofota z 732,07 / 999,85 m a pruhy natočeny z −0,351 na +0,11 rad. Zrušeny původní červené destičky spjaté se starým umístěním.'),
    ('ZEB-06','Pivovarská · nástup do školního areálu',713.27,1095.87,'P2','skolni','Ve vyznačené červené ploše ortofoto nedokládá bílou zebru. Přidané bílé pásy byly odebrané. Západní zebra u 685,74 / 1109,07 byla samostatně zpřesněná.'),
    ('ZEB-07','Přednádraží · jižní spojka',894.48,903.83,'P2','stanice_zapad','Srovnaná orientace a rozteč zeber na zpevněném předpolí.'),
    ('ZEB-08','Jižní spojka · nově doložená zebra',823.14,1273.65,'P2','jizni_spojka','Ortofoto a bod OSM 3727287337 potvrzují pruhy přes vozovku v dosavadní prázdné ploše.'),
    ('RAIL-01','Nástupiště · západní hrana',891.333,876.744,'P1','zapadni_hrana','Opakovaný zásah do obrysu soupravy. Západní přechod hrany navazuje na odstup 1,69 m od osy. Přístup k šesti dveřím zůstává na původním výškovém profilu.'),
    ('RAIL-02','Dvojkolejný most · vnitřní zábradlí',1965.42,1258.581,'P1','most_kolej','Původní zábradlí na obou stranách každé koleje zasahovalo do sousedního průjezdného obrysu. Zábradlí nyní sleduje obě vnější hrany.'),
    ('RAIL-03','CityElefant · průhlednost oken',958,877,'P2','spoj','Prosklení se vykreslí po neprůhledných dílech a nezapíše vlastní hloubku. Řazení probíhá po vozech.'),
    ('WALK-01','Rudé armády · vstup z východu',176,573.22,'P2','most_vychod','Zábradlí i kolizní obdélník začínají za připojením pěšiny. Výšková konstrukce mostu zůstává podepřená.'),
    ('WALK-02','Západní přístup ke stanici',866.7,895.925,'P2','stanice_zapad','Stojany přesunuté mimo sporný průchod do západní řady. Viditelná a kolizní poloha vycházejí ze stejných souřadnic.'),
    ('GEO-01','Sokolovna · plechová krytina',838.1,935.04,'P2','sokol','Pásy falců byly koplanární s rovinou střechy. Kresba spoje se počítá přímo na krytině.'),
    ('GEO-02','Autobus · plášť',931,844,'P2','','Plochy devíti protínajících se segmentů nahradily průběžné části pláště ve sklonu vozidla. Marker ukazuje oblast stanice, autobus je pohyblivý.'),
    ('GEO-03','Dlaždice středu · indexy a degenerace',940,985,'P2','podloubi','Odstraněny přesně stejné trojúhelníky se stejnými materiálovými atributy a nulové plochy. Souhrnný bod zastupuje více dlaždic.'),
    ('VEG-01','Region · generované kmeny',1312,1077,'P2','','Výsadba kontroluje půdorys kmene, povrch a odstup od koleje u přímého i regionálního umístění. Souhrnný bod zastupuje celý region.'),
]
MORE=[
    ('ZEB-10','Revoluční · východní přechod',1178.28,950.48,'P2','','Prověřeny podpůrné plochy a poloha v modelu. Bez ortofota pro daný výřez a bez nezávislé vizuální předlohy uličního značení.'),
    ('ZEB-11','Revoluční · Ke Školce',1374.04,1059.84,'P2','','Prověřena geometrie herní zebry a obruby. Dnešní vzhled obou nástupů je třeba ověřit na místě.'),
    ('RAIL-04','Lávka, trakce a podvozky',920,868,'P2','lavka','Průjezd horního obrysu skříně byl vzorkovaný. Obálka sběrače, přesná dynamická vůle podvozků a normové posouzení vedení vyžadují podrobnější profil.'),
]
TITLES={
 'zebra_horni':'Severní přechod náměstí','zebra_park':'Příjezd k parkování na náměstí',
 'zebra_jih':'Jižní přechod náměstí','zebra_obchod':'Křižovatka u obchodu','zahradni':'Zahradní',
 'skolni':'Vstup do školního areálu','lavka':'Lávka u nástupišť','stanice_zapad':'Západní přístup ke stanici',
 'spoj':'CityElefant u nástupiště','zastavka':'Celá stanice','most_vychod':'Rudé armády a napojená pěšina',
 'most_kolej':'Východní železniční most','podloubi':'Podloubí a dlažba','zapadni_hrana':'Západní hrana nástupiště',
 'sokol':'Sokolovna a krytina','jizni_spojka':'Jižní spojka',
 'hrdinu_zebra':'Přechod východně od centra','skolka_zebra':'Přechod u odbočky Ke Školce'}
def asset(path):
    return 'data:image/jpeg;base64,'+base64.b64encode(path.read_bytes()).decode()

def rows(path):
    return json.JSONDecoder().raw_decode(path.read_text().split('const spec=',1)[1])[0]

def atlas(page,report,output,survey):
    report_data=json.loads(report.read_text())
    spec=rows(page)
    linework=[[a,b,k] for a,b,n,k,*_ in spec['region']['lines']]
    pairs=[]
    for key,title in TITLES.items():
        before=DOCS/'pred'/(key+'.jpg')
        after=DOCS/'po'/(key+'.jpg')
        if before.exists() and after.exists():
            pairs.append(dict(id=key,title=title,before=asset(before),after=asset(after),
                              note=title+' · Stejná kamera a profil Medium v obou sestavách'))
    items=[]
    for category,findings in [('opraveno',FINDINGS),('k ověření',MORE)]:
        for i,title,x,z,severity,image,detail in findings:
            items.append(dict(id=i,title=title,type=i.split('-')[0],x=x,z=z,severity=severity,
                              image=image,detail=detail,confidence='vysoká' if category=='opraveno' else 'střední',status=category))
    items+=report_data['findings']
    inventory=DOCS/'prechody-osm.csv'
    if inventory.exists():
        with inventory.open() as handle:
            for r in csv.DictReader(handle):
                if r['match']:
                    continue
                status='ověřeno' if r['osm'] in {'11014597983','13902349882'} else 'k ověření'
                detail='V ortofotu jsou čitelné zpevněné plochy bez jednoznačné bílé zebry.' if status=='ověřeno' else r['detail']
                items.append(dict(id='OSM-'+r['osm'],title='OSM · '+r['type'],type='kontrolni_bod_osm',
                    x=float(r['x']),z=float(r['z']),severity='P2',image='',detail=detail,confidence='střední',status=status))
    views={}
    for files in ['aerial','aerial-low','ground']:
        for path in sorted((survey/files).glob('*.jpg')):
            role,i,j=path.stem.split('-')
            title=('Nadhled' if files=='aerial-low' else 'Vzdálený nadhled') if role=='a' else 'Výška chodce' if role=='p' else 'Výška řidiče'
            views[path.stem]=dict(title=title,src=asset(path))
    for f in items:
        key=f['type']+'-'+f['id']
        path=DOCS/'k-overeni'/(key+'.jpg')
        if path.exists():
            f['context']=key
            views[key]=dict(title='Snímek oblasti nálezu',src=asset(path))
    sectors=[]
    for i,sector in enumerate(report_data['sectors']):
        x,z=i%21,i//21
        cx,cz=min(2015,x*100+50),min(2015,z*100+50)
        overhead=f'a-{int(cx/201.6):02d}-{int(cz/201.6):02d}'
        foot=f'p-{x:02d}-{z:02d}'; road=f'r-{x:02d}-{z:02d}'
        sectors.append(dict(id=f'{x:02d}/{z:02d}',**sector,
            aerial=overhead if overhead in views else '',foot=foot if foot in views else '',
            road=road if road in views else ''))
    for filename,data in [('sektory.csv',sectors),('nalez-a-stav.csv',items)]:
        with (DOCS/filename).open('w',newline='') as target:
            out=csv.DictWriter(target,fieldnames=list(dict.fromkeys(k for row in data for k in row)),lineterminator='\n')
            out.writeheader();out.writerows(data)
    html=(HERE/'atlas.html').read_text()
    payload=dict(lines=linework,findings=items,pairs=pairs,sectors=sectors,
                 coverage=dict(total=len(sectors),views=views))
    output.write_text(html.replace('/*DATA*/',json.dumps(payload,separators=(',',':'),ensure_ascii=False).replace('</','<\\/')))
    counts={key:sum(bool(s[key]) for s in sectors) for key in ['aerial','foot','road']}
    return dict(pairs=len(pairs),findings=len(items),sectors=len(sectors),shots=len(views),**counts)

def release(page,report,out,survey):
    output=out/'Mapa_integrity_V085.html'
    coverage=atlas(page,report,output,survey)
    print(coverage,flush=True)
    target=out/'Strancice_V085.html'
    if page.resolve()!=target.resolve():
        shutil.copyfile(page,target)
    for name in ['Strancice_V085_hra.zip','Strancice_V085.zip']:
        archive=out/name
        with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
            z.write(target,target.name)
            readme=(DOCS/'README.md').read_text()
            if name=='Strancice_V085_hra.zip':
                readme=readme.split('## Kontrola změn')[0]+'\nPodrobný průběh je v souboru Testy.md. Porovnání snímků a mapa jsou v úplném balíčku.\n'
            else:
                for name_doc in ['testy.md','sektory.csv','nalez-a-stav.csv']:
                    readme=readme.replace('('+name_doc+')','(docs/v085/'+name_doc+')')
                readme=readme.replace('../../Tools/','Tools/')
            z.writestr('Cti_me.md',readme)
            z.write(DOCS/'testy.md','Testy.md')
            if name=='Strancice_V085.zip':
                z.write(output,output.name)
                for root in [DOCS,HERE]:
                    for p in sorted(root.rglob('*')):
                        if p.is_file() and '__pycache__' not in p.parts:
                            z.write(p,p)
                for folder in ['ground','aerial-low']:
                    for p in sorted((survey/folder).glob('*.jpg')):
                        z.write(p,Path('sektory')/folder/p.name)
        with zipfile.ZipFile(archive) as z:
            assert z.testzip() is None
            assert hashlib.sha256(z.read(target.name)).digest()==hashlib.sha256(target.read_bytes()).digest()
        print(archive,archive.stat().st_size,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('page',type=Path)
    p.add_argument('report',type=Path)
    p.add_argument('survey',type=Path)
    p.add_argument('--out',type=Path,default=Path('/workspace'))
    p.add_argument('--preview',action='store_true')
    a=p.parse_args()
    if a.preview:
        print(atlas(a.page,a.report,a.out/'Mapa_integrity_V085.html',a.survey))
    else:
        release(a.page,a.report,a.out,a.survey)
