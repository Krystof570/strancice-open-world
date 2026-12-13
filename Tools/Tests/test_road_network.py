#!/usr/bin/env python3
import json
import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Unreal"))
from prepare_road_network import TARGET, generate


class RoadNetworkCheck(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(TARGET.read_text(encoding="utf-8"))
        cls.lanes = {lane["id"]: lane for lane in cls.data["lanes"]}

    def test_reproducibility(self):
        expected = json.loads(json.dumps(generate()))
        self.assertEqual(self.data, expected)

    def test_joined_and_directed(self):
        ids = {row["id"] for row in self.data["junctions"]}
        for route in self.data["routes"]:
            self.assertEqual(route["points"][0], route["points"][-1])
            self.assertTrue(all(row[4] in ids or row[4] == 0 for row in route["points"]))
            traversed = [self.lanes[key] for key in route["lanes"]]
            for lane, following in zip(traversed, traversed[1:] + traversed[:1]):
                self.assertEqual(lane["end"], following["start"])
                self.assertNotEqual(lane["start"], following["end"])
                self.assertLess(math.dist(lane["points"][-1][:2], following["points"][0][:2]), .075)
        for lane in self.lanes.values():
            directions = {other["start"] == lane["start"] for other in self.lanes.values()
                          if other["way"] == lane["way"] and
                          {tuple(other["start"]), tuple(other["end"])} ==
                          {tuple(lane["start"]), tuple(lane["end"])}}
            if not lane["both"]:
                self.assertEqual(directions, {True})
        self.assertTrue(any(lane["both"] for lane in self.lanes.values()))


if __name__ == "__main__":
    unittest.main(verbosity=2)
