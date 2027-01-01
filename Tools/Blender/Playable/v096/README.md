# Strančice Online V0.9.6 DEV

První sada změn se zaměřuje na signalizaci silničních vozidel. Vychází z offline sestavení V0.9.5 a používá stejná data mapy i uloženého postupu.

- **U** zapíná levou směrovku, **I** pravou a **B** výstražná světla. Opětovný stisk příslušná světla vypne. Směrovka se vypne i po projetí zatáčky a narovnání řízení.
- Vozidla před zatáčkou vyhodnocují směr podle svého plánovaného průběhu jízdy. Autobus signalizuje brzdění i stání na zastávce. Zaparkované vozidlo má při vycouvávání výstražná a couvací světla.
- Autobusy v dohledu sdílejí jedno vykreslovací volání. Přidaná světla používají stávající scénu včetně okolního osvětlení, deště a mlhy.

Z kořene repozitáře po sestavení V0.9.5 spusť

```sh
python Tools/Blender/Playable/v096/build.py
node Tools/Blender/Playable/v096/check.cjs
node Tools/Blender/Playable/v093/traffic.cjs V096
node Tools/Blender/Playable/v086/regress.cjs Saved/Review/rides095.json V095 V096
node Tools/Blender/Playable/v09/qa.cjs Saved/Review/Strancice_V096.html
```

Spustitelný soubor je `Saved/Review/Strancice_V096.html`. Prohlížečový test ověřuje ovládání v herní scéně a ukládá snímek sepnutých brzdových a výstražných světel ve složce `Saved/Review/qa096`. Dopravní test zkouší parkovací manévr a obě autobusové linky. Úplná V0.9.6 má ještě před sebou ověření předností na konkrétních křižovatkách a denních tras cestujících.

## Ověřený stav

- V herní scéně prošlo zapínání obou směrovek a výstražných světel, blikání, brzdění, couvání a vystoupení z auta.
- Prošlo všech 22 tras jízdy, parkovací manévr oběma směry a všechny zastávky obou autobusových linek. V prohlížeči prošla také 35metrová jízda přes přejezd na Hrdinů.
- V hardwarově akcelerovaném prohlížeči prošlo všech pět grafických profilů s různým počasím, myš, minimapa, všech 79 startovních míst a čtyři výtahy oběma směry.
- CityElefant projel oběma směry s cestujícím. Prošel výstup na nástupiště, přechod mezi vozy a patry i kontrola závor. Samostatná kontrola vyhodnotila 8 573 vzorků sběrače a 30 514 vzorků pohybu při výměně cestujících.
