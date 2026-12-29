"""Bundle only the offline game, documented results and rendered public views."""
from pathlib import Path
import hashlib,shutil,subprocess,sys,zipfile
from gallery import make,views

root=Path(__file__).resolve().parents[4]
docs=root/'docs/v083'
sys.path.insert(0,str(docs))
from atlas import build as atlas

def bundle(source,out):
    out.mkdir(exist_ok=True,parents=True)
    name='Strancice_V083.html'
    target=out/name
    if target.resolve()!=source.resolve():shutil.copyfile(source,target)
    sha=hashlib.sha256(target.read_bytes()).hexdigest()
    if sha not in (docs/'README.md').read_text('utf8'):
        raise ValueError('This build has no matching published test report')
    revision=subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip()
    url='https://github.com/Krystof570/strancice-open-world/tree/'+revision
    start=f"""STRANČICE ONLINE   /   V0.8.3

Rozbal celý ZIP a otevři Strancice_V083.html v Chromu nebo Edge s WebGL 2.
Hra funguje bez serveru a internetu. Pro nižší zátěž zvol profil Ultra Low.

Kliknutím do scény zapneš rozhlížení myší. Esc uvolní kurzor.
WASD ovládá pohyb, Shift zrychluje chůzi. M otevírá mapu.
Na volné silnici stiskni T pro jízdu. U auta nastoupíš klávesou E.
C mění kameru, mezerník brzdí. Po zastavení stiskni E pro výstup.
V u šachty spouští výtah. R vrací auto na okruh.

J přesune hráče na nástupiště. E otevřenými dveřmi nastoupí nebo vystoupí.
Ve voze jdi pomocí W do oddílu. C u sedadla přepíná sezení, Q u schodů patro.
G zkracuje pobyt ve stanici. N ovládá zvuk vlaku. F3 ukazuje měření výkonu.
Vlak se po obratu vrací k témuž nástupišti. Jízdu nelze řídit.
Umístění plotů a výškový profil trati jsou odhady. Soukromé záběry nejsou součástí balíčku.

CityElefant 471 / 071 / 971, Rail Island, CC0 podle dodaného popisu
https://factory.railisland.com/model/proc-vehicle-cd-471/
Optimalizace, herní materiály a interiér z větve codex/v081-cityelefant.

Zdrojová větev codex/v083-realistic-world-railway
{url}
SHA-256 herního HTML
{sha}

Geodata © ČÚZK a Zeměměřický úřad, CC BY 4.0
https://creativecommons.org/licenses/by/4.0/
© OpenStreetMap contributors, ODbL 1.0
https://www.openstreetmap.org/copyright
Obrazové reference centra od Palickapa, Wikimedia Commons, CC BY 4.0
Úpravy zahrnují transformaci, modelování, změny povrchů a stylizaci.
"""
    def zipit(filename,files):
        with zipfile.ZipFile(out/filename,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
            for path,data in files.items():
                if isinstance(data,Path):z.write(data,path)
                else:z.writestr(path,data)
        with zipfile.ZipFile(out/filename) as z:
            assert z.testzip() is None
            assert hashlib.sha256(z.read(name)).hexdigest()==sha
            print(filename,len(z.namelist()),(out/filename).stat().st_size)
    zipit('Strancice_V083_hra.zip',{name:target,'START.txt':start})
    atlas(docs/'pred',docs/'po',out/'Mapa_V083.html')
    make(docs/'pred',docs/'po',out/'Srovnani_V083.html')
    desc="""SROVNÁNÍ A VÝSLEDKY

Mapa_V083.html obsahuje 92 karet. Zelená část ukazuje stav V0.8.3.
Skóre, původní zjištění a rastrová vrstva modelu se vztahují k V0.8.
Srovnani_V083.html má 28 dvojic snímků s posuvníkem před a po úpravách.
V adresáři Kontrola najdeš zprávu README.md, data měření a samostatné JPG.
Soubor stav.csv rozlišuje opravené, dílčí, převzaté a otevřené položky.
"""
    files={name:target,'START.txt':start+'\n'+desc}
    for path in ['Mapa_V083.html','Srovnani_V083.html']:files[path]=out/path
    for path in ['stav.csv','jizdy.json','profily.csv','mimo_vzorek.csv','zkousky.txt','koleje.csv','vykon.txt','vrstvy.json']:files['Kontrola/'+path]=docs/path
    files['Kontrola/README.md']=(docs/'README.md').read_text('utf8').replace('](../../',']('+url+'/')
    for folder in ['pred','po']:
        for key in views:
            path=folder+'/'+key+'.jpg'
            files['Kontrola/'+path]=docs/path
    for p in (docs/'provoz').glob('*.jpg'):files['Kontrola/provoz/'+p.name]=p
    zipit('Strancice_V083.zip',files)
if __name__=='__main__':bundle(*map(Path,sys.argv[1:]))
