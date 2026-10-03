"""Raw-only shadow extractor measurements; never invokes contestants/ranking.

Freeze a stratified development sample before tuning. Sample strata are lexical
inspection buckets, not fact labels/gold. Exact copies are retained separately.
Review actual fact fields after extraction; fact counts are not a target.
"""
from __future__ import annotations
import argparse
from dataclasses import asdict
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import sys

BASE=Path(__file__).resolve().parent
ROOT=BASE.parents[1]
_STRATA=(
    ('forecast',r'\b(?:outlook|forecast|guidance)\b'),
    ('disclosure',r'\b(?:earnings|revenue|profit|results|sales)\b'),
    ('market',r'\b(?:shares?|stocks?|index|equities|price target)\b'),
    ('workforce',r'\b(?:layoffs?|jobs?|workers?|employees?|workforce)\b'),
    ('legal-regulatory',r'\b(?:lawsuit|suit|regulator|FAA|FTC|ban|court|investigation)\b'),
    ('operations',r'\b(?:production|capacity|deliveries|output|supply|orders?|outage)\b'),
    ('product',r'\b(?:launch|launches|release|releases|unveils|feature|support|update)\b'),
    ('other-negative',r'.'),
)

def stratify(title: str) -> str:
    return next(name for name,pattern in _STRATA if re.search(pattern,title,re.I))

def select_sample(records: list[dict], per_stratum: int=6) -> list[dict]:
    if isinstance(per_stratum,bool) or not isinstance(per_stratum,int) or per_stratum<1:
        raise ValueError('positive_sample_size_required')
    groups={}
    for raw in records:
        key=' '.join(raw['title'].casefold().split())
        groups.setdefault(key,[]).append(raw)
    buckets={name:[] for name,_ in _STRATA}
    for title,versions in groups.items():
        buckets[stratify(title)].append((hashlib.sha256(('atomic-d065-sample-v1|'+title).encode()).hexdigest(),versions))
    rows=[]
    for name,_ in _STRATA:
        for _,versions in sorted(buckets[name])[:per_stratum]:
            raw=versions[0]
            rows.append({'sample_index':len(rows)+1,'stratum':name,'raw':raw,
                         'exact_title_record_ids':[r['record_id'] for r in versions]})
    return rows

def _name(value):
    if not value or re.fullmatch(r'[a-z0-9-]+',value) is None: raise ValueError('invalid_name')
    return value

def _arena():
    spec=importlib.util.spec_from_file_location('atomic_shadow_arena',BASE/'angle_arena_v2.py')
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    return mod

def run(mode: str, name: str, sample_name: str|None=None, per_stratum: int=6) -> dict:
    if mode not in {'freeze-sample','measure'}:raise ValueError('invalid_mode')
    arena=_arena();dest=arena.WORKSPACE/'artifacts/atomic-shadow-v4'/_name(name)
    if dest.exists():raise ValueError('artifact_exists_choose_fresh_name')
    chunks=arena.load_feed();records=[r for c in chunks for r in c['records']]
    if mode=='freeze-sample':
        rows=select_sample(records,per_stratum)
        sample_sha256=arena.digest(rows)
    else:
        sample_path=dest.parent/_name(sample_name or '')/'sample.json'
        sample_bytes=sample_path.read_bytes()
        sample_sha256=hashlib.sha256(sample_bytes).hexdigest()
        rows=json.loads(sample_bytes)
        frozen_summary=json.loads((sample_path.parent/'summary.json').read_text(encoding='utf-8'))
        if frozen_summary['mode']!='freeze-sample' or frozen_summary['feed_sha256']!=arena.FEED_SHA:
            raise ValueError('invalid_frozen_sample')
        frozen_per=frozen_summary.get('sampling_per_stratum',6)
        if rows!=select_sample(records,frozen_per):raise ValueError('sample_selection_changed')
        if frozen_summary.get('sample_sha256',sample_sha256)!=sample_sha256:raise ValueError('sample_digest_changed')
        actual={r['record_id']:r for r in records}
        if not all(row['raw']==actual[row['raw']['record_id']] for row in rows):raise ValueError('sample_not_frozen_feed')
    sys.path.insert(0,str(ROOT/'src'))
    from labflybain.angle_graph_v4 import _actors,_ACTOR_ALIASES
    from labflybain.atomic_facts_v4 import extract_atomic_facts,AtomicFactIndex
    index=AtomicFactIndex();evaluated=[]
    for row in rows:
        raw=row['raw']
        facts=extract_atomic_facts(raw['title'],record_id=raw['record_id'],observed_at_utc=raw['observed_at_utc'],
                                   actors=_actors(raw['title']),actor_aliases=dict(_ACTOR_ALIASES))
        index.ingest(facts)
        evaluated.append({**row,'recognized_actors':list(_actors(raw['title'])),'facts':[asdict(f) for f in facts]})
    # All-feed extraction is a diagnostic scan, not a contestant replay.
    full=AtomicFactIndex()
    for raw in records:
        full.ingest(extract_atomic_facts(raw['title'],record_id=raw['record_id'],observed_at_utc=raw['observed_at_utc'],
                                        actors=_actors(raw['title']),actor_aliases=dict(_ACTOR_ALIASES)))
    dest.mkdir(parents=True,exist_ok=False)
    sources=[ROOT/'src/labflybain/atomic_facts_v4.py',ROOT/'src/labflybain/angle_graph_v4.py',Path(__file__)]
    hashes={}
    for source in sources:
        relative=str(source.relative_to(ROOT));target=dest/'source-snapshot'/relative
        target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(source.read_bytes())
        hashes[relative]=hashlib.sha256(source.read_bytes()).hexdigest()
    if mode=='freeze-sample':arena.save(dest/'sample.json',rows)
    arena.save(dest/'evaluated-sample.json',evaluated)
    arena.save(dest/'fact-index.json',[asdict(f) for f in full.facts.values()])
    arena.save(dest/'cluster-index.json',full.cluster_rows())
    summary={'mode':mode,'sample_name':sample_name,'sample_sha256':sample_sha256,
             'sampling_per_stratum':per_stratum if mode=='freeze-sample' else frozen_per,
             'sample_records':len(rows),'raw_records':len(records),
             'strata':{n:sum(r['stratum']==n for r in rows) for n,_ in _STRATA},
             'sample_extractor_counts':index.diagnostics(),'full_extractor_counts':full.diagnostics(),
             'feed_sha256':arena.FEED_SHA,'source_hashes':hashes,'contestant_replay':False,
             'candidate_discovery_changed':False,'quality_verdicts':None,'promotion_status':'SHADOW_ONLY',
             'scope':'Development sample + diagnostic scan. Strata not labels; no precision/recall until separate field review. Fact counts not optimization target; no matrix, contestant, holdout or mechanism/novelty execution.'}
    arena.save(dest/'summary.json',summary)
    return summary

if __name__=='__main__':
    reads=set();blocked=[]
    def audit(event,args):
        if event!='open' or not isinstance(args[0],(str,bytes)):return
        mode,flags=args[1],args[2]
        reading=(isinstance(mode,str) and ('r' in mode or '+' in mode)) or (mode is None and flags & (os.O_RDONLY|os.O_WRONLY|os.O_RDWR)!=os.O_WRONLY)
        if not reading:return
        path=str(Path(os.fsdecode(args[0])).resolve())
        if 'news-matrix-' in path.casefold() or Path(path).name.casefold()=='runtime-prior.json':
            blocked.append(path);raise RuntimeError('matrix_shadow_read_forbidden')
        reads.add(path)
    sys.addaudithook(audit)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=['freeze-sample','measure']);p.add_argument('--name',required=True)
    p.add_argument('--sample-name');p.add_argument('--per-stratum',type=int,default=6)
    a=p.parse_args();result=run(a.mode,a.name,a.sample_name,a.per_stratum)
    dest=_arena().WORKSPACE/'artifacts/atomic-shadow-v4'/a.name
    with (dest/'runtime-read-audit.json').open('x',encoding='utf-8') as f:
        json.dump({'read_paths':sorted(reads),'matrix_read_attempts':blocked,'no_matrix_read_observed':not blocked,
                   'scope':'CPython open reads during shadow diagnostic process; excludes OS/native reads.'},f,indent=2)
    print(json.dumps(result,ensure_ascii=False))
