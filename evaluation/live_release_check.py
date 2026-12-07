"""Development smoke checks, not an unseen accuracy benchmark."""
import json,sys,time
from pathlib import Path
from datetime import date
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'backend'))
from dotenv import load_dotenv
from extraction import llm,missing_slots
import nutrition
load_dotenv(ROOT/'backend/.env')
(ROOT/'evaluation/results').mkdir(parents=True,exist_ok=True)
rows=[]
checks=[('mixed',['I ate 2 eggs and walked for 30 minutes today'],'mixed_log'),('mixed_followup',['I ate 2 eggs and walked today','25 minutes'],'mixed_log'),('muffin',['I drank orange juice and ate a muffin today','180 milliliters'],'meal_log'),('week',['Show my logged calories this week.'],'history'),('unknown_food',['I ate something today but cannot remember what it was.'],'meal_log'),('workout',['Yesterday I jogged for 1 hour and 15 minutes.'],'workout_log')]
for name,texts,intent in checks:
 messages=[];previous=None;row={'check':name}
 try:
  for text in texts:
   messages.append({'role':'user','content':text});previous=llm(messages,date(2026,11,28),previous)
   messages.append({'role':'assistant','content':str(missing_slots(previous))});time.sleep(6)
  e=previous;ok=e.intent==intent
  if name.startswith('mixed'):ok=ok and len(e.foods)==1 and e.foods[0].quantity==2 and len(e.workouts)==1 and e.workouts[0].duration_minutes==(25 if name=='mixed_followup' else 30)
  if name=='muffin':ok=ok and len(e.foods)==2 and e.foods[1].quantity==1 and e.foods[0].quantity==180
  if name=='week':ok=ok and str(e.date)=='2026-11-23' and str(e.end_date)=='2026-11-28'
  if name=='unknown_food':ok=ok and e.foods==[]
  if name=='workout':ok=ok and e.workouts[0].name=='jogging' and e.workouts[0].duration_minutes==75
  row.update(passed=ok,extraction=e.model_dump(mode='json'))
 except Exception as exc:row.update(passed=False,error=type(exc).__name__,message=str(exc) if isinstance(exc,RuntimeError) else 'Request failed; no upstream details logged.')
 rows.append(row);print(name,row['passed'],flush=True)
 (ROOT/'evaluation/results/live_release.json').write_text(json.dumps(rows,indent=2)+'\n')
for query in ['rice white cooked no added fat','egg whole cooked hard boiled','bread whole wheat toasted']:
 row={'check':'USDA '+query}
 try:row.update(matches=nutrition.search(query),passed=True)
 except RuntimeError as exc:row.update(passed=False,message=str(exc))
 rows.append(row);print(row['check'],row['passed'],flush=True)
 (ROOT/'evaluation/results/live_release.json').write_text(json.dumps(rows,indent=2)+'\n')
