"""Reproduce the two landmark revisions, standalone reviews and verification."""
import argparse
from pathlib import Path
import subprocess
import sys
import shutil
import json
from hashlib import sha256
ROOT=Path(__file__).resolve().parents[3]
BASE='Saved/V075/Strancice_V075.blend'
CENTRE='Saved/Centre/Strancice_Centrum.blend'
SCHOOL='Saved/School/Strancice_Skola.blend'

def run(*args):
    print('>',*args,flush=True)
    subprocess.run(args,cwd=ROOT,check=True)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--blender',default='blender')
    parser.add_argument('--start',choices=['base','centre','school','reviews'],default='base',
                        help='base reconstructs V0.7.5. Other choices reuse the previous saved stage.')
    parser.add_argument('--render',action='store_true',help='Regenerate all 28 JPEG files and their settings')
    parser.add_argument('--export',action='store_true',help='Overwrite the two sets of interchange files')
    parser.add_argument('--validate-only',action='store_true',help='Read the interchange files, no scene or browser rebuild')
    args=parser.parse_args()
    blender=shutil.which(args.blender)
    if not blender:parser.error('Provide the Blender executable with --blender')
    def execute(script,scene=None,*options):
        run(blender,'-b',*([scene]if scene else []),'--python-exit-code','1',
            '-P','Tools/Blender/'+script, *(['--',*options] if options else []))
    if not args.validate_only:
        if args.start=='base':
            run(sys.executable,'Tools/Blender/DigitalTwin/assemble.py','--blender',blender)
        if args.start in ('base','centre'):
            run(sys.executable,'Tools/Blender/Centre/plan.py')
            execute('Centre/centre.py',BASE)
            execute('Centre/check_centre.py',CENTRE)
        if args.start!='reviews':
            run(sys.executable,'Tools/Blender/School/school_plan.py')
            execute('School/school.py',CENTRE)
        execute('School/check_school.py',SCHOOL)
        if args.export:
            for scene in (CENTRE,SCHOOL):execute('Centre/export_centre.py',scene)
        if args.render:
            for script,before,after in [('Centre/render_centre.py',BASE,CENTRE),
                                        ('School/school_views.py',CENTRE,SCHOOL)]:
                execute(script,before,'Before')
                execute(script,after,'After')
        run(sys.executable,'Tools/Blender/School/gallery_school.py')
        execute('DigitalTwin/portable.py',SCHOOL,'Saved/Review/Strancice_V075_Centrum_a_skola.blend')
        execute('Walk/pack_geometry.py',SCHOOL)
        run(sys.executable,'Tools/Blender/Walk/build_walk.py')
        run(sys.executable,'Tools/Blender/Walk/check_walk.py')
    for area,count in [('Centre',8),('School',6)]:
        src=ROOT/'Geo'/area
        pairs=json.loads((src/'renders.json').read_text(encoding='utf-8'))
        assert len(pairs)==count
        for pair in pairs:
            paths=[src/'Previews'/r['name'] for r in pair['files']]
            assert len(paths)==2 and paths[0]!=paths[1]
            assert paths[0].with_suffix('.json').read_bytes()==paths[1].with_suffix('.json').read_bytes()
            for p,r in zip(paths,pair['files']):
                assert sha256(p.read_bytes()).hexdigest()==r['sha256'],p
    execute('School/check_interchange.py')
    run(sys.executable,'Tools/Unreal/landmark_review.py')
    run(sys.executable,'Tools/Unreal/test_landmark_review.py')
    print('Verified 14 pairs and 32 interchange files. Unreal Editor and browser checks are separate.')

if __name__=='__main__':main()
