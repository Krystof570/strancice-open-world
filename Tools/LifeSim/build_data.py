#!/usr/bin/env python3
"""Zapíše konfigurace simulace života. Osoby a události jsou fiktivní, lokace skutečné (ID z locations.json)."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "Data/LifeSim"
WEEK = ["mon", "tue", "wed", "thu", "fri"]


def dump(name, data):
    (OUT / name).write_text(json.dumps({"schema_version": 1, "fictional": True, **data}, ensure_ascii=False, indent=1) + "\n",
                            encoding="utf-8")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    places = json.loads((ROOT / "Geo/RealLocations/locations.json").read_text(encoding="utf-8"))["locations"]

    dump("scenarios.json", {"scenarios": {
        "student_15": {"age": 15, "household": "household-student", "spawn": "spawn-student-home", "money_czk": 300,
                       "driving_licence": False, "romance_enabled": False, "school": "school-9a", "job": None,
                       "curfew": "21:30", "transport": ["walk", "bike", "bus", "train"]},
        "adult_30": {"age": 30, "household": "household-adult", "spawn": "spawn-adult-home", "money_czk": 25000,
                     "driving_licence": True, "romance_enabled": True, "school": None, "job": "job-shop-assistant",
                     "curfew": None, "transport": ["walk", "bike", "bus", "train", "car"]},
        "free_life": {"age": 25, "household": None, "spawn": "spawn-free-life", "money_czk": 10000,
                      "driving_licence": True, "romance_enabled": True, "school": None, "job": None, "curfew": None,
                      "transport": ["walk", "bike", "bus", "train", "car"]}}})

    dump("households.json", {"households": {
        "household-student": {"interior": "student_home", "members": ["npc-mother", "npc-father"], "rent_czk_month": 0},
        "household-adult": {"interior": "adult_flat", "members": ["npc-partner"], "rent_czk_month": 14500,
                            "utilities_czk_month": 3800,
                            "moving_out": {"allowed": True, "deposit_months": 2}}}})

    dump("npcs.json", {"npcs": {
        "npc-mother": {"role": "parent", "trust": 70, "temper": 0.9}, "npc-father": {"role": "parent", "trust": 65, "temper": 1.1},
        "npc-friend": {"role": "friend", "trust": 60, "temper": 0.6}, "npc-teacher": {"role": "teacher", "trust": 55, "temper": 0.8},
        "npc-partner": {"role": "partner", "trust": 75, "temper": 1.0}, "npc-boss": {"role": "employer", "trust": 55, "temper": 1.0},
        "npc-police": {"role": "police", "trust": 50, "temper": 0.7}, "npc-mechanic": {"role": "service", "trust": 50, "temper": 0.5}}})

    lesson = [("08:00", "08:45"), ("08:55", "09:40"), ("10:00", "10:45"), ("10:55", "11:40"), ("11:50", "12:35"), ("12:45", "13:30")]
    subjects = {"mon": ["Čeština", "Matematika", "Angličtina", "Dějepis", "Fyzika", "Tělocvik"],
                "tue": ["Matematika", "Přírodopis", "Čeština", "Zeměpis", "Angličtina"],
                "wed": ["Angličtina", "Matematika", "Chemie", "Informatika", "Čeština", "Výtvarná výchova"],
                "thu": ["Čeština", "Fyzika", "Matematika", "Občanská výchova", "Tělocvik"],
                "fri": ["Matematika", "Čeština", "Angličtina", "Hudební výchova"]}
    dump("school_schedule.json", {"note": "fiktivní rozvrh", "schools": {"school-9a": {
        "location_id": "str-zs-emila-kolbena", "lessons": {d: [{"start": a, "end": b, "subject": s} for (a, b), s
                                                              in zip(lesson, subjects[d])] for d in WEEK},
        "late_grace_min": 5, "holidays": "konfigurovat v enginu"}}})

    jobs = {"job-shop-assistant": ("str-billa", "Prodavač/ka", 180, "06:45", "15:15"),
            "job-mechanic-helper": ("str-autoservis-voboril", "Pomocný mechanik", 190, "08:00", "17:00"),
            "job-waiter": ("str-u-milotu", "Číšník/servírka", 165, "10:30", "19:00"),
            "job-baker": ("str-benea", "Prodavač/ka v pekárně", 170, "06:00", "14:30"),
            "job-courier": ("str-posta", "Doručovatel/ka", 175, "08:00", "16:30")}
    dump("jobs.json", {"note": "herní pracovní místa; nejde o nabídky ani mzdy skutečných subjektů",
                       "jobs": {k: {"location_id": l, "title": t, "wage_czk_hour": w, "shift": {"start": a, "end": b, "days": WEEK,
                                    "unpaid_break_min": 30}, "workplace_interior": "workplace", "can_quit": True, "min_age": 18}
                                for k, (l, t, w, a, b) in jobs.items()},
                       "payday_day_of_month": 10, "net_pay_factor": 0.8})

    dump("economy.json", {"allowance": {"scenario": "student_15", "czk_week": 200},
                          "expenses_czk": {"bus_ticket": 30, "train_ticket_prague": 46, "lunch_school": 45, "lunch_restaurant": 185,
                                           "fuel_liter": 39, "phone_month": 450, "food_day_adult": 250},
                          "note": "herní hodnoty, ne aktuální tarify ani ceny podniků"})

    goods = {"rohlík": (4, 2), "chléb": (45, 25), "mléko": (26, 15), "jablko": (10, 8), "voda": (15, 0),
             "svačina": (59, 40), "energetický nápoj": (35, 10), "pivo": (25, 0), "cigarety": (150, 0)}
    shops = {p["id"]: p["name"] for p in places if p["category"] in ("grocery", "bakery", "tobacco") and p["in_game_map"]}
    dump("shopping.json", {"items": {n: {"price_czk": p, "satiety": s, "min_age": 18 if n in ("pivo", "cigarety") else 0}
                                     for n, (p, s) in goods.items()},
                           "shops": {i: {"name": n, "sells": ["cigarety", "voda"] if "tabak" in i else
                                         [g for g in goods if g not in ("cigarety",)] if i != "str-benea" else
                                         ["rohlík", "chléb", "mléko", "voda"]} for i, n in shops.items()},
                           "note": "sortiment a ceny jsou herní návrh"})

    dump("opening_hours.json", {"source": "Geo/RealLocations/locations.json; při neznámé době se použije fallback",
                                "fallback_game": [["08:00", "17:00"]],
                                "places": {p["id"]: {"weekly": p["opening_hours"]["weekly"],
                                                     "confidence": p["opening_hours"]["confidence"]}
                                           for p in places if p["opening_hours"]["weekly"]}})

    dump("family_duties.json", {"duties": [
        {"id": "duty-homework", "scenario": "student_15", "days": WEEK, "deadline": "20:00", "npc": "npc-mother", "reward_trust": 1, "penalty_trust": -4},
        {"id": "duty-shopping", "scenario": "student_15", "days": ["wed"], "deadline": "18:00", "npc": "npc-father", "reward_trust": 3, "penalty_trust": -3, "location_id": "str-potraviny-bala"},
        {"id": "duty-bins", "scenario": "student_15", "days": ["tue"], "deadline": "21:00", "npc": "npc-father", "reward_trust": 1, "penalty_trust": -2},
        {"id": "duty-household", "scenario": "adult_30", "days": ["sat"], "deadline": "18:00", "npc": "npc-partner", "reward_trust": 3, "penalty_trust": -5}]})

    dump("relationships.json", {"model": {
        "trust": {"min": 0, "max": 100, "slow": True}, "mood": {"min": -100, "max": 100, "half_life_hours": 12},
        "memory": {"fields": ["event", "time", "weight"], "half_life_days": 30, "forget_below": 0.5},
        "repeat_multiplier": {"per_recent_memory": 0.35, "max": 2.5},
        "thresholds": {"grounded_below": 45, "breakup_risk_below": 25, "fired_below": 20}},
        "partner_breakup": {"initiated_by_player": True, "effects": {"mood": -40, "trust": -60},
                            "result": ["vztah ukončen", "hráč může zůstat sám nebo se odstěhovat", "partner si pamatuje důvod"],
                            "requires": "romance_enabled (nikdy u student_15)"}})

    # pravidla: událost -> účinky na NPC (trust, mood), peníze a příznaky
    dump("consequences.json", {"note": "zjednodušená herní pravidla, NEJDE o popis českého práva", "events": {
        "came_home_late": {"npcs": {"npc-mother": [-6, -25], "npc-father": [-5, -20]}, "scale": "per_started_30_min", "max_scale": 4},
        "skipped_school": {"npcs": {"npc-teacher": [-8, -15], "npc-mother": [-7, -25], "npc-father": [-6, -20]}},
        "damaged_car": {"npcs": {}, "repair_cost": True},
        "damaged_family_car": {"npcs": {"npc-father": [-20, -50], "npc-mother": [-10, -30]}, "repair_cost": True},
        "driving_without_licence_detected": {"npcs": {"npc-police": [-15, -10], "npc-mother": [-25, -60], "npc-father": [-25, -60]},
                                             "flags": ["police_stop", "parents_called", "grounded"], "fine_czk_game": 5000},
        "missed_work": {"npcs": {"npc-boss": [-12, -30]}, "lose_day_pay": True},
        "ended_partnership": {"npcs": {"npc-partner": [-60, -40]}, "flags": ["single"]},
        "bought_goods": {"npcs": {}}, "used_transport": {"npcs": {}},
        "kept_curfew": {"npcs": {"npc-mother": [1, 5], "npc-father": [1, 5]}}},
        "detection": {"driving_without_licence": {"base_probability_per_minute": 0.01, "near_police_multiplier": 8,
                                                  "crash_multiplier": 15, "on_detect": "driving_without_licence_detected"}}})

    dump("npc_reactions.json", {"reactions": [
        {"event": "came_home_late", "role": "parent", "trust_at_least": 60, "line": "Kde ses zdržel? Příště aspoň napiš.", "action": "talk"},
        {"event": "came_home_late", "role": "parent", "trust_at_least": 0, "line": "Tohle jsi přehnal. Zítra zůstaneš doma.", "action": "ground"},
        {"event": "skipped_school", "role": "teacher", "trust_at_least": 0, "line": "Chybí ti omluvenka.", "action": "note_to_parents"},
        {"event": "damaged_family_car", "role": "parent", "trust_at_least": 0, "line": "Hlavně že se ti nic nestalo. O opravě si ještě promluvíme.", "action": "pay_repair_share"},
        {"event": "driving_without_licence_detected", "role": "police", "trust_at_least": 0, "line": "Zastavte motor. Voláme rodičům.", "action": "call_parents"},
        {"event": "missed_work", "role": "employer", "trust_at_least": 40, "line": "Příště dejte vědět předem.", "action": "warn"},
        {"event": "missed_work", "role": "employer", "trust_at_least": 0, "line": "Takhle to dál nepůjde.", "action": "dismiss_if_below_threshold"},
        {"event": "ended_partnership", "role": "partner", "trust_at_least": 0, "line": "Chápu. Potřebuju čas.", "action": "move_apart"}]})

    step = lambda event, **kw: {"event": event, **kw}
    dump("test_scenarios.json", {"tests": [
        {"id": "student_late_home", "scenario": "student_15", "steps": [step("arrive_home", day="tue", time="22:40")],
         "expect": {"trust.npc-mother": ["<", 70], "memories.npc-mother": ["==", 1], "money": ["==", 300]}},
        {"id": "student_skips_school", "scenario": "student_15", "steps": [step("school_day", day="mon", arrival=None)],
         "expect": {"trust.npc-teacher": ["<", 55], "trust.npc-father": ["<", 65]}},
        {"id": "player_damages_car", "scenario": "adult_30", "steps": [step("crash", part="front_bumper", delta_v_kmh=38)],
         "expect": {"car.front_bumper": ["<", 100], "repair_due": [">", 0]}},
        {"id": "student_unlicensed_crash", "scenario": "student_15", "steps": [step("crash", part="hood", delta_v_kmh=30, detected=True)],
         "expect": {"flags": ["contains", "grounded"], "trust.npc-mother": ["<", 40]}},
        {"id": "adult_misses_work", "scenario": "adult_30", "steps": [step("work_day", day="thu", arrival=None)],
         "expect": {"trust.npc-boss": ["<", 55], "earned": ["==", 0]}},
        {"id": "adult_ends_partnership", "scenario": "adult_30", "steps": [step("break_up")],
         "expect": {"flags": ["contains", "single"], "trust.npc-partner": ["<", 25]}},
        {"id": "shop_real_store", "scenario": "adult_30", "steps": [step("buy", shop="str-billa", item="chléb", day="mon", time="10:00")],
         "expect": {"money": ["==", 24955], "last_result": ["==", "ok"]}},
        {"id": "shop_closed", "scenario": "adult_30", "steps": [step("buy", shop="str-billa", item="chléb", day="mon", time="22:00")],
         "expect": {"money": ["==", 25000], "last_result": ["==", "closed"]}},
        {"id": "student_age_restricted", "scenario": "student_15", "steps": [step("buy", shop="str-billa", item="pivo", day="mon", time="15:00")],
         "expect": {"money": ["==", 300], "last_result": ["==", "age_restricted"]}},
        {"id": "public_transport", "scenario": "student_15", "steps": [step("ride", mode="train", stop="str-nadrazi")],
         "expect": {"money": ["==", 254], "last_result": ["==", "ok"]}},
        {"id": "student_no_romance", "scenario": "student_15", "steps": [step("break_up")],
         "expect": {"last_result": ["==", "not_available"]}},
        {"id": "student_returns_after_midnight", "scenario": "student_15",
         "steps": [step("arrive_home", time="00:30", away_day=0, arrival_day=1)],
         "expect": {"trust.npc-mother": ["<", 75]}},
        {"id": "student_school_shop_home", "scenario": "student_15",
         "steps": [step("school_day", arrival="08:10"), step("buy", shop="str-potraviny-bala", item="rohlík", day="mon", time="14:00"),
                   step("arrive_home", time="16:00")],
         "expect": {"money": ["==", 296], "last_result": ["==", "ok"], "memories.npc-mother": ["==", 1]}},
        {"id": "vehicle_damage_stops_at_zero", "scenario": "adult_30",
         "steps": [step("crash", part="front_bumper", delta_v_kmh=85), step("crash", part="front_bumper", delta_v_kmh=85)],
         "expect": {"car.front_bumper": ["==", 0], "repair_due": ["==", 9000]}},
        {"id": "student_no_fine_without_detection", "scenario": "student_15",
         "steps": [step("crash", part="hood", delta_v_kmh=30, detected=False)],
         "expect": {"money": ["==", 300], "flags": ["==", []]}}]})
    print("konfigurace zapsány do", OUT)


if __name__ == "__main__":
    main()
