#!/usr/bin/env python3
"""Referenční interpret konfigurací (ne herní engine): ověří odkazy a přehraje testovací scénáře."""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "Data/LifeSim"


def load(name):
    return json.loads((DATA / f"{name}.json").read_text(encoding="utf-8"))


CFG = {n: load(n) for n in ("scenarios", "households", "npcs", "school_schedule", "jobs", "economy", "shopping",
                            "opening_hours", "family_duties", "relationships", "consequences", "npc_reactions",
                            "test_scenarios")}
DAMAGE = json.loads((ROOT / "Assets/StranciceLife/Damage/damage.json").read_text(encoding="utf-8"))


def minutes(text):
    h, m = map(int, text.split(":"))
    return 60 * h + m


class Game:
    def __init__(self, scenario):
        self.s = CFG["scenarios"]["scenarios"][scenario]
        self.money, self.earned, self.repair_due, self.flags, self.last = self.s["money_czk"], 0, 0, [], None
        self.npc = {k: {"trust": v["trust"], "mood": 0, "memories": [], **v} for k, v in CFG["npcs"]["npcs"].items()}
        self.car = {k: 100 for k in DAMAGE["parts"] if "health" in DAMAGE["parts"][k]}
        self.log = []

    def apply(self, event, scale=1.0):
        rule = CFG["consequences"]["events"][event]
        model = CFG["relationships"]["model"]
        for key, (trust, mood) in rule["npcs"].items():
            npc = self.npc[key]
            repeats = sum(m == event for m in npc["memories"])
            factor = scale * min(1 + repeats * model["repeat_multiplier"]["per_recent_memory"],
                                 model["repeat_multiplier"]["max"])
            if trust < 0:
                factor *= npc["temper"]
            npc["trust"] = min(100, max(0, round(npc["trust"] + trust * factor, 1)))
            npc["mood"] = min(100, max(-100, round(npc["mood"] + mood * factor, 1)))
            npc["memories"].append(event)
            reaction = next((r for r in CFG["npc_reactions"]["reactions"]
                             if r["event"] == event and r["role"] == npc["role"] and npc["trust"] >= r["trust_at_least"]), None)
            if reaction:
                self.log.append(f"{key}: „{reaction['line']}“")
        self.flags += [f for f in rule.get("flags", []) if f not in self.flags]
        self.money -= rule.get("fine_czk_game", 0)

    def open_now(self, place, day, time):
        hours = CFG["opening_hours"]["places"].get(place)
        spans = hours["weekly"][day] if hours else CFG["opening_hours"]["fallback_game"]
        return any(minutes(a) <= minutes(time) < minutes(b) for a, b in spans)

    def step(self, st):
        kind = st["event"]
        self.last = "ok"
        if kind == "arrive_home":
            curfew = self.s["curfew"]
            if curfew is None:
                return
            away_day = st.get("away_day", 0)
            arrival_day = st.get("arrival_day", away_day)
            late = (arrival_day - away_day) * 1440 + minutes(st["time"]) - minutes(curfew)
            if late > 0:
                self.apply("came_home_late", min(math.ceil(late / 30), CFG["consequences"]["events"]["came_home_late"]["max_scale"]))
            else:
                self.apply("kept_curfew")
        elif kind == "school_day":
            if st["arrival"] is None:
                self.apply("skipped_school")
        elif kind == "work_day":
            job = CFG["jobs"]["jobs"][self.s["job"]]
            if st["arrival"] is None:
                self.apply("missed_work")
            else:
                length = minutes(job["shift"]["end"]) - minutes(st["arrival"]) - job["shift"]["unpaid_break_min"]
                self.earned += round(max(0, length) / 60 * job["wage_czk_hour"] * CFG["jobs"]["net_pay_factor"])
        elif kind == "crash":
            part = DAMAGE["parts"][st["part"]]
            loss = min(100, max(0, (st["delta_v_kmh"] - 8) * 2.2))
            previous = self.car[st["part"]]
            self.car[st["part"]] = round(max(0, previous - loss), 1)
            loss = previous - self.car[st["part"]]
            self.repair_due += round(part["repair_full_czk_game"] * loss / 100)
            self.apply("damaged_family_car" if self.s["age"] < 18 else "damaged_car")
            if not self.s["driving_licence"] and st.get("detected"):
                self.apply("driving_without_licence_detected")
        elif kind == "break_up":
            if not self.s["romance_enabled"]:
                self.last = "not_available"
            else:
                self.apply("ended_partnership")
        elif kind == "buy":
            shop, item = CFG["shopping"]["shops"][st["shop"]], CFG["shopping"]["items"][st["item"]]
            if not self.open_now(st["shop"], st["day"], st["time"]):
                self.last = "closed"
            elif st["item"] not in shop["sells"]:
                self.last = "not_sold"
            elif self.s["age"] < item["min_age"]:
                self.last = "age_restricted"
            elif self.money < item["price_czk"]:
                self.last = "no_money"
            else:
                self.money -= item["price_czk"]
                self.apply("bought_goods")
        elif kind == "ride":
            price = CFG["economy"]["expenses_czk"]["train_ticket_prague" if st["mode"] == "train" else "bus_ticket"]
            self.money -= price
            self.apply("used_transport")
        elif kind == "police_check":
            if not st.get("detected", True):
                self.last = "undetected"
            else:
                self.apply(st["consequence"])
                extra = st.get("extra_fine", 0)
                if extra:
                    self.money -= extra

    def value(self, path):
        head, _, key = path.partition(".")
        if head in ("trust", "mood"):
            return self.npc[key][head]
        if head == "memories":
            return len(self.npc[key]["memories"])
        if head == "car":
            return self.car[key]
        return {"money": self.money, "earned": self.earned, "repair_due": self.repair_due, "flags": self.flags,
                "last_result": self.last}[head]


def references():
    ids = {p["id"] for p in json.loads((ROOT / "Geo/RealLocations/locations.json").read_text(encoding="utf-8"))["locations"]}
    spawns = {s["id"] for s in json.loads((ROOT / "Geo/RealLocations/spawn_points.json").read_text(encoding="utf-8"))["spawns"]}
    errors = []

    def walk(node, path):
        if isinstance(node, dict):
            for k, v in node.items():
                if k in ("location_id", "shop", "stop") and v not in ids:
                    errors.append(f"{path}.{k}: neznámé místo {v}")
                walk(v, f"{path}.{k}")
        elif isinstance(node, list):
            for v in node:
                walk(v, path)

    for name, data in CFG.items():
        walk(data, name)
    errors += [f"shopping: {i}" for i in CFG["shopping"]["shops"] if i not in ids]
    errors += [f"opening_hours: {i}" for i in CFG["opening_hours"]["places"] if i not in ids]
    npcs, homes = set(CFG["npcs"]["npcs"]), CFG["households"]["households"]
    for key, s in CFG["scenarios"]["scenarios"].items():
        if s["spawn"] not in spawns:
            errors.append(f"{key}: neznámý spawn")
        if s["household"] and s["household"] not in homes:
            errors.append(f"{key}: neznámá domácnost")
        if s["job"] and (s["job"] not in CFG["jobs"]["jobs"] or s["age"] < CFG["jobs"]["jobs"][s["job"]]["min_age"]):
            errors.append(f"{key}: neplatná práce")
        if s["age"] < 18 and (s["romance_enabled"] or s["driving_licence"]):
            errors.append(f"{key}: nezletilý nesmí mít romantické vztahy ani řidičské oprávnění")
    for key, h in homes.items():
        errors += [f"{key}: neznámá osoba {m}" for m in h["members"] if m not in npcs]
        if not (ROOT / f"Assets/StranciceLife/Interiors/{h['interior']}/{h['interior']}.glb").exists():
            errors.append(f"{key}: chybí interiér")
    for event, rule in CFG["consequences"]["events"].items():
        errors += [f"{event}: neznámá osoba {n}" for n in rule["npcs"] if n not in npcs]
    for duty in CFG["family_duties"]["duties"]:
        if duty["npc"] not in npcs:
            errors.append(f"{duty['id']}: neznámá osoba")
    return errors


def main():
    failures = references()
    ops = {"<": lambda a, b: a < b, ">": lambda a, b: a > b, "==": lambda a, b: a == b, "contains": lambda a, b: b in a}
    results = []
    for test in CFG["test_scenarios"]["tests"]:
        game = Game(test["scenario"])
        for st in test["steps"]:
            game.step(st)
        bad = [f"{p} {op} {want} (je {game.value(p)})" for p, (op, want) in test["expect"].items()
               if not ops[op](game.value(p), want)]
        failures += [f"{test['id']}: {b}" for b in bad]
        results.append((test["id"], not bad, game.log[:2]))
    for name, ok, log in results:
        print("OK  " if ok else "FAIL", name, " | ".join(log))
    print(f"{len(results)} scénářů, {len(failures)} chyb")
    for f in failures:
        print(" -", f)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
