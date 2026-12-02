"""Exercise production history and answer formatting with controlled query plans."""
import json,sys
from pathlib import Path
from datetime import date
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'backend'))
from main import create_app
from storage import Store
from fastapi.testclient import TestClient
import answers
cases=json.loads((ROOT/'evaluation/datasets/v2_prepared/summary_20.json').read_text());preds=[]
for case in cases:
 store=Store('sqlite:///:memory:')
 for row in case['records']:
  e={'intent':'mixed_log' if row['minutes'] else 'meal_log','foods':[{'name':'fixture food','quantity':1,'unit':'count'}],'workouts':[{'name':'walking','duration_minutes':row['minutes']}] if row['minutes'] else [],'date':row['date'],'end_date':None}
  n={'0':{'description':'synthetic fixture','grams':100,'nutrients':{'kcal':row['calories'],'protein_g':row['protein'],'carbs_g':None,'fat_g':None}}}
  s={'id':row['id'],'version':0,'status':'draft','extraction':e,'nutrition':n,'messages':[]};store.create(s)
  if row['confirmed']:s['status']='confirmed';store.save(s,0,{'extraction':e,'nutrition':n})
 req=case['request'];start=date.fromisoformat(req['start']);end=date.fromisoformat(req['end']);field=req['field'];topic={'calories':'calories','protein':'protein','minutes':'workouts'}[field]
 with TestClient(create_app(store)) as c,patch('main.today',return_value=date(2026,12,1)),patch('answers.plan_question',return_value=answers.Plan(start=start,end=end,topic=topic)):
  h=c.get('/history',params={'start':str(start),'end':str(end)}).json();response=c.post('/answers',json={'scope':'questions','text':'fixture query'});assert response.status_code==200
  if field=='minutes':vals=[w['duration_minutes'] for r in h['records'] for w in r['extraction']['workouts']];total=sum(vals) if h['records'] else None;unknown=0
  else:
   key='kcal' if field=='calories' else 'protein_g';total=h['known_totals'][key] if h['foods_with_nutrients'][key] else None;unknown=h['foods_missing_nutrients'][key]
  preds.append({'id':case['id'],'result':{'record_ids':[r['id'] for r in h['records']],'known_total':total,'missing_values':unknown,'no_records':not h['records']},'reply':response.json()['reply'],'scope':'Real history endpoint and answer formatter; synthetic database; query planner controlled, not evaluated.'})
 store.engine.dispose()
p=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'evaluation/results/dec01_summary_predictions.json';p.write_text(json.dumps(preds,indent=2)+'\n');print('Collected',len(preds),'production summary fixture results')
