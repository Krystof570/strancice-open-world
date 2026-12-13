"""Ručně sestavené rešeršní záznamy (přístup 2026-12-12). Jediný zdroj pravdy pro build_locations.py.

Do záznamů se nepřebírají telefony, e-maily ani jména fyzických osob.
Herní interakce a pracovní role jsou návrhy hry, ne nabídky skutečných subjektů.
"""
ACCESSED = "2026-12-12"
DAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]


def week(mf=None, sat=None, sun=None, **over):
    out = {d: (mf or []) for d in DAYS[:5]}
    out["sat"], out["sun"] = sat or [], sun or []
    out.update(over)
    return out


def span(*pairs):
    return [list(p) for p in pairs]


F = "https://www.firmy.cz/detail/"
FE = "https://en.firmy.cz/company/"
LIST_SHOPS = "https://www.firmy.cz/Obchody-a-obchudky/kraj-stredocesky/praha-vychod/4208-strancice"
LIST_FOOD = "https://www.firmy.cz/Restauracni-a-pohostinske-sluzby/kraj-stredocesky/praha-vychod/4208-strancice"
LIST_OFFICE = "https://www.firmy.cz/Instituce-a-urady/kraj-stredocesky/praha-vychod/4208-strancice"
LIST_SERV = "https://en.firmy.cz/Trades-and-services/kraj-stredocesky/praha-vychod/4208-strancice"
LIST_ALL = "https://www.firmy.cz/kraj-stredocesky/praha-vychod/4208-strancice"

# (klíč, název, kategorie, adresa, lat, lon, url, extra)
WEB = [
 ("billa", "BILLA", "grocery", "Revoluční 593", 49.946369, 14.669911, FE + "13150502-billa-strancice.html",
  dict(hours=week(span(("07:00", "21:00")), span(("07:00", "21:00")), span(("08:00", "21:00"))),
       services=["potraviny", "platba kartou", "cashback", "stravenky"], inter=["nakoupit", "zaplatit u pokladny"],
       jobs=["prodavač/ka", "doplňování zboží"], osm=("way", "589071096"), flags=["business"])),
 ("potraviny-bala", "Potraviny BALA", "grocery", "Revoluční 22", 49.948715, 14.677815, F + "14021393-potraviny-bala-strancice.html",
  dict(hours=week(span(("06:00", "20:00")), span(("07:00", "20:00")), span(("07:00", "20:00"))),
       services=["potraviny", "čerstvé pečivo", "výdej zásilek (Balíkovna)"], inter=["nakoupit", "vyzvednout balík"],
       jobs=["brigáda za pultem"], web="mojebala.cz", flags=["business"], note="Kopie stránky ze dne 2026-12-10.")),
 ("kamil-potraviny", "Kamil Potraviny", "grocery", "Průmyslová 272", 49.950207, 14.678775, F + "13553070-kamil-potraviny-strancice.html",
  dict(hours=week(span(("06:00", "20:00")), span(("07:00", "19:00")), span(("07:00", "19:00"))),
       services=["smíšené zboží", "výdej zásilek DPD a PPL"], inter=["nakoupit", "vyzvednout balík"],
       jobs=["brigáda za pultem"], flags=["business"], note="Zdroj uvádí denní rozpis s letopočtem 2025, může být zastaralý.", hconf="low")),
 ("benea", "Pekařství a cukrárna BENEA", "bakery", "Ulička 165", 49.948921, 14.678067, FE + "13920285-pekarstvi-a-cukrarna-benea-strancice.html",
  dict(hours=week(span(("06:00", "18:00"))), services=["pečivo", "cukrářské výrobky", "mléčné výrobky", "nápoje"],
       inter=["koupit svačinu", "koupit pečivo"], jobs=["prodavač/ka v pekárně"], flags=["business"],
       extra_src=["https://www.zivefirmy.cz/benea-strancice_f1551528"], hconf="medium")),
 ("u-milotu", "Restaurace U Milotů", "restaurant", "Ulička 165", 49.948989, 14.677870, FE + "13082402-restaurace-u-milotu-strancice.html",
  dict(hours=week(span(("10:30", "22:00")), span(("11:00", "24:00")), span(("11:00", "22:00")), fri=span(("10:30", "24:00"))),
       services=["restaurace", "zahrádka", "dětský koutek", "Wi-Fi", "platba jen hotově"], inter=["dát si oběd", "sejít se s přáteli"],
       jobs=["číšník/servírka", "pomocná síla v kuchyni"], web="www.umilotu.cz", flags=["business"])),
 ("cukrarna-u-moucku", "Cukrárna U Moučků", "cafe", "Revoluční 383", 49.949243, 14.678418, FE + "13110491-cukrarna-u-moucku-strancice.html",
  dict(hours=week(None, span(("10:00", "17:00")), span(("10:00", "17:00")), thu=span(("10:00", "17:00")), fri=span(("10:00", "17:00"))),
       services=["cukrárna", "venkovní sezení", "bezbariérově", "jen hotově"], inter=["dát si zákusek", "posedět s někým"],
       jobs=["brigáda v cukrárně"], flags=["business"])),
 ("kebab", "Kebab Strančice", "fast_food", "Zahradní 572", 49.948107, 14.675540, FE + "13653107-kebab-strancice-strancice.html",
  dict(services=["kebab"], inter=["koupit jídlo s sebou"], jobs=["obsluha"], flags=["business"])),
 ("bistro-golf", "Bistro golf Strančice", "fast_food", "Hrdinů", 49.950768, 14.679600, F + "13501488-bistro-golf-strancice-strancice.html",
  dict(services=["bistro"], inter=["občerstvit se"], flags=["business"], src=LIST_FOOD, addr_conf="low")),
 ("tabak-valmont", "Tabák Valmont", "tobacco", "Revoluční 593", 49.946379, 14.669911, "https://www.zivefirmy.cz/tabak-valmont-strancice_f1618032",
  dict(hours=week(span(("07:00", "12:30"), ("13:00", "21:00")), span(("08:00", "12:30"), ("13:00", "21:00")), span(("08:00", "12:30"), ("13:00", "21:00"))),
       hconf="low", note="Zdroj si u soboty odporuje (uvádí i 'Zavřeno'). Zboží omezené věkem se studentovi neprodává.",
       services=["trafika"], inter=["koupit noviny", "koupit jízdenku (herní návrh)"], flags=["business"])),
 ("lekarna", "Lékárna U bílého lva (OOVL)", "pharmacy", "náves Četníka J. Bojase 541", 49.948208, 14.678105, FE + "12796432-oovl-l-u-bileho-lva-strancice.html",
  dict(hours=week(span(("08:00", "16:00")), wed=span(("12:00", "18:00"))), services=["léky", "půjčovna kojeneckých potřeb"],
       inter=["vyzvednout léky"], jobs=["skladník/ce"], flags=["business", "public_service"])),
 ("prakticky-lekar", "Ordinace praktického lékaře (budova OÚ)", "health", "Revoluční 383", 49.949152, 14.678181, F + "389369-ordinace-praktickeho-lekare-v-budove-ou-strancice.html",
  dict(hours=week(None, mon=span(("11:00", "16:00")), tue=span(("08:00", "13:00")), wed=span(("13:00", "18:00")), thu=span(("08:00", "13:00")), fri=span(("08:00", "13:00"))),
       services=["praktický lékař pro dospělé", "odběry", "EKG", "očkování"], inter=["jít na prohlídku", "získat neschopenku (herní návrh)"],
       flags=["public_service"])),
 ("stomatologie", "Stomatologická ordinace", "health", "Revoluční 383", 49.949152, 14.678181, F + "13594825-mddr-eliska-balakova-stomatologicka-ordinace-strancice.html",
  dict(services=["zubní ošetření", "dentální hygiena"], inter=["jít k zubaři"], flags=["public_service"],
       note="Jméno poskytovatele z názvu ordinace se do herních dat nepřebírá. Kopie stránky ze dne 2026-10-27.")),
 ("obecni-urad", "Obecní úřad Strančice", "townhall", "Revoluční 383", 49.949152, 14.678181, F + "354022-strancice-obecni-urad-strancice.html",
  dict(hours=week(None, mon=span(("07:00", "11:30"), ("12:30", "18:00")), wed=span(("07:00", "11:30"), ("12:30", "17:00"))),
       services=["úřad", "Czech POINT", "úřední deska"], inter=["vyřídit doklady", "zaplatit poplatek"], jobs=["referent/ka (herní návrh)"],
       web="www.strancice.cz", osm=("node", "3718216836"), flags=["public_service"])),
 ("posta", "Česká pošta Strančice", "post", "Revoluční 383", 49.949153, 14.678176, "https://www.zivefirmy.cz/ceska-posta-strancice_f356385",
  dict(hours=week(None, mon=span(("10:00", "12:00"), ("13:00", "18:00")), tue=span(("08:00", "12:00"), ("13:00", "16:00")), wed=span(("10:00", "12:00"), ("13:00", "18:00")),
                  thu=span(("08:00", "12:00"), ("13:00", "16:00")), fri=span(("08:00", "12:00"), ("13:00", "16:00"))),
       services=["pošta"], inter=["poslat dopis", "vyzvednout zásilku"], jobs=["doručovatel/ka"], osm=("node", "3718216834"), flags=["public_service"])),
 ("knihovna", "Místní knihovna Strančice", "library", "Revoluční 383", 49.949154, 14.678182, FE + "2361260-mistni-knihovna-strancice-strancice.html",
  dict(services=["knihovna"], inter=["půjčit knihu", "učit se"], osm=("node", "3718216835"), flags=["public_service"])),
 ("zs-emila-kolbena", "Základní škola Emila Kolbena", "school", "Revoluční 170", 49.947003, 14.674982, F + "359481-zakladni-skola-emila-kolbena-strancice.html",
  dict(services=["základní škola", "jídelna", "družina", "klub"], inter=["jít na vyučování", "oběd v jídelně"],
       jobs=["učitel/ka", "školník", "kuchař/ka"], web="www.skolastrancice.cz", ruian="14545942", flags=["public_service"],
       note="Rozvrh ve hře je fiktivní. Budova dle Geo/config/landmarks.json.")),
 ("materska-skola", "Mateřská škola Strančice", "kindergarten", "Ke Školce 235", 49.947984, 14.685682, F + "435433-materska-skola-strancice-strancice.html",
  dict(hours=week(span(("07:00", "17:00"))), services=["mateřská škola"], inter=["vyzvednout sourozence/dítě"], jobs=["učitel/ka MŠ"],
       web="www.msstrancice.cz", flags=["public_service"])),
 ("zs-vsestary", "Základní škola Všestary", "school", "Hrdinů 175", 49.951920, 14.683372, LIST_OFFICE,
  dict(services=["základní škola"], flags=["public_service"], addr_conf="medium")),
 ("tj-sokol", "TJ Sokol Strančice — sokolovna", "sport", "Sokolská 38", 49.948933, 14.677135, LIST_OFFICE,
  dict(services=["tělocvična", "spolková činnost"], inter=["jít na trénink", "kulturní akce"], jobs=["trenér/ka (brigáda)"],
       flags=["public_service"], ruian="14544661", note="Sokolovna (budova) dle landmarks.json / OSM 86126644.")),
 ("autoservis-voboril", "Autoservis Vobořil", "auto_service", "K Měnírně 542", 49.951543, 14.666947, "https://www.zivefirmy.cz/autoservis-voboril_f1798250",
  dict(hours=week(span(("08:00", "12:00"), ("13:00", "17:00"))), services=["servis", "diagnostika", "karosárna", "odtah nonstop", "autosklo", "pneuservis", "příprava na STK"],
       inter=["nechat opravit auto", "zavolat odtah"], jobs=["pomocný mechanik", "řidič odtahu"], flags=["business", "employer"])),
 ("pneuservis-jasek", "Pneuservis Jásek", "tyre_service", "Průmyslová 50", 49.950550, 14.676128, F + "2010196-pneuservis-jasek-strancice.html",
  dict(hours=week(span(("08:00", "12:00"), ("13:00", "17:00")), fri=span(("08:00", "12:00"), ("13:00", "15:30"))),
       services=["pneuservis", "prodej pneumatik", "rovnání disků"], inter=["přezout auto", "opravit defekt"], jobs=["pomocník v pneuservisu"],
       flags=["business", "employer"])),
 ("leseni", "Leseni.cz", "industry", "Průmyslová 50", 49.950550, 14.676127, LIST_SHOPS,
  dict(services=["lešení — prodej a půjčovna"], jobs=["skladník", "montážník (brigáda)"], flags=["business", "employer"])),
 ("energy-service", "Energy service", "industry", "Průmyslová 217", 49.951332, 14.675839, LIST_SERV,
  dict(services=["elektro revize"], jobs=["technik (herní návrh)"], flags=["business", "employer"])),
 ("arplus", "Arplus.cz", "retail_other", "Průmyslová 395", 49.951290, 14.675106, LIST_ALL,
  dict(services=["náhradní díly a autodoplňky"], inter=["koupit díly"], jobs=["prodejce dílů"], flags=["business", "employer"])),
 ("techgreen", "TechGreen", "services", "Aloise Nováka 11", 49.947678, 14.678052, LIST_SERV,
  dict(services=["servis zahradní a komunální techniky"], jobs=["servisní technik"], flags=["business", "employer"])),
 ("pkit", "PKIT Praha", "industry", "náměstí Emila Kolbena 461", 49.948536, 14.678743, LIST_ALL,
  dict(services=["průmyslové lakování"], jobs=["lakýrník (herní návrh)"], flags=["business", "employer"])),
 ("studio-endzi", "Studio EnDží", "services", "náměstí Emila Kolbena 476", 49.948738, 14.678567, LIST_SERV,
  dict(services=["masáže"], flags=["business"])),
 ("zemedelsky-podnik", "Agrochemický podnik Mstětice (Strančice)", "industry", "Rudé armády 277", 49.953243, 14.666600, LIST_SHOPS,
  dict(services=["zemědělské komodity"], jobs=["sezónní pracovník"], flags=["business", "employer"])),
 ("calypso", "Klub sportovního tance Calypso", "sport", "K Měnírně 424", 49.949947, 14.666734, LIST_OFFICE,
  dict(services=["taneční klub"], inter=["taneční lekce"])),
 ("atelier-drevostavby", "Dřevostavby levně (PMW Group)", "industry", "Na Vráž 554", 49.944515, 14.681613, LIST_SERV,
  dict(services=["dřevostavby"], jobs=["pomocný tesař"], flags=["business", "employer"])),
 # mimo herní čtverec — evidováno pro úplnost, do mapy se neumisťuje
 ("betonarna-cemex", "Betonárna Strančice (Cemex)", "industry", "Svojšovice 27", 49.954384, 14.662726, LIST_SHOPS,
  dict(services=["beton, písek, štěrk"], jobs=["řidič", "obsluha betonárny"], flags=["business", "employer"])),
 ("viet-thai", "Viet Thai Chuť", "restaurant", "Všechromy 58", 49.948189, 14.654844, LIST_FOOD, dict(flags=["business"])),
 ("restaurace-ahv", "Restaurace AHV", "restaurant", "Svojšovice 40", 49.955994, 14.662504, LIST_FOOD, dict(flags=["business"])),
]
