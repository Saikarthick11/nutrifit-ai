# Evaluation

The extraction experiment compares rule-based and Gemini methods with clarification enabled and disabled. Both use the same 200 synthetic cases, fixed reference dates, and scripted follow-up answers.

Metrics include intent accuracy, frame exact match, slot accuracy, completeness, dialogue turns, latency, and errors. Separate fixtures check food matching, summaries, and query planning.

## Run

From the project root:

```sh
backend/.venv/bin/python evaluation/run.py --modes baseline --dataset evaluation/datasets/v2_prepared/extraction_200.json --output evaluation/results/baseline.json
backend/.venv/bin/python evaluation/run_v2_live.py
```

The Gemini runner requires API credentials and quota. It checkpoints progress and verifies implementation hashes before resuming.

## Materials

- `datasets/`: extraction and dialogue cases, matching fixtures, and summary fixtures.
- `public_data/`: public-source samples, provenance, and licenses.
- `annotation/`: independent-review materials.
- `results/`: local experiment outputs, excluded from Git.
- `checkpoint_completion/`: integration and data-validation evidence.

## Results

Final-target frame exact match on 200 cases per condition (December 2, 2026 implementation, before the subsequent meal-review changes):

| Method | Without clarification | With clarification |
| --- | ---: | ---: |
| Rule-based | 155/200 (77.5%) | 200/200 (100%) |
| Gemini | 152/200 (76%) | 196/200 (98%) |

Gemini's clarification condition reuses each initial prediction, then requests missing details using scripted answers. Two initial quota failures are retained as failures in both conditions; two additional clarification-condition cases had extraction mismatches. The run resumed from a checkpoint with unchanged extraction and schema hashes. Scores include failures and use all 200 cases as the denominator.

The no-clarification condition is scored against the final target, including details absent from some initial messages. Initial-evidence metrics are recorded separately in `results/dec01_final_summary.json`. Raw results are `dec01_final_baseline.json` and `dec01_final_llm.json` in the local results folder.

Cases are synthetic and have been used during development, including rule-based tuning; these scores do not establish general superiority or unseen-data accuracy. Independent human agreement has not been measured.
