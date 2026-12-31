"""Use the game's actual camera, geometry, material and weather pipeline."""
import sys
import json
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'v085'))
from capture import run
rc=json.loads((here.parent/'v09/views.json').read_text())
views={
   'zatacka': (rc['bend']['camera'],[2,14.4,'clear']),
   'prijezd': ([868,905,890,893,-.15,0],[2,15.2,'clear']),
   'koleje': ([893,875,924,865,-.12,2,970],[2,13.7,'clear']),
   'parkoviste': ([1080,860,1088,837,-.66,18],[2,15,'wet']),
}
if __name__=='__main__':
    source,out,version=sys.argv[1:]
    run(Path(source),Path(out),views,960,544)
