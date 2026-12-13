# Evaluation Methodology and Reproducibility

This evaluation compares structured extraction and conversational consistency under controlled synthetic conditions. The primary benchmark and the separate [paraphrase sensitivity study](paraphrase_dec06/README.md) examine complementary aspects of performance. Reported results describe recorded experimental runs, not validation of every subsequent source revision.

## Experimental design

Python scripts compare rule-based and Gemini extraction using the same 200 synthetic development cases: 50 complete meals, 40 missing-detail cases, 40 workouts, 30 history queries, 30 challenges and 10 combined entries. Each case specifies a reference date, expected structured fields and scripted clarification answers. The cases contain 40 scenario families with five variants each.

The four conditions are rule-based and Gemini, each with clarification disabled and enabled. Gemini's clarification condition reuses its exact first-turn prediction, then makes live requests only for follow-ups. Both methods are scored against unchanged expected answers. Extraction tests do not save journal records or request nutrition.

The recorded primary run uses `gemini-3.5-flash-lite`, prompt `nutrifit-v10-same-day-meals-activity-names`, and normalization `names-units-toppings-v5`. It includes local fixes after commit `8711a5b`; exact source hashes are saved in `evidence/dec05_provenance.json`. Initial requests are paced six seconds apart. The application retries a transient server/connection failure once. The dialogue runner separately allows one rate-limit retry. Errors remain in the denominator.

## Metrics

- **Frame exact match:** all annotated fields match the final target, including list order and separate duplicate food entries.
- **Slot accuracy:** matching flattened fields divided by expected fields.
- **Intent macro F1 and entity-name micro F1:** classification and exact typed-name matching; the latter is not character-span NER evaluation.
- **Quantity linking:** correct food-name, quantity and unit tuples divided by expected known-quantity tuples.
- **Completeness, turns and latency:** supplementary measures. Completeness alone does not establish correctness. Timing includes pacing and retry waits; the paired follow-up branch excludes the reused initial call, so its timing is not end-to-end saving latency. Runner call counts exclude application-internal retries.

Without clarification, predictions are still compared with the final target, which can contain information missing from the initial message. Initial-evidence metrics are recorded separately. Optional meal labels and notes are scored only when annotated. No expected answers were changed during the run.

## Primary benchmark results

All 200 cases were evaluated in every condition:

| Method | Clarification | Exact match | Slot accuracy | Failed attempts |
| --- | --- | ---: | ---: | ---: |
| Rule-based | Off | 155/200 (77.5%) | 94.76% | 0 |
| Rule-based | On | 200/200 (100%) | 100% | 0 |
| Gemini | Off | 155/200 (77.5%) | 94.76% | 0 |
| Gemini | On | 200/200 (100%) | 100% | 0 |

Both methods achieved intent macro F1 and entity-name micro F1 of 1.0 in both conditions. Quantity-link accuracy increased from 79.17% to 100% with clarification. Mean user turns increased from 1.0 to 1.3. Zero failed attempts means no final failed extraction after the retry policy; it does not establish that every underlying HTTP request succeeded.

Separate scripted dialogue evaluation covers 60 conversations and 126 turns, including corrections, additions/removals, multiple entities, bare answers and history queries:

| Method | Exact turns | Entire conversations correct | Errors |
| --- | ---: | ---: | ---: |
| Rule-based | 126/126 (100%) | 60/60 (100%) | 0 |
| Gemini | 125/126 (99.21%) | 59/60 (98.33%) | 1 |

Gemini's single failed turn was an upstream request failure on the second turn of `dialogue_date_correction_0`. All returned dialogue predictions matched. These scripts test extraction with conversational-help handling, not persisted browser workflows.

## Scope of application verification

Supporting checks included 20/20 fixed-candidate food-matching fixtures and 20/20 structured summary fixtures. Summary fixtures use controlled query plans. Database integration, live USDA requests and browser saving flows are separate verification activities; they do not measure extraction accuracy. Run the current software checks documented in the [project README](../README.md) to validate the installed revision.

## Interpretation and threats to validity

Clarification improved final-target exact match by 22.5 percentage points for both methods. The LLM matches the rule-based method on this dataset; these results do not support claiming Gemini is more accurate. An earlier LLM run produced 132/200 and 164/200 before the reliability/prompt fixes. The improvement coincides with those fixes and different service conditions; this experiment does not isolate their individual effects.

The cases are synthetic, templated, and have been used during development, including rule-based tuning. They are not an unseen benchmark or independent human-labelled sample. Independent human agreement has not been measured. The matching and summary fixtures have limited scope, and the dialogue failure shows live-service reliability still matters. No general superiority or production accuracy claim follows from these scores.

## Reproduction procedure

From the project root:

```sh
backend/.venv/bin/python evaluation/run.py --modes baseline --dataset evaluation/datasets/v2_prepared/extraction_200.json --output evaluation/results/replication_baseline.json
backend/.venv/bin/python evaluation/run_v2_live.py --output evaluation/results/replication_llm.json
backend/.venv/bin/python evaluation/run_dialogues.py --mode baseline --output evaluation/results/replication_dialogues_baseline.json
backend/.venv/bin/python evaluation/run_dialogues.py --mode llm --output evaluation/results/replication_dialogues_llm.json
backend/.venv/bin/python evaluation/summarize_v2.py --prefix replication
```

Use a new output prefix for a fresh run; a completed Gemini extraction run is reused rather than overwritten. Live runs require credentials and quota. Results can vary between runs.

## Recorded evaluation evidence

The [primary run](evidence/) includes sanitized extraction and dialogue predictions for both methods, matching and summary checks, and [source hashes and retry settings](evidence/dec05_provenance.json). The recorded run included local changes beyond its base commit. The [combined metrics](evidence/dec05_final_summary.json) include the failed dialogue request. Match case IDs to the [synthetic inputs and reference labels](datasets/v2_prepared/).

The [24-message paraphrase study](paraphrase_dec06/) includes the protocol, labels, completed predictions and interrupted attempt. Later application changes were checked through regression tests. The full live LLM benchmark was not rerun after those changes.

Use the ignored `results/` directory for new runs. See [public corpus documentation](public_data/) for source and licensing details.
