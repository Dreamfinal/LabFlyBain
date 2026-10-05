"""Fail-closed host handoff: complete/hash-pinned dev scores before selection.

Does not run controllers, select a threshold, or open locked contents. Added as
an explicit pre-selection safety gate; frozen calibration sources remain intact.
"""
import argparse
import hashlib
import itertools
import json
import math
from pathlib import Path
import shutil

def canonical(x):
    return (json.dumps(x, sort_keys=True, separators=(',', ':')) + '\n').encode()

def pin(path):
    data=path.read_bytes()
    return {'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}

def require(path, expected):
    assert pin(path) == {key:expected[key] for key in ('bytes','sha256')}, str(path)

def validate(root, repo):
    pre=json.loads((root/'preflight.json').read_bytes())
    protocol=pre['protocol']
    require(repo/protocol['path'],{'bytes':protocol['byte_count'],'sha256':protocol['sha256']})
    scorer=root/'scorer'
    evaluator=root/'evaluator'
    # Pin exact manifests/mapping/probes; copied input cannot be silently shortened.
    manifest=scorer/'inputs/manifest.json'
    assert manifest.read_bytes() == canonical(pre['dev_streams'])
    entries=json.loads(manifest.read_bytes())
    assert len(entries)==336 and [e['file'] for e in entries]==[f'{i:03d}.jsonl' for i in range(336)]
    require(evaluator/'inputs/labels.jsonl',pre['dev_label_pin'])
    labels=[json.loads(line) for line in (evaluator/'inputs/labels.jsonl').read_bytes().splitlines()]
    assert len(labels)==336 and all(x['split']=='dev' and 0<=x['run']<24 for x in labels)
    assert len({(x['family'],x['run'],x['member']) for x in labels})==336
    mapping=json.loads((evaluator/'inputs/mapping.json').read_bytes())
    assert len(mapping)==336 and sorted(m['label_index'] for m in mapping)==list(range(336))
    checkpoint=json.loads((repo/'experiments/LAB-001-fly-characterization/manifests/a5-s20-d074/checkpoint.json').read_bytes())
    build=Path(checkpoint['dataset_paths'][0])
    require(build/'split-registry.json',checkpoint['artifacts']['split-registry.json'])
    original=[e for e in json.loads((build/'split-registry.json').read_bytes())['streams'] if e['split']=='dev']
    for entry,mapped,origin in zip(entries,mapping,original):
        assert entry=={k:v for k,v in mapped.items() if k!='label_index'}
        label=labels[mapped['label_index']]
        assert (label['family'],label['run'],label['member'])==(origin['family'],origin['run'],origin['member'])
        require(scorer/'inputs'/entry['file'],entry)
    for relative,expected in pre['metadata_pins'].items():require(root/relative,expected)
    for relative,expected in pre['immutable_Code_source_pins'].items():require(repo/relative,expected)
    for relative,expected in pre['sources'].items(): require(root/relative,expected)
    for relative,expected in pre['broker_tests_config'].items(): require(repo/relative,expected)
    output=scorer/'out'
    scores=json.loads((output/'manifest.json').read_bytes())
    grid=[(.05,.01)]
    configs=scores['configs']
    assert len(configs)==1 and [c['index'] for c in configs]==[0]
    assert [tuple(c['parameters']) for c in configs]==grid
    checked=0
    for config in configs:
        assert config['file']==f"scores-{config['index']:02d}.jsonl"
        require(output/config['file'],config)
        assert config['numeric_violations']==0
        assert config['cpu_p99_ns']<=10000000 and config['cpu_max_ns']<=100000000
        assert config['incremental_peak_rss']<=128*1024*1024
        assert config['persistent_numeric_bytes']<=4096 and config['numeric_working_bytes_upper_bound']<=65536
        rows=[json.loads(x) for x in (output/config['file']).read_bytes().splitlines()]
        assert len(rows)==336
        for row,entry in zip(rows,entries):
            assert row['file']==entry['file'] and len(row['scores'])==len(row['kinds'])==1024
            assert len(row['intrinsic_state_score_sha256'])==64
            kinds=[json.loads(line)['kind'] for line in (scorer/'inputs'/entry['file']).read_bytes().splitlines()]
            assert kinds==row['kinds']
            tainted=False
            for kind,value in zip(kinds,row['scores']):
                tainted=tainted or kind=='UNKNOWN'
                if tainted: assert value is None
                else:
                    assert value is not None
                    number=float.fromhex(value)
                    assert math.isfinite(number) and 0<=number<=1.0+1e-10
            checked+=1
    metadata_paths=[scorer/'inputs/manifest.json',evaluator/'inputs/labels.jsonl',evaluator/'inputs/mapping.json',
                    scorer/'probe-config.json',evaluator/'probe-config.json']
    result={'status':'PASS','fixed_alpha_beta':True,'complete_unique_dev_streams':336,
            'score_rows_checked':checked,'ticks_checked':checked*1024,'resource_ceiling_checks':'PASS',
            'before_selection':True,'locked_contents_opened':False,
            'metadata_pins':{str(p.relative_to(root)):pin(p) for p in metadata_paths},
            'score_manifest':pin(output/'manifest.json'),'source_hashes_unchanged':True}
    return result,configs

def main(root,repo):
    gate_freeze=root/'acceptance-source-freeze.json'
    frozen=json.loads(gate_freeze.read_bytes())
    for relative,expected in frozen['sources'].items(): require(repo/relative,expected)
    result,configs=validate(root,repo)
    target=root/'evaluator/inputs/scores'
    target.mkdir(exist_ok=False)
    source=root/'scorer/out'
    for name in ['manifest.json',*[c['file'] for c in configs]]:
        shutil.copyfile(source/name,target/name)
        assert pin(source/name)==pin(target/name)
    result['transferred_pins']={p.name:pin(p) for p in sorted(target.iterdir())}
    result['acceptance_source_freeze']=pin(gate_freeze)
    result['acceptance_sources']=frozen['sources']
    with (root/'handoff-seal.json').open('xb') as f:f.write(canonical(result))
    print('PASS: fixed Fly parameters, 336 unique streams, 344064 ticks; read-only dev score transfer sealed')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('root',type=Path)
    p.add_argument('repo',type=Path)
    a=p.parse_args()
    main(a.root,a.repo)
