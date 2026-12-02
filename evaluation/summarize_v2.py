"""Summarize saved predictions without changing labels or calling services."""
import json,hashlib,argparse
from pathlib import Path
from collections import defaultdict
from extended_metrics import score
ROOT=Path(__file__).parent;DATA=ROOT/'datasets/v2_prepared';RESULTS=ROOT/'results'
parser=argparse.ArgumentParser();parser.add_argument('--prefix',default='dec01');args=parser.parse_args();prefix=args.prefix
cases={c['id']:c for c in json.loads((DATA/'extraction_200.json').read_text())};digest=hashlib.sha256((DATA/'extraction_200.json').read_bytes()).hexdigest();summaries=[]
for file in [f'{prefix}_baseline.json',f'{prefix}_llm.json']:
 path=RESULTS/file
 if not path.exists():continue
 report=json.loads(path.read_text());assert report['dataset_sha256']==digest
 for mode,clarify in sorted({(r['mode'],r['clarification']) for r in report['cases']}):
  rows=[r for r in report['cases'] if r['mode']==mode and r['clarification']==clarify]
  row={'mode':mode,'clarification':clarify,'attempted':len(rows),'planned':200,'exact_match_correct':sum(r['exact_match'] for r in rows),'errors':sum(bool(r['error']) for r in rows),'final_target_metrics':score(rows,cases),'initial_evidence_metrics':score(rows,cases,'initial_expected') if not clarify else None,'mean_turns':sum(r['turns'] for r in rows)/len(rows),'categories':{}}
  for category in sorted({cases[r['id']]['category'] for r in rows}):
   selected=[r for r in rows if cases[r['id']]['category']==category];row['categories'][category]={'correct':sum(r['exact_match'] for r in selected),'attempted':len(selected)}
  summaries.append(row)
dialogues=[]
for mode in ['baseline','llm']:
 path=RESULTS/f'{prefix}_dialogues_{mode}.json'
 if path.exists():
  r=json.loads(path.read_text());groups=defaultdict(list)
  for t in r['rows']:groups[t['id']].append(t)
  dialogues.append({'mode':mode,'dialogues_attempted':len(groups),'turns':len(r['rows']),'exact_turns':sum(t['exact_match'] for t in r['rows']),'all_turns_correct':sum(all(t['exact_match'] for t in ts) for ts in groups.values()),'errors':sum(bool(t['error']) for t in r['rows']),'unexpected_missing_slot_turns':sum(bool(t['unexpected_missing_slots']) for t in r['rows']),'omitted_missing_slot_turns':sum(bool(t['omitted_missing_slots']) for t in r['rows'])})
out={'scope':'Prepared synthetic validation. Case families repeat. No independent human validation or new unseen-family accuracy claim. Partial groups report attempted denominators and planned counts explicitly. Initial evidence metrics score only information in the first message.','extraction':summaries,'dialogues':dialogues}
(RESULTS/f'{prefix}_summary.json').write_text(json.dumps(out,indent=2)+'\n')
for x in summaries: print(x['mode'],x['clarification'],x['exact_match_correct'],'/',x['attempted'],'planned',x['planned'],'errors',x['errors'])
print('dialogues',dialogues)
