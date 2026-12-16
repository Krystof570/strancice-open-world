#!/usr/bin/env python3
"""Verify V0.8 police consequence rules, reactions, and C++ source invariants."""

import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "Data/LifeSim"
CPP_LIFE = ROOT / "Unreal/Source/StranciceOpenWorld/Private/Life"


class PoliceDataAndContractTests(unittest.TestCase):
    def test_police_events_and_reactions_exist(self):
        consequences = json.loads((DATA / "consequences.json").read_text(encoding="utf-8"))["events"]
        reactions = json.loads((DATA / "npc_reactions.json").read_text(encoding="utf-8"))["reactions"]
        npcs = json.loads((DATA / "npcs.json").read_text(encoding="utf-8"))["npcs"]

        expected_events = [
            "driving_without_licence_detected",
            "police_warning",
            "police_speeding_ticket",
            "police_reckless_fine",
            "police_accident_fine",
            "police_fleeing_penalty",
            "police_hit_and_run",
        ]
        for event_id in expected_events:
            self.assertIn(event_id, consequences, f"Missing consequence event {event_id}")
            rule = consequences[event_id]
            for npc_id in rule["npcs"]:
                self.assertIn(npc_id, npcs)
            self.assertTrue(
                any(r["event"] == event_id and r["role"] == "police" for r in reactions),
                f"Missing police reaction for {event_id}",
            )

    def test_police_fines_escalation_order(self):
        consequences = json.loads((DATA / "consequences.json").read_text(encoding="utf-8"))["events"]
        self.assertNotIn("fine_czk_game", consequences["police_warning"])
        self.assertLess(consequences["police_speeding_ticket"]["fine_czk_game"],
                        consequences["police_accident_fine"]["fine_czk_game"])
        self.assertLess(consequences["police_accident_fine"]["fine_czk_game"],
                        consequences["police_fleeing_penalty"]["fine_czk_game"])
        self.assertLess(consequences["police_fleeing_penalty"]["fine_czk_game"],
                        consequences["police_hit_and_run"]["fine_czk_game"])
        self.assertLessEqual(consequences["police_hit_and_run"]["fine_czk_game"],
                             consequences["driving_without_licence_detected"]["fine_czk_game"])

    def test_cpp_police_system_references_valid_events(self):
        consequences = json.loads((DATA / "consequences.json").read_text(encoding="utf-8"))["events"]
        cpp = (CPP_LIFE / "PoliceSystem.cpp").read_text(encoding="utf-8")
        referenced = re.findall(r'Result\.EventId\s*=\s*"([^"]+)"', cpp)
        self.assertGreaterEqual(len(referenced), 6)
        for event_id in referenced:
            self.assertIn(event_id, consequences, f"PoliceSystem.cpp references unknown event {event_id}")


if __name__ == "__main__":
    unittest.main()
