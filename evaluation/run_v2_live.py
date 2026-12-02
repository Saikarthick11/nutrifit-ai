"""Checkpointed live extraction run. Stops rather than burning calls after quota failures."""
import json,hashlib,argparse
from pathlib import Path
from datetime import datetime,timezone
from run import run_case,PacedGemini,PROMPT_VERSION,NORMALIZATION_VERSION,gemini_model
from models import Extraction
ROOT=Path(__file__).parent;data=ROOT/'datasets/v2_prepared/extraction_200.json';out=ROOT/'results/dec01_final_llm.json'
parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,default=out);args=parser.parse_args();out=args.output
implementation={name:hashlib.sha256((ROOT.parent/'backend'/name).read_bytes()).hexdigest() for name in ['extraction.py','models.py']}
cases=json.loads(data.read_text());digest=hashlib.sha256(data.read_bytes()).hexdigest()
report={'implementation_sha256':implementation,'status':'running','dataset_sha256':digest,'prompt_version':PROMPT_VERSION,'normalization_version':NORMALIZATION_VERSION,'model':gemini_model(),'scope':'Prepared synthetic validation; not human-labelled or unseen-family evidence. Failed quota case retained; unattempted cases separate.','cases':[]}
if out.exists():
 report=json.loads(out.read_text());assert report['dataset_sha256']==digest and report['prompt_version']==PROMPT_VERSION
if report.get('implementation_sha256')!=implementation:raise SystemExit('Implementation differs from checkpoint; use a new output file.')
report['pairing']='Clarification branch reuses the exact successful no-follow-up first-turn prediction, then makes live calls only for follow-ups. No-follow-up errors are retained in both branches without a second call.'
report['operational_note']='Checkpointed run; first-turn predictions are paired. Results are not merged across implementation hashes.'
seen={(r['id'],r['clarification']) for r in report['cases']};provider=PacedGemini(interval=6.0,retries=0)
for clarify in [False,True]:
 for case in cases:
  if (case['id'],clarify) in seen:continue
  if clarify:
   initial=next(r for r in report['cases'] if r['id']==case['id'] and not r['clarification'])
   if initial['error']:
    row={**initial,'clarification':True,'reused_initial':True,'reused_initial_error':True}
   else:
    def paired(messages,day,previous):
     if previous is None:return Extraction.model_validate(initial['prediction'])
     return provider(messages,day,previous)
    row=run_case(case,'llm',clarify,paired);row['reused_initial']=True
  else:row=run_case(case,'llm',clarify,provider)
  report['cases'].append(row);report['updated_utc']=datetime.now(timezone.utc).isoformat()
  live_quota_failure=row['error']=='rate_limit' and not row.get('reused_initial_error',False)
  report['status']='quota_blocked' if live_quota_failure else 'running';report['unattempted']=400-len(report['cases'])
  out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(report,indent=2)+'\n')
  print(len(report['cases']),'/400',case['id'],clarify,'match',row['exact_match'],'error',row['error'],flush=True)
  if live_quota_failure:raise SystemExit(2)
report['status']='complete';out.write_text(json.dumps(report,indent=2)+'\n')
