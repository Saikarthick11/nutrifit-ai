"""Explicitly invoked dialogue extraction regression; does not save personal records."""
import argparse,json,sys,hashlib
from pathlib import Path
from datetime import date
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from extraction import baseline,question,missing_slots
from models import Extraction
from conversation_help import conversational_reply
from run import PacedGemini,annotated_prediction
from validate_prepared import missing

def main():
 p=argparse.ArgumentParser();p.add_argument('--mode',choices=['baseline','llm'],required=True);p.add_argument('--dataset',type=Path,default=Path(__file__).parent/'datasets/v2_prepared/dialogues_60.json');p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 provider=PacedGemini(interval=4.5,retries=1);rows=[]
 for case in json.loads(a.dataset.read_text()):
  draft=None;messages=[]
  for i,turn in enumerate(case['turns']):
   messages.append({'role':'user','content':turn['text']});error=None
   try:
    # Social/help replies preserve the draft as in the app; no synthetic gold state is injected.
    help_reply=conversational_reply(turn['text'],draft)
    if not help_reply:draft=provider(messages,date.fromisoformat(case['reference_date']),draft) if a.mode=='llm' else baseline(turn['text'],date.fromisoformat(case['reference_date']),draft)
    pred=draft.model_dump(mode='json') if draft else {};actual=missing_slots(draft) if draft else ['intent']
    messages.append({'role':'assistant','content':help_reply or question(draft) or 'Ready to review.'})
   except Exception as exc:pred={};actual=[];error='rate_limit' if isinstance(exc,RuntimeError) and 'Gemini quota or rate limit reached.' in str(exc) else next((label for prefix,label in [('Gemini took too long','timeout'),('Gemini returned an invalid','invalid_extraction'),('Gemini did not complete','incomplete_output'),('Gemini returned no structured','empty_output'),('Unable to reach Gemini','transport_error'),('Google returned a different model','model_mismatch'),('Gemini request failed','upstream_failure')] if isinstance(exc,RuntimeError) and str(exc).startswith(prefix)),type(exc).__name__)
   gold=turn['expected'];expected=missing(gold)
   rows.append(dict(id=case['id'],turn=i+1,exact_match=annotated_prediction(pred,gold)==gold,prediction=pred,error=error,unexpected_missing_slots=sorted(set(actual)-set(expected)),omitted_missing_slots=sorted(set(expected)-set(actual))))
   if error=='rate_limit':break
  a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps({'scope':'Scripted-turn extraction adapter with help handling, not persisted API workflows. Slot differences are clarification proxies, not a human unnecessary-question judgment.','status':'quota_blocked' if error=='rate_limit' else 'in_progress','mode':a.mode,'dataset_sha256':hashlib.sha256(a.dataset.read_bytes()).hexdigest(),'rows':rows},indent=2)+'\n')
  if error=='rate_limit':raise SystemExit(2)
 result=json.loads(a.output.read_text());result['status']='complete';a.output.write_text(json.dumps(result,indent=2)+'\n')
 print('Saved',len(rows),'turn results. Errors remain in results; do not treat this as unseen data.')
if __name__=='__main__':main()
