"""Write a copy of the Codex building list that excludes only visual replacements."""
import argparse
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]


def stage(original, footprints, output):
    if original.resolve()==output.resolve():
        raise ValueError("Choose a separate output path for the staging copy.")
    source=json.loads(original.read_text(encoding="utf-8"))
    replacements=json.loads(footprints.read_text(encoding="utf-8"))
    ids={asset["ruian_id"] for asset in replacements.values()}
    removed=[row["id"] for row in source if row["id"].partition("_")[0] in ids]
    kept=[row for row in source if row["id"].partition("_")[0] not in ids]
    if {r.partition("_")[0] for r in removed}!=ids:
        raise ValueError("Not every visual replacement identifies an existing background shell.")
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(kept,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
    print(f"Preserved {len(kept)} background shells and excluded {', '.join(removed)}.")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--original",type=Path,default=ROOT/"Geo/Processed/building_shells.json")
    p.add_argument("--footprints",type=Path,default=ROOT/"Geo/References/Facade/footprints.json")
    p.add_argument("--output",type=Path,required=True)
    args=p.parse_args()
    stage(args.original,args.footprints,args.output)
