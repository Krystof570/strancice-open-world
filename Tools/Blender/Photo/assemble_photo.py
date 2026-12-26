"""Reproduce the assembled review from a V0.7.5 school scene and local GIS inputs."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[3]
RESULT=ROOT/'Saved/Photo/Strancice_V076.blend'

def run(*args,**environment):
    subprocess.run(args,cwd=ROOT,env={**os.environ,**environment},check=True)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base',type=Path,default=ROOT/'Saved/Review/Strancice_V075_Centrum_a_skola.blend')
    parser.add_argument('--blender',default='blender')
    parser.add_argument('--render',action='store_true',help='Render both stages. Otherwise reuse checked pairs.')
    parser.add_argument('--browser',action='store_true',help='Run the Playwright checks with local HTML responses.')
    parser.add_argument('--verify-only',action='store_true',help='Verify local outputs without rebuilding the scene.')
    args=parser.parse_args()
    blender=shutil.which(args.blender)
    if not blender:parser.error('Blender executable not found')
    base=args.base.resolve()
    def execute(path,script,*options):
        run(blender,'-b',str(path),'--python-exit-code','1','-P','Tools/Blender/'+script,
            *(['--',*options] if options else []))
    if args.verify_only and args.render:parser.error('Choose either --render or --verify-only')
    if not args.verify_only:
        if not base.is_file() or base==RESULT.resolve():parser.error('Expected an assembled V0.7.5 school scene')
        run(sys.executable,'Tools/Blender/DigitalTwin/prepare.py')
        run(sys.executable,'Tools/Blender/Photo/plan.py')
        execute(base,'Photo/build.py')
        execute(RESULT,'Photo/export.py')
        execute(RESULT,'Walk/pack_geometry.py')
        run(sys.executable,'Tools/Blender/Walk/build_walk.py')
        if args.render:
            for path,stage in [(base,'Before'),(RESULT,'After')]:
                execute(path,'Photo/views.py',stage)
    execute(RESULT,'Photo/clearance.py')
    run(sys.executable,'Tools/Blender/Photo/gallery.py')
    run(sys.executable,'Tools/Unreal/photo_review.py')
    run(sys.executable,'Tools/Blender/Walk/check_walk.py','--photo')
    run('node','Tools/Blender/Photo/test_paths.cjs')
    if args.browser:run('node','Tools/Blender/Walk/test_walk.cjs',PHOTO='1',WALK_TEST_HTTP='1')

if __name__=='__main__':main()
