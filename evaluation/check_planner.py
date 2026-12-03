import sys,json,time,argparse
from pathlib import Path
from datetime import date
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'backend'))
from dotenv import load_dotenv
load_dotenv(ROOT/'backend/.env')
from answers import Ask,plan_question
parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,default=ROOT/'evaluation/results/dec01_planner_results.json');args=parser.parse_args()
rows=[]
for c in json.loads((ROOT/'evaluation/datasets/v2_prepared/planner_10.json').read_text()):
 start=time.monotonic();row={'id':c['id']}
 try:
  p=plan_question(Ask(text=c['text'],scope=c['scope']),date(2026,11,28)).model_dump(mode='json');e=c['expected']
  row.update(passed=p['topic']=='unsupported' if e['topic']=='unsupported' else {k:v for k,v in p.items() if k in e}==e,prediction=p)
 except Exception as exc:row.update(passed=False,error=type(exc).__name__)
 rows.append(row)
 args.output.write_text(json.dumps({'scope':'Ten prepared query-plan checks; unsupported requests scored by topic only, because no date query is executed. Not human-validated.','rows':rows},indent=2)+'\n')
 print(c['id'],row['passed'],flush=True);time.sleep(max(0,4.5-(time.monotonic()-start)))
