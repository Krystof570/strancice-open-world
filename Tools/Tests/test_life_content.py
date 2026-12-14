"""Verify the shipped references and the Windows staging contract outside UE."""
import argparse
import json
import math
from pathlib import Path
import struct
import unittest

ROOT = Path(__file__).resolve().parents[2]
LIFE = ROOT / "Data/LifeSim"
ASSETS = ROOT / "Assets/StranciceLife"
GEO = ROOT / "Geo/RealLocations"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def glb(path):
    data = path.read_bytes()
    length, kind = struct.unpack_from("<I4s", data, 12)
    if kind != b"JSON":
        raise ValueError(f"{path}: missing glTF JSON chunk")
    return json.loads(data[20:20 + length])


class IntegrationInputs(unittest.TestCase):
    def test_locations_and_home_spawns(self):
        locations = {row["id"]: row for row in read(GEO / "locations.json")["locations"]}
        anchors = read(GEO / "anchors.json")["anchors"]
        spawns = {row["id"]: row for row in read(GEO / "spawn_points.json")["spawns"]}
        self.assertEqual(len(locations), 87)
        self.assertEqual(len({anchor["id"] for anchor in anchors}), 147)
        self.assertEqual(len(anchors), 147)
        self.assertEqual(len(read(GEO / "locations.json")["locations"]), 87)
        self.assertEqual(len(spawns), 5)
        for anchor in anchors:
            x, y, z = anchor["ue_cm"]
            self.assertIn(anchor["location_id"], locations)
            self.assertLess(math.dist((x, y, z), [(anchor["e"] - 475997) * 100,
                (5533933 - anchor["n"]) * 100, (anchor["h_bpv_m"] - 425) * 100]), .85)
        scenarios = read(LIFE / "scenarios.json")["scenarios"]
        households = read(LIFE / "households.json")["households"]
        for key in ("student_15", "adult_30"):
            scenario = scenarios[key]
            room_id = households[scenario["household"]]["interior"]
            spawn = spawns[scenario["spawn"]]
            self.assertIsNone(spawn["location_id"])
            self.assertEqual(spawn["interior"]["file"].split("/")[-1], room_id + ".glb")
            room = read(ASSETS / "Interiors" / room_id / (room_id + ".json"))
            x, y, z = spawn["interior"]["local_pos_m"]
            w, d, h = room["size_m"]
            self.assertTrue(.34 < x < w - .34 and .34 < y < d - .34 and z == 0)
            for box in room["colliders"]:
                bx, by, bz = box["center"]
                sx, sy, sz = box["size"]
                self.assertFalse(abs(bx - x) <= (.34 + sx / 2) and abs(by - y) <= (.34 + sy / 2)
                                 and bz - sz / 2 <= 1.78 and bz + sz / 2 >= 0, (key, box["name"]))
        self.assertEqual(scenarios["student_15"]["curfew"], "21:30")

    def test_student_destinations_match_authored_rooms(self):
        student = read(LIFE / "scenarios.json")["scenarios"]["student_15"]
        school = read(LIFE / "school_schedule.json")["schools"][student["school"]]
        lesson = read(ASSETS / "Interiors/classroom/classroom.json")
        shop = read(ASSETS / "Interiors/grocery/grocery.json")
        self.assertEqual(school["location_id"], lesson["location_id"])
        self.assertIn("study", {row["action"] for row in lesson["interaction_points"]})
        self.assertIn("customer", {row["action"] for row in shop["interaction_points"]})
        self.assertEqual(shop["location_id"], "str-potraviny-bala")
        for place in (shop, lesson):
            self.assertEqual(place["layout_status"], "fiktivni")
            anchors = read(GEO / "anchors.json")["anchors"]
            self.assertEqual(sum(a["location_id"] == place["location_id"] and a["kind"] == "entrance"
                                 for a in anchors), 1)
        self.assertEqual(read(LIFE / "shopping.json")["items"]["rohlík"]["price_czk"], 4)

    def test_rooms_square_and_damage_sources(self):
        self.assertEqual(len(list((ASSETS / "Modules").glob("SM_*.glb"))), 33)
        for folder in (ASSETS / "Interiors").iterdir():
            data = read(folder / f"{folder.name}.json")
            names = {node.get("name") for node in glb(folder / f"{folder.name}.glb")["nodes"]}
            self.assertTrue({"floor", "ceiling", "wall_N", "wall_S", "wall_E", "wall_W"} <= names)
            for point in data["interaction_points"]:
                if point["action"] == "enter_exit" and point["id"].startswith("door_"):
                    self.assertIn(point["id"] + "_leaf", names)
        square = read(ASSETS / "Namesti/namesti.json")
        self.assertEqual(len(square["placements"]), 63)
        for row in square["placements"]:
            self.assertIn(row["module"], square["kit"])
        damage = read(ASSETS / "Damage/damage.json")
        expected = {target for part in damage["parts"].values() for target in part.get("morph_targets", [])}
        mesh = glb(ASSETS / "Damage/SK_Lipa_16_Damage.glb")
        actual = {target for part in mesh["meshes"] for target in part.get("extras", {}).get("targetNames", [])}
        self.assertEqual(expected, actual)
        self.assertEqual(len(actual), 12)


def check_staging(out):
    manifest = read(out / "assets.json")
    assert len(manifest["rooms"]) == 7
    assert len(manifest["modules"]["Modules"]) == 33
    assert len(manifest["square"]) == 63
    assert sum(len(room["doors"]) for room in manifest["rooms"].values()) == 8
    for name, room in manifest["rooms"].items():
        assert room["shell"] == f"{name}_shell.fbx" and room["decor"] == f"{name}_decor.fbx"
        for file in [room["shell"], room["decor"]] + [door["file"] for door in room["doors"]]:
            assert (out / file).read_bytes().startswith(b"Kaydara FBX Binary")
    print("PASS staged UE assets: 7 rooms, 8 doors, 33 modules, 63 square placements")


if __name__ == "__main__":
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--staged", type=Path)
    options = args.parse_args()
    run = unittest.main(argv=[__file__], exit=False, verbosity=2)
    if not run.result.wasSuccessful():
        raise SystemExit(1)
    if options.staged:
        check_staging(options.staged)
