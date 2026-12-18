"""Pure Python validation, including failures before editor calls."""
import unittest
from unittest.mock import patch
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import landmark_review as review

class Review(unittest.TestCase):
    def test_complete(self):
        for lod in (0,1):
            meshes,plants,cells,_,_=review.prepare(lod)
            self.assertEqual(len(meshes),16)
            self.assertEqual({r['ruian'] for r in meshes.values() if r['ruian']},set(review.REPLACEMENTS.values()))
            self.assertEqual(sum(r['triangles'] for r in meshes.values()),251102)
            self.assertEqual(sum(map(len,cells.values())),404)
            self.assertEqual(len(plants),12)
            self.assertTrue(all(r['lod']==lod for r in plants.values()))

    def reject(self,change):
        read=review.read
        def damaged(p):
            data=read(p)
            if p.parent.name=='Centre':change(data)
            return data
        with patch.object(review,'read',damaged),self.assertRaises(ValueError):
            review.prepare()

    def test_missing_format(self):
        self.reject(lambda d:d['files'].pop())
    def test_bad_origin(self):
        self.reject(lambda d:d.update(origin_en_bpv_m=[0,0,0]))
    def test_asset_integrity(self):
        self.reject(lambda d:d['files'][0].update(sha256='0'*64))
    def test_wrong_identity(self):
        self.reject(lambda d:d['files'][0].update(ruian='14545942'))
    def test_unexpected_collision(self):
        self.reject(lambda d:d['files'][0].update(collision=True))
    def test_invalid_foliage(self):
        self.reject(lambda d:d['instances'][0].update(scale=[0,1,1]))
    def test_broken_anchor(self):
        self.reject(lambda d:d['files'][0].update(anchor_cm=[1.,2.,float('nan')]))
    def test_wrong_level(self):
        from unittest.mock import MagicMock
        unreal=MagicMock()
        world=unreal.get_editor_subsystem.return_value.get_editor_world.return_value
        world.get_path_name.return_value='/Game/Strancice/Maps/L_Strancice_CompleteWorld.L_Strancice_CompleteWorld'
        with patch.dict(sys.modules,{'unreal':unreal}),patch.object(review,'prepare') as prepare:
            with self.assertRaises(RuntimeError):review.place_review()
            prepare.assert_not_called()

if __name__=='__main__':unittest.main()
