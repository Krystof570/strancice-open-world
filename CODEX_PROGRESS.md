# Codex — V0.4.2 a UE 5.9.0

## 12. prosince 2026

- Výchozí revize `codex/visual-integration` je `588f052efd2b4aab09408ea79fe8adb76aef67f0`. Dodávka `work/environment-expansion` je `61c8efa41b71b51aaabfcf6859bb280c9604de58`. Obě revize byly ověřeny na GitHubu a tvoří rodiče integračního commitu.
- Cloud je Linux x86_64. Připojení k uživatelovu Windows PC v této relaci není k dispozici. UE 5.9.0, editor, Unreal Build Tool, Automation Tool, Visual Studio a Windows SDK zde chybí.
- Stav po sloučení: herní zdroje, geodata i zdroje V0.4.2 jsou dostupné v jedné větvi. Nové zdroje se zatím nenačítají v editoru.
- Další krok: připravit profil sestavení pro 5.9.0 a připojit ověřená data V0.4.2 k existující vizuální pipeline.

### Příprava migrace

- Sloučení obou historií je na GitHubu v commitu `ed2c2cf`. Větev `work/complete-world` je samostatná.
- Projekt cílí na asociaci `5.9`. Windows skript vyžaduje `Build.version` 5.9.0 a má samostatný režim kompilace editorového i herního cíle.
- PowerShell 7.6.8 na Linuxu ověřil syntaxi a očekávané odmítnutí běhu mimo Windows. Kompilace a ověření API 5.9.0 čekají na instalaci enginu ve Windows. Cloud proxy odmítla přístup k webu a dokumentaci Epic HTTP 403, takže dostupnost této instalace se zde nepodařilo potvrdit.
- Znovu prošla GIS kontrola, příprava okruhu 493,65 m, geometrická kontrola 12 půdorysů a pěti kolejových úseků, čerstvý reimport 76 FBX v Blenderu a kontrola 12 PNG a osmi WAV.
- Další krok v cloudu: připojit předané vizuální assety k existujícímu importu. Další krok ve Windows: spustit `-CompileOnly` a vyhodnotit oba logy UBT.
