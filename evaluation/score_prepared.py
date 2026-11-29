"""Score externally collected predictions against fixed matching/summary fixtures.
Prediction file: list of {id, action, fdc_id} for matching, or {id, result}
for summary. result has record_ids, known_total, missing_values, no_records.
This scorer does not call a model or imply the application's manual matcher is automated.
"""
import argparse,json,hashlib
from pathlib import Path

def main():
 p=argparse.ArgumentParser();p.add_argument('--suite',choices=['matching','summary'],required=True);p.add_argument('--predictions',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 path=Path(__file__).parent/'datasets/v2_prepared'/('food_matching_20.json' if a.suite=='matching' else 'summary_20.json');cases=json.loads(path.read_text());preds=json.loads(a.predictions.read_text())
 assert len({x['id'] for x in preds})==len(preds),'Duplicate prediction IDs'
 assert {x['id'] for x in preds}<={x['id'] for x in cases},'Unknown prediction ID'
 byid={x['id']:x for x in preds};rows=[]
 for c in cases:
  pred=byid.get(c['id'],{})
  if a.suite=='matching':ok=(pred.get('action')=='abstain' and pred.get('fdc_id') is None) if not c['acceptable_ids'] else pred.get('action')=='select' and pred.get('fdc_id') in c['acceptable_ids']
  else:ok=pred.get('result')==c['expected']
  rows.append({'id':c['id'],'passed':ok,'missing':not bool(pred),**({'requires_abstention':not c['acceptable_ids']} if a.suite=='matching' else {})})
 out={'suite':a.suite,'passed':sum(x['passed'] for x in rows),'total':len(rows),'dataset_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'rows':rows,'limits':'Structured fixture scoring only. No free-text unsupported-claim rate, user study, or production food-matcher accuracy inferred.'}
 if a.suite=='matching':out['abstention_correct']=sum(x['passed'] and x['requires_abstention'] for x in rows);out['abstention_total']=sum(x['requires_abstention'] for x in rows)
 a.output.write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
