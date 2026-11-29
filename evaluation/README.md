# Evaluation

## Current work

- `datasets/v2_prepared/`: current extraction, dialogue, food matching, summary and planner cases.
- `results/v3_baseline.json`: latest rule-based extraction results (200/200 with follow-up answers; 155/200 without).
- `results/v3_dialogues_baseline.json`: latest dialogue checks (126/126 turns).
- `results/v2_matching_fixed_*`: food-matching results after the suitability fix (20/20).
- `results/v2_llm.json`: incomplete Gemini run; retain its checkpoint to resume and account for failures.
- `results/v2_summary*` and `v2_ui_checks.json`: summary and layout evidence.

These are synthetic, known validation cases, not independent human labels or unseen-data accuracy. Backend regression tests live in `backend/tests/`.

## Commands

Run from the project root:

```sh
backend/.venv/bin/python evaluation/run.py --modes baseline --dataset evaluation/datasets/v2_prepared/extraction_200.json --output evaluation/results/v3_baseline.json
backend/.venv/bin/python evaluation/run_dialogues.py --mode baseline --output evaluation/results/v3_dialogues_baseline.json
backend/.venv/bin/python evaluation/validate_prepared.py
node evaluation/collect_matching.mjs
```

`run_v2_live.py` resumes the partial Gemini experiment; it requires quota and credentials. Application changes since that run must be accounted for before combining results. `check_planner.py` runs live planner checks. `score_prepared.py`, `summarize.py`, and `summarize_v2.py` calculate results; the v2 summary describes the historical v2 run, not the later fixes.

## Supporting files still in use

- `datasets/v1_1_frozen/`, `results/test_frozen_20261128.json`, and `FINAL_EVALUATION_20261128*`: original frozen experiment and its evidence.
- Earlier v2 baseline/matching results and implementation manifest: before-fix evidence for reported improvements.
- `checkpoint_completion/`: API, persistence, public-corpus and USDA verification evidence.
- `public_data/` and `public_ner.py`: public-source samples, required source files and licenses.
- `annotation/`: postponed independent-review materials and agreement calculator; no completed human agreement is claimed.
- Remaining runners, validators and their tests: reproducibility and regression checks.
- Report/demo drafts and outage notes: retained for the final project stage.

Removed obsolete development runs, redundant partial files with completed results, the superseded expansion draft, the original draft duplicated by the frozen dataset, unused public-data extras, and Python caches. Original failures and incomplete live results were retained.
