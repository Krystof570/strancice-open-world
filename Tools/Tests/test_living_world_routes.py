"""Check the tracked Living World pilot against the playable V0.4.3 surfaces."""

from collections import defaultdict
import json
import math
from pathlib import Path
import sys
import unittest

from shapely.geometry import LineString, Point

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Unreal"))
from prepare_living_world import TARGET, generate
from prepare_world import ROUTE, Terrain, footprints, lines_for, surfaces


class PilotRoutes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(TARGET.read_text(encoding="utf-8"))
        terrain = Terrain()
        safe, closed = lines_for(terrain)
        cls.physical = surfaces(terrain, safe, closed, footprints())
        cls.closed = {entry["osm"]["osm_id"] for entry in closed}

    def test_snapshot_is_reproducible(self):
        self.assertEqual(self.data, generate())
        self.assertEqual(self.data["origin_en_bpv"], [475997, 5533933, 425])

    def test_ring_and_parking_fit_driving_surfaces(self):
        lanes = self.data["lanes"]
        self.assertEqual(self.data["route_m"], 493.65)
        self.assertEqual(tuple(lane["id"] for lane in lanes), ROUTE)
        drivable = self.physical["Asphalt"].union(self.physical["Setts"])
        for lane, next_lane in zip(lanes, lanes[1:] + lanes[:1]):
            with self.subTest(lane=lane["id"]):
                self.assertNotIn(lane["id"], self.closed)
                self.assertLess(math.dist(lane["points"][-1], next_lane["points"][0]), .075)
                self.assertGreater(lane["speed_kmh"], 0)
                self.assertLessEqual(lane["speed_kmh"], 30)
                corridor = LineString([p[:2] for p in lane["points"]]).buffer(.90)
                self.assertTrue(drivable.buffer(.022).covers(corridor))
                self.assertFalse(corridor.intersects(self.physical["Barrier"]))
        self.assertEqual(len(self.data["parking"]), 1)
        for bay in self.data["parking"]:
            manoeuvre = LineString([point[:2] for point in bay["points"]])
            self.assertTrue(drivable.buffer(.027).covers(manoeuvre.buffer(.9)))
            self.assertFalse(manoeuvre.intersects(self.physical["Barrier"]))

    def test_walkways_crossings_and_schedules(self):
        nodes = self.data["walk_nodes"]
        sites = {site["id"]: site["walk_node"] for site in self.data["sites"]}
        connected = defaultdict(set)
        crossings = set()
        walk = self.physical["Walk"].buffer(.004)
        barrier = self.physical["Barrier"]
        driving = self.physical["Asphalt"].union(self.physical["Setts"])
        for a, b, portal, crossing in self.data["walk_edges"]:
            self.assertNotEqual(a, b)
            connected[a].add(b)
            connected[b].add(a)
            points = [nodes[a], portal, nodes[b]] if portal else [nodes[a], nodes[b]]
            segment = LineString([p[:2] for p in points])
            self.assertFalse(segment.intersects(barrier))
            if crossing:
                crossings.add(crossing)
                self.assertGreaterEqual(segment.intersection(driving).length, 2)
                self.assertTrue(all(walk.covers(Point(p[:2])) for p in points))
            else:
                self.assertTrue(walk.covers(segment), (a, b))
        self.assertEqual(crossings, {feature["id"] for feature in self.data["crossings"]})
        self.assertEqual(len(crossings), 5)

        for row in self.data["residents"]:
            start, end = sites[row["home"]], sites[row["work"]]
            self.assertLess(row["depart"], row["return_at"])
            reachable = {start}
            frontier = [start]
            for node in frontier:
                neighbours = connected[node] - reachable
                reachable.update(neighbours)
                frontier.extend(neighbours)
            self.assertIn(end, reachable, row)


if __name__ == "__main__":
    unittest.main(verbosity=2)
