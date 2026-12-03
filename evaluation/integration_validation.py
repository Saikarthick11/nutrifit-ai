"""60 synthetic API workflows; deterministic fixture nutrition, isolated SQLite.
This validates app orchestration, not live USDA search or Gemini extraction.
"""
import sys,json
from pathlib import Path
from datetime import date
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from fastapi.testclient import TestClient
import main,nutrition
from storage import Store
TODAY=date(2026,11,25)
FOOD={'fdcId':991,'description':'Fictional nutrition validation food','dataType':'SR Legacy','foodPortions':[{'id':1,'amount':1,'gramWeight':50,'modifier':'slice'}],'foodNutrients':[{'nutrient':{'id':1008,'unitName':'kcal'},'amount':200},{'nutrient':{'id':1003,'unitName':'g'},'amount':10},{'nutrient':{'id':1005,'unitName':'g'},'amount':20},{'nutrient':{'id':1004,'unitName':'g'},'amount':5}]}
class Journey:
 def __init__(self,c):self.c=c;self.trace=[];self.question_checks=[];self.s=c.post('/conversations',json={'mode':'baseline'}).json()
 def say(self,text,missing):
  r=self.c.post('/conversations/'+self.s['id']+'/messages',json={'version':self.s['version'],'text':text});assert r.status_code==200,r.text;self.s=r.json()
  actual=self.s['missing_fields'];self.question_checks.append({'expected':missing,'actual':actual,'unnecessary':len(set(actual)-set(missing)),'missing_expected':len(set(missing)-set(actual))})
  self.trace.append({'user':text,'reply':self.s['reply'],'extraction':self.s['extraction'],'expected_missing':missing,'actual_missing':actual});assert actual==missing
 def select(self,index,grams):
  r=self.c.post('/conversations/'+self.s['id']+'/nutrition',json={'version':self.s['version'],'food_index':index,'fdc_id':991,'grams':grams});assert r.status_code==200,r.text;self.s=r.json()
 def save(self):
  r=self.c.post('/conversations/'+self.s['id']+'/confirm',json={'version':self.s['version']});assert r.status_code==200,r.text;self.s=r.json()
  r=self.c.post('/conversations/'+self.s['id']+'/confirm',json={'version':self.s['version']});assert r.status_code==200
 def blocked(self):
  assert self.c.post('/conversations/'+self.s['id']+'/confirm',json={'version':self.s['version']}).status_code==422
 def history(self):return self.c.get('/history?start=2026-11-01&end=2026-11-25').json()
def run_case(family,n):
 with patch.object(main,'today',lambda:TODAY),patch.object(nutrition,'detail',lambda _:FOOD):
  with TestClient(main.create_app(Store('sqlite:///:memory:'))) as c:
   j=Journey(c);quantity=n+1;grams=quantity*50;error=None
   try:
    if family=='count_clarification':
     j.say('I ate eggs today',['foods.0.quantity']);j.blocked();j.say(str(quantity),[]);j.blocked();j.select(0,grams);j.save()
     h=j.history();assert len(h['records'])==1 and h['records'][0]['extraction']['foods'][0]['quantity']==quantity
     assert h['known_totals']=={'kcal':grams*2,'protein_g':grams*.1,'carbs_g':grams*.2,'fat_g':grams*.05}
    elif family=='multi_item_assignment':
     j.say('I ate 2 slices of toast and eggs today',['foods.1.quantity']);j.say(str(quantity),[])
     assert [x['quantity'] for x in j.s['extraction']['foods']]==[2,quantity]
     j.select(0,100);j.blocked();j.select(1,grams);j.save();assert len(j.history()['records'])==1
     assert j.history()['known_totals']['kcal']==(100+grams)*2
    elif family=='active_correction':
     j.say(f'I ate {grams} grams rice today',[]);j.select(0,grams);j.say('Actually half of the rice',[])
     assert j.s['extraction']['foods'][0]['quantity']==grams/2
     assert j.history()['records']==[];j.save();assert j.history()['known_totals']['kcal']==grams
    elif family=='workout_correction':
     j.say('I walked yesterday',['workouts.0.duration_minutes']);j.blocked();j.say(f'{quantity*5} minutes',[])
     j.say(f'I walked {quantity*5+3} minutes yesterday',[]);j.save();h=j.history()
     assert len(h['records'])==1 and h['records'][0]['date']=='2026-11-24'
     assert h['records'][0]['extraction']['workouts'][0]['duration_minutes']==quantity*5+3
    elif family=='history_and_grounding':
     j.say(f'I ate {grams} grams chicken today',[]);j.select(0,grams);j.save()
     r=c.post('/answers',json={'scope':'questions','text':'How much protein did I log today?'});assert r.status_code==200
     assert f'{grams*.1:g} g recorded' in r.json()['reply']
     assert r.json()['source']=='Dashboard / Journal' and len(j.history()['records'])==1
     empty=c.get('/history?start=2026-11-24&end=2026-11-24').json();assert empty['records']==[]
    elif family=='date_and_rejected_requests':
     j.say(f'I ate {quantity} apples',['date']);j.blocked();j.say('yesterday',[]);j.select(0,grams);j.save()
     assert j.history()['records'][0]['date']=='2026-11-24'
     rejected=Journey(c);rejected.say('I did not eat eggs today',['intent']);rejected.blocked()
     assert len(rejected.history()['records'])==1;j.trace+=rejected.trace;j.question_checks+=rejected.question_checks
   except Exception as e:error=f'{type(e).__name__}: {str(e)[:300]}'
   return {'id':f'{family}_{n:02}','family':family,'nutrition_source':'fictional fixture, not live USDA','mode':'baseline API workflow','passed':error is None,'error':error,'trace':j.trace,'question_checks':j.question_checks}
def main_run():
 import argparse
 parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,default=Path(__file__).parent/'checkpoint_completion/integration_results.json');args=parser.parse_args()
 families=['count_clarification','multi_item_assignment','active_correction','workout_correction','history_and_grounding','date_and_rejected_requests']
 rows=[run_case(f,n) for f in families for n in range(10)]
 report={'scope':'Synthetic templated workflow regression suite; 6 scenario families × 10 quantity variations, not 60 independent human-authored conversations. Isolated in-memory SQLite; mocked nutrition details; real baseline extraction and app endpoints. No personal records touched.','total':len(rows),'passed':sum(r['passed'] for r in rows),'unnecessary_missing_field_flags':sum(q['unnecessary'] for r in rows for q in r['question_checks']),'missing_expected_flags':sum(q['missing_expected'] for r in rows for q in r['question_checks']),'rows':rows}
 path=args.output;path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(report,indent=2)+'\n');print({k:v for k,v in report.items() if k!='rows'})
 for r in rows:
  if not r['passed']:print(r['id'],r['error'])
 if not all(r['passed'] for r in rows):sys.exit(1)
if __name__=='__main__':main_run()
