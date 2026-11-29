"""Additional metrics from immutable predictions; no API calls or label changes."""
import argparse,json,hashlib
from collections import Counter
from pathlib import Path
INTENTS=['meal_log','workout_log','history','unknown']
def prf(tp,fp,fn):
 p=tp/(tp+fp) if tp+fp else 0; r=tp/(tp+fn) if tp+fn else 0
 return {'precision':p,'recall':r,'f1':2*p*r/(p+r) if p+r else 0,'tp':tp,'fp':fp,'fn':fn}
def entities(frame):
 return Counter((kind,x['name']) for kind in ['foods','workouts'] for x in frame.get(kind,[]))
def links(frame):
 return Counter((x['name'],x['quantity'],x.get('unit')) for x in frame.get('foods',[]) if x.get('quantity') is not None)
def score(rows,cases,target='expected'):
 counts=Counter();gold_links=matched_links=0;intent={}
 for row in rows:
  gold=cases[row['id']][target];pred=row['prediction'];g=entities(gold);p=entities(pred)
  counts.update(tp=sum((g&p).values()),fp=sum((p-g).values()),fn=sum((g-p).values()))
  g=links(gold);p=links(pred);gold_links+=sum(g.values());matched_links+=sum((g&p).values())
 labels=INTENTS+(['mixed_log'] if any(cases[r['id']][target]['intent']=='mixed_log' or r['prediction'].get('intent')=='mixed_log' for r in rows) else [])
 for label in labels:
  tp=sum(cases[r['id']][target]['intent']==label and r['prediction'].get('intent')==label for r in rows)
  fp=sum(cases[r['id']][target]['intent']!=label and r['prediction'].get('intent')==label for r in rows)
  fn=sum(cases[r['id']][target]['intent']==label and r['prediction'].get('intent')!=label for r in rows)
  intent[label]=prf(tp,fp,fn)
 return {'n':len(rows),'entity_name_micro':prf(counts['tp'],counts['fp'],counts['fn']),'intent_macro_f1':sum(v['f1'] for v in intent.values())/len(labels),'intent_per_class':intent,'quantity_name_unit_link_accuracy':matched_links/gold_links if gold_links else None,'quantity_links_correct':matched_links,'quantity_links_expected':gold_links,'valid_output_rate':sum(r['valid_output'] for r in rows)/len(rows)}
def build(data,report):
 cases={c['id']:c for c in data};out=[]
 for mode in ['baseline','llm']:
  for clarify in [False,True]:
   rows=[r for r in report['cases'] if r['mode']==mode and r['clarification']==clarify]
   out.append({'mode':mode,'clarification':clarify,'target':'expected',**score(rows,cases)})
 return {'definitions':{'entities':'Exact case-sensitive typed entity-name multiset; duplicate occurrences counted. This is NOT character-span NER F1.','links':'Correct (food name, explicit numeric quantity, unit) tuples divided by expected tuples with known quantity. Missing predictions and wrong names count as incorrect.','intent':'Unweighted macro F1 over meal_log, workout_log, history, unknown; include mixed_log when present in targets or predictions. Undefined per-class F1 is zero.','target':'Final targets in all settings; initial evidence scores separately provided for no-follow-up rows.','valid_output':'Successful schema-validated extraction; includes provider failures as invalid, so not isolated JSON-format compliance.'},'summary':out,'initial_evidence_no_followup':[{'mode':m,**score([r for r in report['cases'] if r['mode']==m and not r['clarification']],cases,'initial_expected')} for m in ['baseline','llm']]}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--dataset',type=Path,required=True);p.add_argument('--report',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 report=json.loads(a.report.read_text());assert hashlib.sha256(a.dataset.read_bytes()).hexdigest()==report['dataset_sha256']
 out=build(json.loads(a.dataset.read_text()),report);a.output.write_text(json.dumps(out,indent=2)+'\n')
 for r in out['summary']: print(r['mode'],r['clarification'],'entity F1',round(r['entity_name_micro']['f1'],3),'intent macro-F1',round(r['intent_macro_f1'],3),'link accuracy',round(r['quantity_name_unit_link_accuracy'],3))
