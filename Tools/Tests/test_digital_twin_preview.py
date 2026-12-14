"""Portable checks of editor placement inputs. No Unreal Editor is run here."""
from collections import Counter
import copy
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch, MagicMock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Unreal"))
import digital_twin_preview as preview


class DigitalTwinPreview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = preview.load()

    def test_exact_placement_and_detail(self):
        static, plants, cells = preview.plan(self.data, 0)
        low_static, low_plants, low_cells = preview.plan(self.data, 1)
        self.assertEqual(static, low_static)
        self.assertEqual(cells, low_cells)
        self.assertEqual((len(static), len(plants), len(cells)), (30, 12, 85))
        self.assertEqual({k[0] for k in cells}, plants.keys())
        for model in plants:
            self.assertLess(low_plants[model]["triangles"], plants[model]["triangles"])
        self.assertEqual(Counter((m, p, a, s) for (m, _, _), rows in cells.items() for p, a, s in rows),
                         Counter((r["model"], tuple(r["point_cm"]), r["yaw"], tuple(r["scale"]))
                                 for r in self.data["instances"]))

    def test_malformed_preview_is_rejected(self):
        for key, changes in (("files", {"collision": True}), ("files", {"sha256": "0"*64}),
                             ("files", {"file": "../test.fbx"}), ("instances", {"model": "Never"}),
                             ("instances", {"scale": [1, 0, 1]}), ("instances", {"yaw": float("nan")})):
            bad = copy.deepcopy(self.data)
            bad[key][0].update(changes)
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                preview.plan(bad, 0)
        with self.assertRaises(ValueError):
            preview.plan(dict(self.data, origin_en_bpv_m=[1, 1, 1]), 1)
        with self.assertRaises(ValueError):
            preview.plan(dict(self.data, instances=self.data["instances"][1:]), 1)

    def test_editor_calls_use_local_transforms_and_no_collision(self):
        ue = SimpleNamespace(StaticMeshActor="static", StranciceFoliageCell="cell", Vector=lambda *v: v,
                             Transform=SimpleNamespace, Rotator=SimpleNamespace, log=lambda _: None,
                             CollisionEnabled=SimpleNamespace(NO_COLLISION=0))
        registry = {}
        def upsert(name, kind, anchor, spatial):
            self.assertTrue(spatial)
            self.assertNotIn(name, registry)
            actor = MagicMock()
            actor.configure.side_effect = lambda _, rows: len(rows)
            registry[name] = (kind, anchor, actor)
            return actor
        actors = SimpleNamespace(upsert=upsert)
        with patch.dict(sys.modules, {"unreal": ue, "strancice_materials": MagicMock()}):
            preview.place(actors, lambda p, row, pal: row["group"], MagicMock(), "generated", "LOD1")
        self.assertEqual(len(registry), 115)
        actual = []
        for kind, anchor, actor in registry.values():
            if kind == "static":
                actor.static_mesh_component.set_collision_enabled.assert_called_once_with(0)
            else:
                model, transforms = actor.configure.call_args.args
                for item in transforms:
                    coords = tuple(a + b for a, b in zip(anchor, item.location))
                    actual.append((model, coords, item.rotation.yaw, item.scale))
        self.assertCountEqual(actual, [(r["model"], tuple(r["point_cm"]), r["yaw"], tuple(r["scale"]))
                                       for r in self.data["instances"]])


if __name__ == "__main__":
    unittest.main()
