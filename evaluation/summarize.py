"""Summarize a fixed extraction run without altering predictions or scoring."""
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path


def summarize(dataset, report):
    cases = {c['id']: c for c in dataset}
    rows = report['cases']
    expected_keys = {(i,m,c) for i in cases for m in ['baseline','llm'] for c in [False,True]}
    keys = [(r['id'],r['mode'],r['clarification']) for r in rows]
    assert len(keys)==len(set(keys)) and set(keys)==expected_keys, 'Incomplete or duplicated paired evaluation'
    lines = ['# NutriFit reserved-case evaluation', '',
             'Synthetic, case-held-out evaluation with AI-assisted label review and user authorization. This is not an independent human-labelled or unseen-task-family benchmark.', '',
             'Scope: structured extraction and scripted clarification. This does not measure USDA accuracy, saved-record behavior, response quality, mobile layout, or real user completion time.', '',
             '## Overall results', '',
             '| Method | Follow-up | Exact match | Intent correct | Valid output | Slot accuracy |',
             '|---|---|---|---|---|---|']
    for m in ['baseline','llm']:
        for clarify in [False,True]:
            group=[r for r in rows if r['mode']==m and r['clarification']==clarify]
            n=len(group)
            counts=[sum(r[k] for r in group) for k in ['exact_match','intent_correct','valid_output']]
            accuracy=sum(r['slot_correct'] for r in group)/sum(r['slot_count'] for r in group)
            lines.append(f"| {m} | {clarify} | {counts[0]}/{n} | {counts[1]}/{n} | {counts[2]}/{n} | {accuracy:.1%} |")
    lines += ['', 'Exact match uses the final target in both conditions. Without follow-up, missing information cannot be recovered; that score is not pure initial-understanding accuracy. Strict capitalization, names and units can also cause mismatches. Slot accuracy scores expected fields; extra fields are tracked separately in the raw report.', '', '## Results by category', '', '| Method | Follow-up | Category | Exact match | Intent correct | Slot accuracy | Complete |', '|---|---|---|---|---|---|---|']
    for m in ['baseline','llm']:
        for clarify in [False,True]:
            for category in sorted({c['category'] for c in dataset}):
                g=[r for r in rows if r['mode']==m and r['clarification']==clarify and cases[r['id']]['category']==category]
                n=len(g);slot=sum(r['slot_correct'] for r in g)/sum(r['slot_count'] for r in g)
                lines.append(f"| {m} | {clarify} | {category} | {sum(r['exact_match'] for r in g)}/{n} | {sum(r['intent_correct'] for r in g)}/{n} | {slot:.1%} | {sum(r['complete'] for r in g)}/{n} |")
    lines += ['', 'Completeness is not correctness. Unknown-intent and deliberately unanswered cases may correctly remain incomplete.', '', '## Operational checks', '', f"- Errors: {dict(Counter(r['error'] for r in rows if r['error'])) or 'none'}", f"- Gemini attempts: {sum(r.get('provider_attempts',0) for r in rows)}", f"- Dataset SHA-256: `{report['dataset_sha256']}`", f"- Model: `{report['model']}`", f"- Prompt version: `{report['prompt_version']}`", f"- Normalization version: `{report.get('normalization_version','unrecorded')}`", '- Elapsed seconds include pacing and retry waits. They are not user task-completion time.', '', '## Follow-up-condition mismatches', '']
    failures=[]
    for r in rows:
        if not r['clarification'] or r['exact_match']:continue
        c=cases[r['id']]
        failures.append({'id':r['id'],'mode':r['mode'],'input':c['text'],'answers':c['answers'],'expected':c['expected'],'prediction':r['prediction'],'error':r['error']})
        lines += [f"### {r['mode']} / {r['id']}", '', c['text'], '', 'Expected:', '```json', json.dumps(c['expected'],ensure_ascii=False), '```', 'Observed:', '```json', json.dumps(r['prediction'],ensure_ascii=False), '```', '']
    return '\n'.join(lines)+'\n', failures

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--dataset',type=Path,required=True);p.add_argument('--report',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    report=json.loads(a.report.read_text());assert report['dataset_sha256']==hashlib.sha256(a.dataset.read_bytes()).hexdigest()
    text,failures=summarize(json.loads(a.dataset.read_text()),report)
    a.output.write_text(text);a.output.with_suffix('.failures.json').write_text(json.dumps(failures,indent=2)+'\n')
    print(f'Wrote report and {len(failures)} follow-up mismatches.')
