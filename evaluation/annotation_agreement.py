"""Score independently completed annotation sheets; never fabricate missing labels."""
import json,argparse
from pathlib import Path
from collections import Counter

def agreement(a,b):
 if [x['id'] for x in a]!=[x['id'] for x in b]:raise ValueError('Sheets must contain matching ordered IDs')
 if not a or any(x['label'] is None for x in a+b):raise ValueError('Both reviewers must finish every label before scoring')
 labels={'meal_log','workout_log','history','unknown'}
 for x in a+b:
  if not isinstance(x['label'],dict) or x['label'].get('intent') not in labels:raise ValueError('Invalid intent annotation')
 n=len(a);x=Counter(r['label']['intent'] for r in a);y=Counter(r['label']['intent'] for r in b)
 observed=sum(u['label']['intent']==v['label']['intent'] for u,v in zip(a,b))/n
 expected=sum(x[k]*y[k] for k in labels)/(n*n)
 return {'n':n,'intent_agreement':observed,'intent_cohen_kappa':(observed-expected)/(1-expected) if expected<1 else None,'full_frame_agreement':sum(u['label']==v['label'] for u,v in zip(a,b))/n,'disagreements':[u['id'] for u,v in zip(a,b) if u['label']!=v['label']],'note':'Agreement measures consistency between reviewers, not correctness. Kappa is undefined when expected agreement is 1.'}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('reviewer_a',type=Path);p.add_argument('reviewer_b',type=Path);p.add_argument('--output',type=Path,required=True);args=p.parse_args()
 result=agreement(json.loads(args.reviewer_a.read_text()),json.loads(args.reviewer_b.read_text()));args.output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
