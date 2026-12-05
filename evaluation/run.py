"""Paired 2x2 extraction benchmark. No nutrition calls and no records saved."""
import argparse
import hashlib
import json
import os
import platform
import sys
import time
from datetime import date, datetime, timezone
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from dotenv import load_dotenv
from extraction import baseline, llm, missing_slots, question, PROMPT_VERSION, PROMPT, gemini_model, NORMALIZATION_VERSION
from models import Extraction
load_dotenv(Path(__file__).resolve().parents[1]/'backend'/'.env')

class PacedGemini:
    """Pace every provider call, including clarification turns and retries."""
    def __init__(self, interval=6.0, retries=3, call=llm, clock=time.monotonic, sleep=time.sleep):
        self.interval = interval
        self.retries = retries
        self.call = call
        self.clock = clock
        self.sleep = sleep
        self.last_start = None
        self.attempts = 0
        self.retry_count = 0
        self.wait_seconds = 0.0

    def wait(self, seconds):
        if seconds > 0:
            self.sleep(seconds)
            self.wait_seconds += seconds

    def __call__(self, *args):
        for attempt in range(self.retries + 1):
            if self.last_start is not None:
                self.wait(max(0, self.interval - (self.clock() - self.last_start)))
            self.last_start = self.clock()
            self.attempts += 1
            try:
                return self.call(*args)
            except RuntimeError as exc:
                # Match only the application's sanitized rate-limit error.
                if 'Gemini quota or rate limit reached.' not in str(exc) or attempt == self.retries:
                    raise
                self.retry_count += 1
                print('Temporary Gemini limit; waiting 60 seconds before retrying.', flush=True)
                self.wait(60)


def flatten(value,prefix=''):
    if isinstance(value,dict):
        return {p:v for k,x in value.items() for p,v in flatten(x,f'{prefix}.{k}' if prefix else k).items()}
    if isinstance(value,list):
        return {p:v for i,x in enumerate(value) for p,v in flatten(x,f'{prefix}.{i}').items()} if value else {prefix:[]}
    return {prefix:value}

def annotated_prediction(predicted,expected):
    """Legacy fixtures do not annotate optional meal context. Keep raw predictions intact."""
    return {k:v for k,v in predicted.items() if k not in ('meal_type','notes') or k in expected}


def run_case(case,mode,clarify,provider=None):
    provider = provider or llm
    waits_before = getattr(provider, "wait_seconds", 0)
    attempts_before = getattr(provider, "attempts", 0)
    start=time.perf_counter(); messages=[]; draft=None; error=None; turns=0
    try:
        text=case['text']
        for _ in range(8):
            turns+=1; messages.append({'role':'user','content':text})
            draft=provider(messages,date.fromisoformat(case['reference_date']),draft) if mode=='llm' else baseline(text,date.fromisoformat(case['reference_date']),draft)
            missing=missing_slots(draft)
            if not clarify or not missing: break
            text=case.get('answers',{}).get(missing[0])
            if text is None: break
            messages.append({'role':'assistant','content':question(draft)})
    except Exception as e: error='rate_limit' if isinstance(e, RuntimeError) and 'Gemini quota or rate limit reached.' in str(e) else getattr(e,'code',type(e).__name__)  # Do not log provider request URLs or credentials.
    predicted=draft.model_dump(mode='json') if draft and not error else {}
    expected=Extraction.model_validate(case['expected']).model_dump(mode='json',include=set(case['expected']))
    scored=annotated_prediction(predicted,case['expected'])
    gold=flatten(expected); actual=flatten(scored)
    return {'id':case['id'],'mode':mode,'clarification':clarify,'valid_output':error is None and draft is not None,'intent_correct':predicted.get('intent')==expected['intent'],'exact_match':scored==expected,'slot_correct':sum(actual.get(k,object())==v for k,v in gold.items()),'slot_count':len(gold),'extra_slots':len(set(actual)-set(gold)),'complete':bool(draft and not error and not missing_slots(draft)),'turns':turns,'seconds':round(time.perf_counter()-start,4),'wait_seconds':round(getattr(provider, 'wait_seconds', 0)-waits_before,4),'provider_attempts':getattr(provider, 'attempts', 0)-attempts_before,'error':error,'prediction':predicted}

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--modes',nargs='+',choices=['baseline','llm'],default=['baseline']);parser.add_argument('--output',default='results/run.json');parser.add_argument('--dataset',type=Path,default=Path(__file__).with_name('smoke_cases.json'));parser.add_argument('--request-interval',type=float,default=6.0);parser.add_argument('--rate-limit-retries',type=int,default=3);args=parser.parse_args()
    if args.request_interval < 0 or args.rate_limit_retries < 0: parser.error('Pacing and retry settings cannot be negative.')
    provider=PacedGemini(args.request_interval,args.rate_limit_retries)
    data_path=args.dataset;cases=json.loads(data_path.read_text());rows=[]
    if not cases: parser.error('Dataset must contain at least one case.')
    for mode in args.modes:
        for clarify in [False,True]:
            for case in cases:
                rows.append(run_case(case,mode,clarify,provider))
                checkpoint=Path(args.output).with_suffix('.partial.json')
                checkpoint.parent.mkdir(parents=True,exist_ok=True)
                checkpoint.write_text(json.dumps({'status':'in_progress','cases':rows},indent=2))
                print(f"Completed {len(rows)}/{len(cases)*len(args.modes)*2}: {case['id']} ({mode}, clarification={clarify})",flush=True)
    summaries=[]
    for mode in args.modes:
        for clarify in [False,True]:
            group=[r for r in rows if r['mode']==mode and r['clarification']==clarify]
            summaries.append({'mode':mode,'clarification':clarify,'n':len(group),**{metric:round(sum(r[metric] for r in group)/len(group),4) for metric in ['valid_output','intent_correct','exact_match','complete','turns','seconds']},'slot_accuracy':round(sum(r['slot_correct'] for r in group)/sum(r['slot_count'] for r in group),4)})
    report={'created_utc':datetime.now(timezone.utc).isoformat(),'dataset_sha256':hashlib.sha256(data_path.read_bytes()).hexdigest(),'normalization_version':NORMALIZATION_VERSION,'prompt_version':PROMPT_VERSION,'prompt_sha256':hashlib.sha256(PROMPT.encode()).hexdigest(),'request_interval_seconds':args.request_interval,'rate_limit_retries':args.rate_limit_retries,'provider':'gemini','model':gemini_model(),'python':platform.python_version(),'dataset_file':data_path.name,'review_status':sorted({c.get('review_status','development_smoke') for c in cases}),'note':'Optional meal_type/notes are scored only when annotated in the fixture; full raw predictions are retained. Synthetic extraction evaluation. Do not describe unreviewed candidate cases as a frozen held-out benchmark. Completeness is not correctness. Exact match uses the final target in both clarification conditions. Seconds include pacing/retry waits; per-case wait_seconds reports those separately. This is not input-to-saved-record time. No nutrition calls or record saves.','summary':summaries,'cases':rows}
    path=Path(args.output);path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(report,indent=2));print(json.dumps(summaries,indent=2))
if __name__=='__main__': main()
