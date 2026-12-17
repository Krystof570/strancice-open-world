#!/usr/bin/env python3
"""Geometrická kontrola kamer z výšky očí bez Blenderu: kamera nesmí stát ve stěně, příčce ani nábytku
(kolize z exportovaného JSON, odstup .3 m) a nesmí mít nábytek blíž než 1 m uvnitř zorného pole."""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rooms import EYE, ROOMS  # noqa: E402

ROOT = Path(__file__).resolve().parents[2] / "Assets/StranciceLife/Interiors"
MARGIN, NEAR = .3, 1.0


def blocked(px, py, pz, colliders, margin):
    return [c["name"] for c in colliders if abs(px - c["center"][0]) < c["size"][0] / 2 + margin
            and abs(py - c["center"][1]) < c["size"][1] / 2 + margin and pz < c["center"][2] + c["size"][2] / 2]


def main():
    errors = 0
    for key, views in EYE.items():
        spec = ROOMS[key]
        meta = json.loads((ROOT / key / f"{key}.json").read_text(encoding="utf-8"))
        cols = [c for c in meta["colliders"] if c["center"][2] + c["size"][2] / 2 > .3 or "partition" in c["name"]]
        for name, ((x, y, z), (tx, ty, tz)) in views.items():
            problems = []
            if not (MARGIN < x < spec["w"] - MARGIN and MARGIN < y < spec["d"] - MARGIN):
                problems.append("u vnější stěny")
            problems += [f"v {n}" for n in blocked(x, y, z, cols, MARGIN)]
            yaw = math.atan2(ty - y, tx - x)
            for c in cols:  # vysoký nábytek (nad 1 m) bližší než NEAR m uvnitř zorného pole (hfov 94°) by zakryl záběr
                nx = min(max(x, c["center"][0] - c["size"][0] / 2), c["center"][0] + c["size"][0] / 2)
                ny = min(max(y, c["center"][1] - c["size"][1] / 2), c["center"][1] + c["size"][1] / 2)
                dist = math.hypot(nx - x, ny - y)
                if dist < NEAR and c["center"][2] + c["size"][2] / 2 > 1.0 and "window" not in c["name"]:
                    off = abs((math.atan2(ny - y, nx - x) - yaw + math.pi) % (2 * math.pi) - math.pi)
                    if dist < .01 or off < math.radians(50):
                        problems.append(f"{c['name']} {dist:.2f} m v záběru")
            print(("CHYBA " if problems else "ok    ") + f"{key}/{name}", "; ".join(problems))
            errors += bool(problems)
    return errors


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
