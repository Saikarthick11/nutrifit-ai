# Evaluation

Keep app tests in `backend/tests` and `frontend/tests`. This folder contains the datasets, runners, source licenses, and evidence still needed for evaluation.

## Current evidence

- `results/dec01_summary.json`: latest complete paired comparison on 200 known synthetic cases. Rule-based: 155/200 without follow-ups, 200/200 with them. Gemini: 147/200 and 192/200. Its raw baseline, Gemini and dialogue files are retained.
- `results/dec01_final_baseline.json`: post-fix rule-based run, 155/200 and 200/200.
- `results/dec01_final_llm.json`: post-fix Gemini rerun, quota-blocked. 16 rows recorded, including two rate-limit failures; 384 unattempted. It is not a completed comparison.
- `results/dec01_fresh_results.json`: first run on 20 new synthetic sentences. Rule-based 13/20 and 16/20; Gemini 16/20 and 20/20. `dec01_repaired_baseline.json` is the separate post-fix regression rerun, 16/20 and 20/20.
- `results/dec01_dialogue_recheck_results.json`: 25/25 turns passed across the 11 previously failing Gemini dialogues. Earlier failures remain in the complete-run evidence.
- Matching and summary predictions/scores: 20/20 each. Planner: 10/10. `dec01_food_screening_final.json` retains the live USDA candidate evidence used for matching fixes.

These are synthetic and known regression cases, not independent human-reviewed accuracy. Do not merge partial or post-fix results into earlier complete comparisons.

## Resume the pending run

From the project root, once quota is available:

```sh
backend/.venv/bin/python evaluation/run_v2_live.py
```

The runner checks implementation hashes and retains already recorded failures. Use a new output filename for a separate clean experiment. Never overwrite a completed experiment to improve its score.

## Files still used

- `datasets/v2_prepared/`: 200 extraction cases, dialogues, food matching, summaries and planner fixtures.
- `datasets/dec01_fresh_20.json` and `dec01_dialogue_recheck.json`: datasets for the retained follow-up evaluations.
- `public_data/`: source datasets, provenance and required licenses.
- `checkpoint_completion/`: API, persistence, workout/public-corpus and nutrition-calculation evidence.
- `annotation/`: postponed independent-review materials; no completed human agreement is claimed.
- `DEMO_GUIDE.md` and `USDA_OUTAGE_PROTECTION.md`: demo instructions and implemented outage behaviour.
- Python/JavaScript runners and tests: reproducible evaluation and scoring.

Teammate setup issue: resolved by the user. Human review remains postponed; final report/demo preparation remains deferred. Latest app verification: 153 backend tests and 22 frontend tests passed; the subsequently added independent-database isolation test also passed. Mobile portion controls were checked at 390px and 320px.
