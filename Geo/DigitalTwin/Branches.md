# Stav při převzetí 14. 12. 2026

GitHub Compare vůči `ff8eedf3`. Sloupec navíc uvádí počet commitů pouze na kontrolované větvi. Sloupec chybí počítá commity pouze na výchozí větvi. Historie sama neurčuje shodu souborů.

| Větev | Revize | Navíc | Chybí |
|---|---|---:|---:|
| `claude/real-strancice` | `df05b5f7` | 4 | 25 |
| `codex/first-playable` | `9dbf688b` | 0 | 50 |
| `codex/v042-ue59` | `dcc5a14c` | 0 | 41 |
| `codex/v043-complete-world` | `11d8ab33` | 0 | 31 |
| `codex/v05-living-world` | `dccd8c70` | 0 | 28 |
| `codex/v06-life-simulation` | `e64706d2` | 0 | 17 |
| `codex/v061-complete-integration` | `e80af9b6` | 0 | 7 |
| `codex/v07-advanced-living-world` | `0fe17ad8` | 0 | 4 |
| `codex/visual-integration` | `588f052e` | 0 | 46 |
| `main` | `d5d86c79` | 0 | 54 |
| `work/complete-world` | `c28d4de1` | 0 | 41 |
| `work/environment-expansion` | `61c8efa4` | 0 | 48 |
| `work/geodata-foundation` | `b03b8f27` | 0 | 53 |
| `work/v05-living-assets` | `60db6766` | 14 | 31 |
| `work/v07-realistic-strancice` | `d2e984b9` | 0 | 4 |
| `work/v075-realistic-digital-twin` | `ff8eedf3` | 0 | 0 |
| `work/visual-quality` | `8857fcdd` | 0 | 49 |

Obě větve V0.7 jsou v předcích. U starší větve `work/v05-living-assets` se katalog, generátor katalogu i šest dotčených náhledů poškození z posledního commitu shodují po bajtech. Plošné sloučení starších verzí by ohrozilo novější integraci. Kontrola není porovnáním každé binární položky.

Z `claude/real-strancice` se přebírají data míst, lokální mapa, generátory a otevírací doby. Zůstává projektová zpráva o testování a integrační test upravený přímo ve zdrojích. Zachováno všech 118 dosavadních kotev beze změny. Jediná změna souřadnic existujícího katalogového bodu je `str-stomatologie` (asi 0,42 m v půdorysu podle novějšího záznamu). Nejde o pohyb budovy ani jejího vstupu. 78 z 87 míst má příznak uvnitř výřezu. Polohy vchodů jsou návrhy.
