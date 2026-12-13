#!/usr/bin/env python3
"""LOCATION_MANIFEST.md z locations.json."""
import json

import geo

data = json.loads((geo.ROOT / "Geo/RealLocations/locations.json").read_text(encoding="utf-8"))
rows = ["# Manifest skutečných míst", "",
        f"Generováno z `Geo/RealLocations/locations.json` (rešerše {data['accessed']}, bez terénní kontroly). "
        "Jistota: high = autoritativní otevřená data nebo dva shodné zdroje, medium = jeden veřejný zdroj. "
        "Seznam není úplný. Vstupy a vnitřní body jsou pouze návrhy.", "",
        "| ID | Název | Kategorie | Adresa | RÚIAN | Poloha | Otevírací doba | V mapě |",
        "|---|---|---|---|---|---|---|---|"]
for p in data["locations"]:
    address = (p["address"]["value"] or "—").split(",")[0]
    hours = p["opening_hours"]["confidence"] if p["opening_hours"]["weekly"] else "—"
    rows.append(f"| `{p['id']}` | {p['name']} | {p['category']} | {address} | {p['building']['ruian_id'] or '—'} | "
                f"{p['wgs84']['confidence']} | {hours} | {'ano' if p['in_game_map'] else 'ne'} |")
(geo.ROOT / "LOCATION_MANIFEST.md").write_text("\n".join(rows) + "\n", encoding="utf-8")
print(len(data["locations"]), "řádků")
