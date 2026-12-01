# Evaluation

## Final app verification — December 1

App fixes and the verification pass are complete for the local, single-user prototype. This is not a claim of perfect extraction on arbitrary inputs or a completed independent human study.

- Backend: 153 regression tests passed, including USDA cache persistence, outage fallback, pending nutrition recovery, editing and duplicate-save protection.
- Frontend: 22 tests passed; production build passed. Browser checks at 390px and 320px verified portion controls and no horizontal overflow. The live bread flow now preserves 2 slices automatically from an explicit USDA label even when its amount field is missing. Browser test draft was not saved to the journal.
- Evaluation tooling: 7 tests passed. Food-matching fixtures: 20/20; summary fixtures: 20/20 (controlled query plans).
- Fresh sentence set: `datasets/dec01_fresh_20.json`. First pass: rule-based 13/20 without follow-up and 16/20 with follow-up; Gemini 16/20 and 20/20. These are new synthetic sentences, not human-reviewed labels or independent unseen-family evidence. Results: `results/dec01_fresh_results.json`.
- After observing four rule-based failures, fixes produced 16/20 without follow-up and 20/20 with follow-up on that same set. This is a regression rerun, not a new held-out score: `results/dec01_repaired_baseline.json`. The full known rule-based set remains 155/200 and 200/200: `results/dec01_final_baseline.json`.
- Previously failing Gemini dialogues: all 25 turns across 11 dialogues passed in `results/dec01_dialogue_recheck_results.json`. The two earlier runtime errors did not reproduce; their original causes were not established. They remain failures in the original run. The full 200-case Gemini suite was not rerun after these fixes.
- Live USDA checks exposed additional product mismatches, now covered by regression tests. Search requests now retrieve 25 candidates; 50 was rejected with HTTP 400 during the check. Final screening chooses ordinary orange juice, raw avocado and whole almonds. Evidence: `results/dec01_food_screening_final.json`. This small set does not establish general matching accuracy. Old search caches remain available if the refreshed lookup fails.

Remaining external/deferred items: teammate configuration must be checked on their computer (this machine uses a local PostgreSQL database); independent human label agreement remains unmeasured. No authentication or separate user accounts are implemented. See the main README for separate-computer testing. Report and demo preparation remain deferred as requested.

## Earlier full comparison — December 1

`results/dec01_summary.json` is the preserved full comparison before the final fixes. All 200 cases were run in both conditions: rule-based 155/200 without follow-ups and 200/200 with them; Gemini 147/200 and 192/200. The app implementation stayed unchanged during this run. Rule-based rules were tuned against these known cases; these numbers do not establish general superiority.

Dialogue checks: rule-based 126/126 turns, 60/60 full dialogues; Gemini 112/126 turns, 49/60 full dialogues, including two runtime errors counted as failures. A transient limit was retried successfully. Live planner checks: 10/10 passed. No independent human label agreement is claimed.

Raw evidence uses the `dec01_` prefix. `dec01_failures.json` preserves mismatches. Earlier v2/v3 files below are historical, not unfinished current runs.


## Dataset and historical artifacts

- `datasets/v2_prepared/`: current extraction, dialogue, food matching, summary and planner cases.
- `results/v3_baseline.json`: earlier rule-based extraction results (200/200 with follow-up answers; 155/200 without).
- `results/v3_dialogues_baseline.json`: earlier dialogue checks (126/126 turns).
- `results/v2_matching_fixed_*`: food-matching results after the suitability fix (20/20).
- `results/v2_llm.json`: historical incomplete Gemini run, superseded by the complete dec01 run; retained as evidence.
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

`run_v2_live.py --output evaluation/results/<new-name>.json` runs a checkpointed live experiment; it requires quota and credentials and refuses incompatible implementation checkpoints. Application changes since that run must be accounted for before combining results. `check_planner.py` runs live planner checks. `score_prepared.py`, `summarize.py`, and `summarize_v2.py` calculate results; the v2 summary describes the historical v2 run, not the later fixes.

## Supporting files still in use

- `datasets/v1_1_frozen/`, `results/test_frozen_20261128.json`, and `FINAL_EVALUATION_20261128*`: original frozen experiment and its evidence.
- Earlier v2 baseline/matching results and implementation manifest: before-fix evidence for reported improvements.
- `checkpoint_completion/`: API, persistence, public-corpus and USDA verification evidence.
- `public_data/` and `public_ner.py`: public-source samples, required source files and licenses.
- `annotation/`: postponed independent-review materials and agreement calculator; no completed human agreement is claimed.
- Remaining runners, validators and their tests: reproducibility and regression checks.
- Report/demo drafts and outage notes: retained for the final project stage.

Removed obsolete development runs, redundant partial files with completed results, the superseded expansion draft, the original draft duplicated by the frozen dataset, unused public-data extras, and Python caches. Original failures and incomplete live results were retained.
