"""Save a unified editable scene without modifying the source map or runtime."""
import argparse
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import world_base as c
from preview_layers import apply
from render_world import VIEWS,setup_camera


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--world",type=Path,default=c.SOURCE)
    parser.add_argument("--variant",choices=("Day","Night","Rain","Winter"),default="Day")
    parser.add_argument("--output",type=Path,default=c.ROOT/"Saved/V07/Strancice_V07.blend")
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    args.output=args.output.resolve()
    variants=(c.SOURCE,c.ART/"Facades/Streetscape.blend",c.ART/"Public/PublicRealm.blend")
    if args.output in variants or args.output==args.world.resolve():
        parser.error("Choose a destination outside the source scenes.")
    scene=c.world(args.world)
    baseline=c.signature(scene)
    cameras={name:setup_camera(name) for name in VIEWS}
    apply(args.variant)
    assert c.signature(scene)==baseline
    scene.camera=cameras["Square"]
    scene["v07_geographic_sha256"]=baseline["sha256"]
    scene["v07_visual_variant"]=args.variant
    args.output.parent.mkdir(exist_ok=True,parents=True)
    c.u.save(args.output)
