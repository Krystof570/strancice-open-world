"""Only synthetic gameplay screenshots are copied. The optional private
comparison uses relative links and is written outside the repository."""
import json
from pathlib import Path
import shutil
import sys
from report import docs, out

shots=[
 ('lotN','Severní parkoviště u trati','Severní plocha podle ortofota. Okraj u domů je ponechaný zelený.',[]),
 ('lotS','Jižní parkoviště u trati','Asfalt u železnice s vynechanou řadou zeleně u silnice.',[]),
 ('school','Ke Školce · mateřská škola','Pásová okna a barevné vložky na čele, římsa a otevřená branka. Boční křídla zůstávají zjednodušená.',[356,354,353,355,357]),
 ('estate','K Pískovně · průčelí','Šest navazujících půdorysů. Rozteč vikýřů a přiřazení garáží jsou odhadem.',[298,299,300]),
 ('row','K Pískovně · pohled podél řady','Rozdíly výšek mezi jednotlivými domy, rozdělené vjezdy a samostatné předzahrádky. Hranice dlažby jsou přibližné.',[300,301,297]),
 ('steps','Nádraží · vstup','Tři stupně s madly, podesta a sokl na straně kolejí. Přesná výška nebyla změřena.',[215,216]),
 ('platform','Nádraží · podél kolejí','Dlážděná hrana, mříže a detaily nad okny. Pohled ze strany kolejí.',[215,216,211]),
 ('passage','Nádraží · ulička','Upravená stěna přístavku s větráním a jednotkou na konzole. Poloha mříží je přibližná.',[219,220]),
 ('alley','Sokolská · přístup','Zachovaný koridor mezi budovami. Výdejní skříňky zůstávají v popředí.',[219,220]),
 ('station','Stanice · nadhled','Geometrii boční stěny doplňuje sokl. Tvar přístavku odvozený z ortofota zůstává.',[211,215]),
 ('civic','Sokolská · obecní dům','Přední křídlo s vystupujícím štítem, střechou a okrovými rámy. Dvorní část čeká na podrobnější zaměření.',[209]),
 ('garage','Ke Školce · dílna','Dvoudílná vrata a nízká střecha. Pohled na příjezd je odvozený z polohy komunikace.',[354,353]),
 ('northgate','Ke Školce · boční vjezd','Přerušené oplocení u obslužné komunikace. Záběr slouží ke kontrole průjezdnosti.',[]),
 ('green','8. května · dům s pavlačí','Jedna zelená pavlač místo dvou. Přiřazení k tomuto půdorysu a řešení zahradní strany jsou nejisté.',[121,376]),
 ('park','U Parku · červená zeď','Členění podle snímků, směr podle parcely. Poloha pokračování směrem k rohu je odhad.',[71,99,70]),
 ('industry','Průmyslová · oplocení','Moduly mezi průjezdy. Materiál vychází ze série záběrů, přesná poloha jednotlivých polí není doložena.',[30,31,25]),
 ('wall','Revoluční · zeď','Stupňování zdi a oddělené krycí desky. Obdobné úseky mohou být zaměněny.',[240]),
 ('square','Kolbenovo náměstí · sever','Tři pole podloubí, klenáky a patky podle předchozího auditu. Úsek 42 polohu nepotvrzuje.',[]),
 ('south','Kolbenovo náměstí · jih','Samostatné závětrné lišty a parapety čtyř štítů. Záběr z úrovně chodce.',[]),
 ('hall','Sokolovna','Lemování a odvodnění podél stávajících střešních rovin. Konstrukční detaily jsou odhad.',[]),
 ('primary','Základní škola','Doplněné obruby a podpěry střešních polí. Podkladem je ortofoto a původní model.',[]),
 ('parking','Pivovarská · nástup ke škole','Dvě skupiny šikmých stání přerušené před vjezdem. Počet a velikosti odhadnuty z ortofota.',[]),
 ('west','Rudé armády · most','Otevřený náběh pěší větve. Ověřeno samostatným průchodem po deseti centimetrech.',[]),
 ('birch','Březová','Zachované podélné klesání. Změnu příčného profilu dokládá měření při jízdě.',[]),
 ('village','Náves','Kontrolní pohled. Klín zeleně zůstává z V0.8.3, nový zásah zde není doložen.',[])
]

def make(private=False):
    data=[]
    target=docs
    if private:
        target=Path('../V084_KONTROLA')
        target.mkdir(exist_ok=True)
        refs=json.loads(Path('../_v08/order84.json').read_text('utf8'))
    for k,title,note,images in shots[2:]+shots[:2]:
        item=dict(title=title,note=note)
        for name,v in [('before','V083'),('after','V084A'),('combined','V084_combined')]:
            path=out/'qa84'/v/(k+'.jpg')
            if name=='combined' and not path.exists():
                continue
            assert path.stat().st_size>10000
            if private:
                item[name]='../hra08/'+path.as_posix()
            else:
                q=docs/v/path.name
                q.parent.mkdir(exist_ok=True)
                shutil.copyfile(path,q)
                item[name]=q.relative_to(docs).as_posix()
        if private and images:
            item['photos']=[]
            for j in images:
                group,stem=refs[j]
                webp='../STRANCICE_VIDEO_REFERENCE_V08_PLUS/foto/'+stem+'.webp'
                assert (target/webp).is_file()
                item['photos'].append([group,webp])
        data.append(item)
    template=Path(__file__).with_name('gallery.html').read_text('utf8')
    text=template.replace('/*DATA*/',json.dumps(data,ensure_ascii=False))
    if not private:
        assert '.webp' not in text and 'STRANCICE_VIDEO_REFERENCE' not in text
    (target/'index.html').write_text(text,'utf8')
    print(target,len(data),sum('combined' in x for x in data),sum(len(x.get('photos',[])) for x in data))

make()
if '--local' in sys.argv:
    make(True)
