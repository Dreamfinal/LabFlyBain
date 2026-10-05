"""Trusted host invocation of frozen S50 acceptance gates, no tuning."""
import argparse
import hashlib
import json
from pathlib import Path
import runpy
import subprocess
import sys

def pin(data):return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}

def main(root,mode):
    repo=Path(__file__).resolve().parents[2]
    frozen=json.loads((root/'acceptance-source-freeze.json').read_bytes())
    assert frozen['pinned_before_calibration'] and frozen['pinned_before_selection']
    assert pin((root/'preflight.json').read_bytes())==frozen['preflight']
    for relative,expected in frozen['sources'].items():
        data=(repo/relative).read_bytes()
        assert pin(data)=={k:expected[k] for k in ('bytes','sha256')},relative
        assert subprocess.check_output(['git','cat-file','blob',expected['git_blob']],cwd=repo)==data,relative
    script=repo/f'scripts/a5_s50/a5_s50_{mode}.py'
    sys.argv=[str(script),str(root),str(repo) if mode=='handoff' else str(root/'reproducibility.json')]
    runpy.run_path(str(script),run_name='__main__')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('root',type=Path)
    p.add_argument('mode',choices=['handoff','verify'])
    args=p.parse_args()
    main(args.root,args.mode)
