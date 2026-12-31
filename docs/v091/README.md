# Strančice Online V0.9.1

Stabilní webový bod obnovení. Sloučení 94b4fd4 a 5ea4048 zachovává historii obou prací. Recept používá původní generátor RC včetně 12 individuálních budov, terénu, plotů a osvětlení. Následně přepočítá pokrytí na tomto terénu. Při sestavení se souborem V086 byla ověřena přesná rovnost dat všech polygonů, buněk podloží, půdorysů, výtahů, železnice a jízdní trasy. Shader ponechává stavební sloty 42–48 a používá 49–53 pro nové povrchy. Staré vykreslení dvou parkovišť 18 mm nad povrchem je vyřazené. Obrysy z RC se s novou souvislou plochou shodují až na přibližně 0,27 m² okrajů z 2 211 m². Vjezd neblokují čtyři dřívější odhadnuté plotové díly.

## Ověření

- [Geometrie](geometrie.txt) a [441 sektorů](sektory.csv). Z 206 538,57 na 214 109,49 m² v polygonální vrstvě, rozdíl 7 570,91 m². Nejde o čistý přírůstek oproti každému dříve nakreslenému statickému povrchu. Kontrola 1 048 821 trojúhelníků, 188 896 přímých porovnání podkladu s výškou, bez překročení 12 mm. Průjezdný obrys bez zásahu v obou LOD, 2 858 poloh na hlavní trase. Vedlejší koleje nebyly projety.
- [22 tras](auta.txt) a [ovládání](hrani.txt). V prohlížeči prošly chůze, mapa, uložení a obnova, auto s pohledem řidiče a jižní výtah oběma směry.
- [Provoz S9](vlak.txt) a [čtyři režimy simulace](train.txt). Všech šest dveří a oba obraty. U jízdního testu jsou zrychlené kroky simulace a omezená četnost vykreslování. [Neupravené HTML](profily.txt) prošlo i offline zkouškou profilů, počasí a odjezdu vlaku. Použit Chromium a SwiftShader na Linuxu, bez měření herního FPS na GPU. Přenos HTML při testech přes místní server nebo lokálně obslouženou adresu, síť po načtení vypnutá.
- [Kontrola původních 31 skupin](kontrola-31.csv) zachytila 20 kolizí a 9 výškových upozornění. Dvě hodnoty pod prahem nejsou důkazem fyzické opravy. Poloha nástupiště, lávky a země se musí posuzovat podle výškové úrovně.

[Stanice](obrazy/prijezd.jpg) · [Koleje](obrazy/koleje.jpg) · [Ke Školce](obrazy/zatacka.jpg) · [P+R](obrazy/parkoviste.jpg) · [Kabina auta](obrazy/auto.jpg) · [Výtah](obrazy/vytah-nahore.jpg) · [S9](obrazy/odjezd-j.jpg)

## Reprodukce

Z kořene projektu se závislostmi [RC](../../Tools/Blender/Playable/v09/README.md) a [V086](../../Tools/Blender/Playable/v086/README.md), s V083 v Saved/Review a pro kontrolu shody také V086. Lokální export RC vznikl z uvedeného commitu. Jeho SHA-256 byl 48e1bd38c34ad5f4be4749341a4be354f916e9a59247da6c551d1caf18cb45aa, odlišný od původního balíčku RC. Výsledky níže se vztahují k [místnímu sestavení](SHA256.txt). Příčinu binárního rozdílu RC bez původního HTML nelze spolehlivě určit.

```sh
P=Tools/Blender/Playable
python "$P/v09/build.py"
python "$P/v091/build.py"
for t in logic browser shots; do bash "$P/v091/regression.sh" 091 Saved/Review/qa091 "$t"; done
```

Hra obsahuje zpracovaná data © ČÚZK a © OpenStreetMap contributors (ODbL). Fotografie a videa nejsou v galerii ani ve hře.
