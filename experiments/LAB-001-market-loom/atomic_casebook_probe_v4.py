"""Evaluation-only closed-output check against an immutable synthetic casebook.

Labels/IDs never reach extract_atomic_facts; only raw fields and actor config do.
No contestants, candidate generation, matrix regression or qualification claims.
"""
from __future__ import annotations
import argparse
from collections import Counter
from dataclasses import asdict
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

BASE=Path(__file__).resolve().parent
ROOT=BASE.parents[1]
CASEBOOK_SHA='51c78fcb986a98595807f80640a351238f647766b0a6fbee29c54f67e5d39e22'
MANIFEST_SHA='fdd935d5a8520775e088c8bb2bd0f8b5ad60d61880c0737a62fb3f8fa8b5db4d'

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def evaluate_case(case, extractor):
    raw=case['raw'];config=case['extractor_config']
    # Explicit argument boundary: no case/group IDs, judgments or mechanism labels.
    facts=extractor(raw['title'],record_id=raw['record_id'],observed_at_utc=raw['observed_at_utc'],
                    actors=tuple(config['actors']),actor_aliases=config['actor_aliases'])
    actual=[asdict(fact) for fact in facts]
    failures=[];matched=set();title=raw['title']
    for expected in case['permitted_facts']:
        positions=[i for i,fact in enumerate(actual) if i not in matched and
                   all(fact.get(key)==expected[key] for key in ['fact_class','subject','predicate'])]
        if len(positions)!=1:
            failures.append({'category':'MISSING_PERMITTED_FACT','expected':expected});continue
        pos=positions[0];matched.add(pos);fact=actual[pos]
        for key,value in expected.items():
            if key=='quantities':continue
            got=fact.get(key)
            if isinstance(got,tuple):got=list(got)
            if got!=value:failures.append({'category':'FIELD_JUDGMENT_MISMATCH','field':key,'expected':value,'actual':got})
        evidence=fact.get('quantity_evidence',[])
        if Counter(fact['quantities'])!=Counter(q['text'] for q in expected['quantities']):
            failures.append({'category':'EXTRA_OR_MISSING_QUANTITY','expected':[q['text'] for q in expected['quantities']],'actual':fact['quantities']})
        if len(evidence)!=len(expected['quantities']):
            failures.append({'category':'QUANTITY_PROVENANCE_COUNT_MISMATCH','expected':len(expected['quantities']),'actual':len(evidence)})
        used=set()
        for want in expected['quantities']:
            positions=[i for i,q in enumerate(evidence) if i not in used and q.get('literal_span')==want['literal_span']]
            if len(positions)!=1:
                failures.append({'category':'QUANTITY_LITERAL_MATCH_MISMATCH','expected':want['literal_span']});continue
            used.add(positions[0]);got=evidence[positions[0]]
            for key in ['normalized_magnitude','unit','role','literal_span','normalization_rule','unit_rule',
                        'comparison_operator','qualifier_span','denominator_span','clause_span']:
                if got.get(key)!=want[key]:failures.append({'category':'QUANTITY_FIELD_MISMATCH','field':key,'expected':want[key],'actual':got.get(key)})
            variable=got.get('measured_variable')
            if (variable['text'] if variable else None)!=want['measured_variable']:
                failures.append({'category':'QUANTITY_VARIABLE_MISMATCH','expected':want['measured_variable'],'actual':variable})
            if got.get('fact_id')!=fact['fact_id'] or got.get('source_record_id')!=raw['record_id']:
                failures.append({'category':'QUANTITY_SOURCE_BINDING_MISMATCH'})
            if variable and fact['bindings'].get(got.get('measured_variable_field'))!=variable:
                failures.append({'category':'QUANTITY_VARIABLE_REFERENCE_MISSING'})
            clause=got.get('clause_span')
            span=got.get('literal_span')
            if not clause or not span or not (clause['start']<=span['start']<span['end']<=clause['end']):
                failures.append({'category':'QUANTITY_CLAUSE_MISMATCH'})
            predicate=got.get('direction_predicate')
            if want['role'] in {'RELATIVE_CHANGE','ABSOLUTE_CHANGE'} and fact['direction']!=0:
                if predicate!=fact['bindings'].get('predicate'):failures.append({'category':'QUANTITY_DIRECTION_REFERENCE_MISMATCH'})
            elif predicate is not None:failures.append({'category':'QUANTITY_UNLICENSED_DIRECTION'})
    fact_ids=set();quantity_ids=set()
    for i,fact in enumerate(actual):
        if i not in matched:failures.append({'category':'EXTRA_FACT','actual':fact})
        if not fact.get('fact_id') or fact['fact_id'] in fact_ids or fact.get('record_id')!=raw['record_id']:
            failures.append({'category':'FACT_SOURCE_ID_MISMATCH'})
        fact_ids.add(fact.get('fact_id'))
        if fact.get('direction'):
            if not all(fact['bindings'].get(name) for name in ['subject','predicate','metric']):
                failures.append({'category':'FACT_DIRECTION_BINDING_MISSING'})
        for name,span in fact['bindings'].items():
            if not (0<=span['start']<span['end']<=len(title)) or title[span['start']:span['end']]!=span['text']:
                failures.append({'category':'NONLITERAL_FIELD','field':name})
        for item in fact.get('quantity_evidence',[]):
            if not item.get('quantity_id') or item['quantity_id'] in quantity_ids:
                failures.append({'category':'QUANTITY_ID_MISSING_OR_DUPLICATE'})
            quantity_ids.add(item.get('quantity_id'))
            for name in ['literal_span','measured_variable','clause_span','direction_predicate','qualifier_span','denominator_span']:
                span=item.get(name)
                if span and (not (0<=span['start']<span['end']<=len(title)) or title[span['start']:span['end']]!=span['text']):
                    failures.append({'category':'NONLITERAL_QUANTITY_FIELD','field':name})
    return {'case_id':case['case_id'],'raw':raw,'families':case['families'],
            'actual_facts':actual,'failures':failures,'closed_output_check':'PASS' if not failures else 'FAIL',
            'required_abstentions':case['required_abstentions'],
            'adjudication_limit':'Closed expected facts/quantities/fields mechanically checked; prose abstention rationale and field entailment require review.'}

def evaluate_identity(group,bycase):
    rows=[bycase[cid]['actual_facts'] for cid in group['case_ids']]
    status='UNRESOLVED';reason='No qualified definitive atomic identity consumer exists.'
    if all(rows):
        facts=[row[0] for row in rows]
        ids={fact['event_identity'] for fact in facts}
        if group['expected']=='SEPARATE':
            status='PASS' if len(ids)==len(facts) else 'FAIL'
            reason='Diagnostic keys separate.' if status=='PASS' else 'Diagnostic keys collapse separation controls.'
        elif group['expected']=='DISTINCT_CLASSES':
            flattened=[fact for row in rows for fact in row]
            classes={fact['fact_class'] for fact in flattened}
            status='PASS' if {'DISCLOSURE','FORECAST_EXPECTATION','MARKET_REACTION'}<=classes and len({f['event_identity'] for f in flattened})==len(flattened) else 'FAIL'
            reason='Class separation only, not rewrite/session qualification.'
        elif group['expected'].startswith('MERGE') and len(ids)>1:
            status='FAIL';reason='Positive rewrite/update not clustered.'
        elif group['expected']=='ABSTAIN_DEFINITIVE_MERGE':
            status='UNRESOLVED';reason='Session remains unknown; equal proxy keys are tentative and cannot qualify a definitive merge.'
    return {'group_id':group['group_id'],'expected':group['expected'],'status':status,'reason':reason,
            'not_full_B_qualification':True}

def run(name):
    spec=importlib.util.spec_from_file_location('casebook_arena',BASE/'angle_arena_v2.py')
    arena=importlib.util.module_from_spec(spec);spec.loader.exec_module(arena)
    if not name or any(char not in 'abcdefghijklmnopqrstuvwxyz0123456789-' for char in name):raise ValueError('invalid_name')
    artifacts=arena.WORKSPACE/'artifacts/atomic-shadow-v4'
    dest=artifacts/name
    if dest.exists():raise ValueError('artifact_exists_choose_fresh_name')
    bookpath=artifacts/'d067-casebook-v2/casebook.json'
    manifestpath=bookpath.parent/'freeze-manifest.json'
    if sha(bookpath)!=CASEBOOK_SHA or sha(manifestpath)!=MANIFEST_SHA:raise ValueError('immutable_casebook_digest_changed')
    book=json.loads(bookpath.read_text(encoding='utf-8'))
    sys.path.insert(0,str(ROOT/'src'))
    from labflybain.atomic_facts_v4 import extract_atomic_facts
    results=[evaluate_case(case,extract_atomic_facts) for case in book['cases']]
    bycase={row['case_id']:row for row in results}
    identities=[evaluate_identity(group,bycase) for group in book['identity_groups']]
    dest.mkdir(exist_ok=False)
    for filename,value in [('case-results.json',results),('identity-results.json',identities)]:
        with (dest/filename).open('x',encoding='utf-8') as output:json.dump(value,output,indent=2)
    hashes={}
    for source in [ROOT/'src/labflybain/atomic_facts_v4.py',Path(__file__)]:
        relative=source.relative_to(ROOT);target=dest/'source-snapshot'/relative
        target.parent.mkdir(parents=True,exist_ok=True)
        with target.open('xb') as output:output.write(source.read_bytes())
        hashes[relative.as_posix()]=sha(source)
    summary={'casebook_version':book['casebook_version'],'casebook_sha256':CASEBOOK_SHA,
             'freeze_manifest_sha256':MANIFEST_SHA,'source_hashes':hashes,
             'closed_case_verdicts':dict(Counter(row['closed_output_check'] for row in results)),
             'failure_categories':dict(Counter(failure['category'] for row in results for failure in row['failures'])),
             'families':{family:{'case_ids':ids,'failed_case_ids':[cid for cid in ids if bycase[cid]['failures']]} for family,ids in book['family_case_ids'].items()},
             'identity_verdicts':dict(Counter(row['status'] for row in identities)),
             'promotion':'SHADOW_ONLY','extractor_qualified':False,'extractor_frozen':False,
             'runtime_argument_boundary':'raw_title_record_id_observed_at_actors_aliases_only; no case_ids/labels/identity_groups',
             'contestant_replay':False,'gate_A_pass':None,'gate_B_pass':False,'usable_angle_count':None}
    with (dest/'summary.json').open('x',encoding='utf-8') as output:json.dump(summary,output,indent=2)
    return summary

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--name',required=True)
    args=parser.parse_args();summary=run(args.name)
    print(json.dumps({key:value for key,value in summary.items() if key!='families'},indent=2))
