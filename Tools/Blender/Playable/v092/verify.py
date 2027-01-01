"""Check the model boundaries and the preserved inputs of the world."""
import json
from pathlib import Path
import numpy as np
from shapely import union_all
from shapely.geometry import Polygon

ROOT = Path(__file__).resolve().parent
REVIEW = Path("Saved/Review")

def read(version):
    page = (REVIEW/f"Strancice_{version}.html").read_text("utf8")
    spec,_ = json.JSONDecoder().raw_decode(page, page.index("const spec=")+11)
    grid = page.split('const grid=await unzip("',1)[1].split('"',1)[0]
    stock = page[page.rindex('})({"doors"'):].split("\n jump(0);",1)[0]
    return spec, grid, stock

def verify():
    old, old_grid, old_stock = read("V091")
    current, grid, stock = read("V092")
    removed = {int(i) for i in json.loads((ROOT/"fences.json").read_text("utf8"))}
    fences = [p for i,p in enumerate(old["gardens"]) if i not in removed]
    expected = {**old, "environment092":current["environment092"], "paving":current["paving"], "gardens":fences}
    assert current == expected
    assert old_grid == grid and old_stock == stock
    buildings = json.loads((ROOT/"buildings.json").read_text("utf8"))
    for record in buildings:
        id = record["id"]
        ring = Polygon(record["ring"])
        triangles = np.array(record["roof"])
        n = np.cross(triangles[:,1]-triangles[:,0],triangles[:,2]-triangles[:,0])
        assert (n[:,1] > 0).all(),id
        planes = [Polygon(p[:,[0,2]]) for p in triangles]
        roof = union_all(planes)
        assert abs(sum(p.area for p in planes)-roof.area)<.015,id
        assert roof.symmetric_difference(ring).area < .08,id
        for a,b in record["wall"]:
            assert a!=b and min(a[1],b[1])>record["origin"]+1.6,id
    print(f"{len(buildings)} roofs with upward triangles, no overlap, within RÚIAN footprints")
    print("Regional roads, paths, footprint collisions, rail, lifts, elevations and CityElefant unchanged")

if __name__ == "__main__":
    verify()
