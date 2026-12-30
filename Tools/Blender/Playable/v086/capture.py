"""Render matched survey cameras in the real WebGL scene."""
import argparse
import json
from pathlib import Path
import sys

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / 'v085'))
from capture import run
import capture


def driver_cameras(prepare):
    def instrument(page):
        page = prepare(page)
        page = page.replace('streamLand(span);if(window.auditTaking', 'streamLand(span);if(window.auditTaking')
        page = page.replace('train.auditPosition(t);', '''
          train.auditPosition(Number.isFinite(t)?t:null);
          drivingNow=t==='driver';
          if(drivingNow){camera=1;car.x=a;car.s=b;car.y=yaw;}
        ''')
        page = page.replace('deck=null;flight=H;', "deck=null;flight=H;")
        # Hide camera controls through canvas-only capture. Keep native cockpit
        # position and vehicle grade rather than imitating a lower walk camera.
        return page
    return instrument


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('game', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('only', nargs='*')
    parser.add_argument('--width', type=int, default=960)
    parser.add_argument('--height', type=int, default=544)
    args = parser.parse_args()
    views = {}
    for key, _, _, mode, *camera in json.loads((HERE / 'views.json').read_text()):
        if not args.only or key in args.only:
            views[key] = (camera + (['driver'] if mode == 'řidič' else []), [2, 15.6, 'clear'])
    capture.prepare = driver_cameras(capture.prepare)
    run(args.game, args.out, views, args.width, args.height)
