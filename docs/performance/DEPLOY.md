# Privátní sestavení webové hry

Výchozí HTML funguje samostatně po otevření v lokálním prohlížeči s WebGL 2. Balíček Web obsahuje samostatné index.html a verzovaný skript. Distribuční složka neobsahuje zdrojové archivy, soukromé snímky ani klíče. Kontrola při balení vyžaduje shodu všech zabalených dat s V0.9.4. Licence geodat viz LICENSES.md v balíčku.

## Zkouška a nasazení

1. Rozbal webový ZIP do soukromé složky a spusť z ní `python -m http.server 8987 --bind 127.0.0.1`. Otevři `http://127.0.0.1:8987/`. Základní server poskytuje nekomprimovaný JavaScript. Pro vydání zapni HTTPS a kompresi na serveru.
2. Servíruj index.html s `Content-Type: text/html; charset=utf-8` a revalidací po každém nasazení. JavaScript s hashem v názvu může mít `Cache-Control: public, max-age=31536000, immutable`. Při požadavku s `Accept-Encoding: gzip` může server obsloužit stejnou adresu z přiloženého souboru .js.gz s `Content-Encoding: gzip`, `Content-Type: text/javascript; charset=utf-8` a `Vary: Accept-Encoding`. Ostatním klientům ponech nekomprimovaný skript. Příklad pro nginx v existujícím HTTPS virtuálním serveru:

   ```nginx
   location = /index.html {
       add_header Cache-Control "no-cache";
   }
   location ~ "^/game-[0-9a-f]{12}\.js$" {
       gzip_static on;
       gzip_vary on;
       add_header Cache-Control "public, max-age=31536000, immutable";
   }
   ```

3. Ověř v nástrojích pro vývojáře úspěšný přenos indexu a skriptu, typ odpovědi a případnou kompresi. Hra si poté dekóduje sektory na pozadí z jediného skriptu. Vykreslený svět po dokončení načtení nepotřebuje síť. Pro první spuštění bez sítě slouží offline HTML.
4. Uložená procházka sdílí klíč s V0.9.4 na stejném originu. Přechod mezi lokálním souborem, testovacím serverem nebo jinou doménou znamená jiné úložiště. Ověř povolení místního úložiště a WebGL 2. Pokud hostuješ v iframe, jeho nastavení musí podle použité funkce povolit skripty, vlastní origin úložiště, Pointer Lock a fullscreen. Přímé otevření stránky na HTTPS zjednodušuje test.
5. Před veřejným vydáním potvrď s autorem souhlas a práva k distribuci konkrétního balíčku. Zachovej viditelnou atribuci ČÚZK a OpenStreetMap a zpřístupni odpovídající odvozenou databázi za podmínek ODbL. Prověř `Geo/Processed/strancice_osm.gpkg`, odvozené linie a způsob distribuce s vlastníkem projektu. Vypni výpis adresáře serveru a otestuj výslednou URL v aktuálních verzích Chrome, Edge a Firefox. Tato sestava je určená k soukromému testování.
