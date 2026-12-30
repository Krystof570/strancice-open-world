"""Make distributable tables and comparisons from the local game captures only."""
from pathlib import Path
import csv
import json
import struct
import numpy as np

out = Path('Saved/Review')
docs = Path('docs/v084-architecture')
docs.mkdir(parents=True,exist_ok=True)
def load(name):
    return json.loads((out/name).read_text('utf8'))

def table(name, header, rows):
    with (docs/name).open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f, delimiter=';',lineterminator='\n')
        writer.writerow(header.split(';'))
        writer.writerows(rows)

def check_glb():
    buf=(out/'Architecture084.glb').read_bytes()
    magic,rev,length,n,chunk=struct.unpack_from('<5I',buf)
    assert (magic,rev,length,chunk)==(0x46546c67,2,len(buf),0x4e4f534a)
    g=json.loads(buf[20:20+n])
    def data(i):
        a=g['accessors'][i]
        v=g['bufferViews'][a['bufferView']]
        k=int(a['type'][-1])
        assert a['componentType']==5126 and v['byteLength']==a['count']*k*4
        return np.frombuffer(buf,'<f4',a['count']*k,28+n+v['byteOffset']).reshape(-1,k)
    total=0
    for m in g['meshes']:
        for p in m['primitives']:
            a=p['attributes']
            x,y,t=[data(a[k]) for k in ('POSITION','NORMAL','TEXCOORD_0')]
            assert len(x)==len(y)==len(t) and len(x)%3==0
            assert np.allclose(np.linalg.norm(y,axis=1),1)
            assert all(np.isfinite(v).all() for v in (x,y,t))
            def sides(v):
                return v[1::3]-v[::3],v[2::3]-v[::3]
            area=np.cross(*sides(x))
            assert (np.sum(area*y[::3],axis=1)>0).all()
            u,v=sides(t)
            assert np.allclose(abs(u[:,0]*v[:,1]-u[:,1]*v[:,0]),np.linalg.norm(area,axis=1),
                               rtol=.003,atol=.00001)
            total+=len(x)//3
    return dict(nodes=len(g['scenes'][0]['nodes']),components=len(g['meshes']),
                triangles=total,slots=len(g['materials']))

def tests():
    base='auditV083.json' if (out/'auditV083.json').exists() else 'auditV083core.json'
    a,b=load(base),load('auditV084A.json')
    assert not b['trees'] and not b['collisions'] and all(not row[2] for row in b['checks'])
    assert sorted(b['boundsOnly'])==sorted(row[:4] for row in a['bad'] if row[3]!='paths')
    table('okraj.csv','X;Z;Ulice;Třída;Výsledek',(
        q+['Mimo hranici části karoserie. Vnitřní body bez kolize.'] for q in b['boundsOnly']))
    foot={tuple(q[:2]):q[4:] for q in b['foot']}
    labels={'lift':'Pásmo výtahu. Ověřit nástup místo průchodu šachtou.',
            'deck':'Průmět lávky do spodní vrstvy.',
            'building 14544661':'Schody OSM 375900329 končí v Sokolovně. Zachována zeď.',
            'ground':'Bod na okraji masky, vedlejší bod průchozí.',
            'edge':'Hranice mapy.', 'fixed':'Přemístěná lampa, osa volná.'}
    rows=[]
    for x,z,n,k,*_ in a['bad']:
        if k!='paths':continue
        reason,d=foot.get((x,z),('fixed',0))
        rows.append([x,z,n,labels[reason],d])
    table('pesi.csv','X;Z;Ulice;Interpretace;Volný bod stranou [m]',rows)
    current={(x,z):h for x,z,_,_,h in b['steps']}
    assert set(current)<={(q[0],q[1]) for q in a['steps']}
    rows=[]
    for x,z,n,k,h in a['steps']:
        delta=current.get((x,z))
        note=('Pod prahem po úpravě povrchu' if delta is None else
              'Lesní pěšina, sklon nutno ověřit v terénu' if x>1950 else
              'Lávka či schodiště, audit odečítá zem pod konstrukcí' if 900<x<932 else
              'Vrbová, přechod u hrany zpevněné plochy, ověřit' if x>960 else
              'Sokolská, prudký přístup k navazujícím schodům, ověřit')
        rows.append([x,z,n,k,h,delta,note])
    table('vysky.csv','X;Z;Ulice;Typ;Původní rozdíl [m];Zbývá nad 0,25 m [m];Kategorie',rows)
    table('prekazky.csv','Původní X;Původní Z;Vyhodnocení',(
        [x,z,'Posun průčelí obchodu' if x<800 and x>700 else
         'Otevření odbočky na mostě' if x<200 else
         'Lampa posunuta za hranu' if z>897 else
         'Lavička vedle pěší osy na dlažbě' if x<864 else
         'Stojan přemístěn ke skupině západně od lavičky'] for x,z,*_ in a['walls']))
    table('soucasne-presahy.csv','X;Z;u;v;Polodélka;Pološířka;Typ plochy',b['walls'])
    table('pruchody.csv','Místo;Vzorků;Kolize;První;Poslední',b['checks'])
    table('napojeni.csv','Místo;Kroků;Max. rozdíl na kroku do 10 cm [m];Bod X a Z',b['joins'])
    rides=load('rides84.json')
    assert all(q['status']=='OK' for r in rides for q in r)
    table('jizdy.csv','Ulice;Začátek;Konec;Délka [m];Převýšení [m];Max příčný sklon před [%];Po [%];RMS před [pb];Po [pb];Stav',
          ([q['street'],q['start'],q['end'],q['metres'],q['rise'],p['cross'],q['cross'],p['rms'],q['rms'],q['status']] for p,q in rides))
    table('oblasti.csv','Pole;Silnice;Pěší;Koleje;Domy;Stromy;Pevné obálky;Zpevněné trojúhelníky;Auto;Výška',
          ([chr(65+i%8)+str(i//8+1),*q.values()] for i,q in enumerate(b['zones'])))
    print(check_glb(),len(rides),sum(q['metres'] for _,q in rides))

def inventory():
    p=Path('docs/v083/accuracy/lokality.csv')
    with p.open(encoding='utf-8-sig') as f:
        header,*rows=csv.reader(f,delimiter=';')
    assert len(rows)==76 and sum(int(q[3]) for q in rows)==421
    changed={4:'Pole mezi otvory v oplocení',5:'Kovové výplně a zděné patky',
             13:'Zeď, sloupky a dřevěné výplně',17:'Pokračování zdi v pohledu od parku',
             22:'Galerie, podezdívka a střecha',69:'Tentýž dům v pohledu zpět',
             33:'Průčelí obecního domu a schody',34:'Ulička, mříže, nástupní schody',
             35:'Východní stěna přístavku, stojany, lampy',39:'Odsazení obchodu',
             40:'Stupňovaná zeď',52:'Řadové domy a předprostor',53:'Štíty a napojení řady',
             65:'Školka, branka, dílna a příjezd'}
    table('lokality.csv',';'.join(header[:4])+';Zásah 084A;Dřívější požadavek ke kontrole',
          (q[:4]+[changed.get(int(q[0]),'Nejisté, bez přiřazení' if q[2].startswith('níz') else 'Ponecháno z V083'),q[-1]] for q in rows))

if __name__=='__main__':
    tests()
    inventory()
