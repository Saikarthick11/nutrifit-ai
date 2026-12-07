"""Live Gemini/USDA with isolated temporary storage; no personal records written."""
import sys,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'backend'))
from fastapi.testclient import TestClient
from main import create_app
from storage import Store
import argparse
parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,default=ROOT/'evaluation/results/live_workflow.json');args=parser.parse_args()
rows=[]
step='start'
with TestClient(create_app(Store('sqlite:///:memory:'))) as c:
 try:
  s=c.post('/conversations',json={'mode':'llm'}).json();path='/conversations/'+s['id']
  step='extraction'
  r=c.post(path+'/messages',json={'version':s['version'],'text':'I ate 100 grams of raw banana and walked for 20 minutes today'});r.raise_for_status();s=r.json()
  assert s['status']=='nutrition' and s['extraction']['intent']=='mixed_log'
  step='nutrition'
  r=c.post(path+'/nutrition',json={'version':s['version'],'food_index':0,'fdc_id':2709224,'grams':100});r.raise_for_status();s=r.json()
  assert s['status']=='ready'
  step='confirmation'
  r=c.post(path+'/confirm',json={'version':s['version']});r.raise_for_status();saved=r.json()
  c.post(path+'/confirm',json={'version':s['version']}).raise_for_status()
  step='history'
  day=saved['extraction']['date'];h=c.get('/history',params={'start':day,'end':day}).json()
  assert len(h['records'])==1 and h['records'][0]['extraction']['workouts'][0]['duration_minutes']==20
  assert h['known_totals']['kcal']==saved['nutrition']['0']['nutrients']['kcal']
  step='answer'
  answer=c.post('/answers',json={'scope':'questions','text':'How long did I exercise today'});answer.raise_for_status()
  assert '20 minutes' in answer.json()['reply']
  rows.append({'passed':True,'scope':'Real Gemini extraction and USDA detail; in-memory DB; save, duplicate retry, history totals and workout answer','food':saved['nutrition']['0']['description'],'calories':h['known_totals']['kcal'],'minutes':20})
 except Exception as exc:rows.append({'passed':False,'error':type(exc).__name__,'stage':step,'prediction':s.get('extraction') if step=='extraction' else None})
args.output.parent.mkdir(parents=True,exist_ok=True)
args.output.write_text(json.dumps(rows,indent=2)+'\n');print(json.dumps(rows))
