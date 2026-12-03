"""Static dataset checks only: never executes extractors or external APIs."""
import json,sys,hashlib
from pathlib import Path
from collections import Counter
from datetime import date
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from models import Extraction
ROOT=Path(__file__).parent/'datasets/v2_prepared'
def load(n):return json.loads((ROOT/n).read_text())
def missing(e):
 result=[]
 if e['intent']=='unknown':return ['intent']
 if e['intent'] in ('meal_log','mixed_log'):
  if not e['foods']:result.append('foods')
  for i,f in enumerate(e['foods']):
   for k in ('quantity','unit'):
    if f[k] is None:result.append(f'foods.{i}.{k}')
 if e['intent'] in ('workout_log','mixed_log'):
  if not e['workouts']:result.append('workouts')
  for i,w in enumerate(e['workouts']):
   if w['duration_minutes'] is None:result.append(f'workouts.{i}.duration_minutes')
 if e['date'] is None:result.append('date')
 if e['intent']=='history' and e['end_date'] is None:result.append('end_date')
 return result

def check_frame(e,reference):
 assert Extraction.model_validate(e).model_dump(mode='json',include=set(e))==e
 if e['date']:assert e['date']<=reference
 if e['end_date']:assert e['date']<=e['end_date']<=reference
 if e['intent'] in ('meal_log','workout_log','mixed_log'):assert e['end_date'] is None
 if e['intent']=='meal_log':assert not e['workouts']
 if e['intent']=='workout_log':assert not e['foods']
 if e['intent']=='unknown':assert e==dict(intent='unknown',foods=[],workouts=[],date=None,end_date=None)

def validate():
 manifest=load('manifest.json')
 for name,digest in manifest['files'].items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
 cases=load('extraction_200.json');assert len(cases)==200
 assert len({c['id'] for c in cases})==200 and len({' '.join(c['text'].lower().split()) for c in cases})==200
 for c in cases:
  for e in [c['initial_expected'],c['expected']]:check_frame(e,c['reference_date'])
  assert set(c['answers'])<=set(missing(c['initial_expected'])),c['id']
  if c['answers']:assert not missing(c['expected']),c['id']
  else:assert c['initial_expected']==c['expected']
 dialogues=load('dialogues_60.json');assert len(dialogues)==60 and len({c['id'] for c in dialogues})==60
 for c in dialogues:
  assert len(c['turns'])>=2
  for turn in c['turns']:check_frame(turn['expected'],c['reference_date'])
 for c in load('food_matching_20.json'):
  assert set(c['acceptable_ids'])<={x['fdc_id'] for x in c['candidates']}
  assert (c['expected_action']=='abstain')==(not c['acceptable_ids'])
 for c in load('summary_20.json'):
  req=c['request'];selected=[r for r in c['records'] if r['confirmed'] and req['start']<=r['date']<=req['end']]
  values=[r[req['field']] for r in selected];known=[v for v in values if v is not None]
  assert c['expected']==dict(record_ids=[r['id'] for r in selected],known_total=sum(known) if known else None,missing_values=len(values)-len(known),no_records=not selected)
 result={'status':'static_checks_passed','model_or_app_evaluation_run':False,'counts':{'extraction':200,'dialogues':60,'food_matching':20,'summary':20},'categories':dict(Counter(c['category'] for c in cases)),'limits':'Schema, bounds, duplicates, answer-slot and fixture arithmetic checks do not establish independent semantic label correctness.'}
 (ROOT/'validation.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':validate()
