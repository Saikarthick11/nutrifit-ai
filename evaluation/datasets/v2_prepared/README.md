# Synthetic evaluation datasets

These fixtures were prepared with model assistance and subsequently used in the December 5 development evaluation. See [the evaluation protocol and recorded results](../../README.md). Static validation results describe dataset checks only, not model performance.

## Contents

- **200 extraction messages:** 50 complete meals, 40 missing-detail cases, 40 workouts, 30 history queries, 30 challenges, 10 combined entries. Forty scenario patterns with five variants each. Simulated reference dates are per-case, including dates later than the creation date; they are controlled clocks, not real logged events.
- **60 dialogues:** twenty patterns with three variants each. Each turn has a complete expected draft. Covers additions/removals, replacements, amount/unit/date corrections, multiple entities, bare answers, hours/minutes, help, and history bounds. This is broader than six workflow families, but still templated synthetic material, not sixty independent human conversations.
- **20 matching cases:** fifteen positive variants across three food groups and five abstention cases. Candidates come from previously saved USDA responses; compatible alternative records are accepted. No new USDA request was made. This is a small closed-candidate matching challenge, not broad live-retrieval coverage. The production app uses user-confirmed selection; it has no autonomous matcher that these fixtures magically evaluate.
- **20 summary fixtures:** ranges, excluded drafts, out-of-range records, workout totals, empty ranges and partial nutrition, with exact expected structured results. Nutrient numbers are fictional arithmetic fixtures, not USDA assertions. They do not yet measure unsupported free-text claims.

## Provenance and validation

Cases and expected answers were authored with model assistance. Independent human validation/agreement is absent. `validation.json` records structural checks, unique inputs, date bounds, permitted answer slots, candidate membership and independent fixture arithmetic checks. These checks are useful but do not prove all semantic labels are correct. Execution results are documented separately in the evaluation README.

The manifest hashes the inputs. All families are currently in one prepared-validation pool; no new independent held-out score is claimed. Keep family variants together in any future split. Historical results must not be relabelled as current-run evidence.

## Reproduce

From the project root:

```sh
backend/.venv/bin/python evaluation/run.py --dataset evaluation/datasets/v2_prepared/extraction_200.json --modes baseline llm --output evaluation/results/v2_extraction.json
backend/.venv/bin/python evaluation/run_dialogues.py --mode baseline --output evaluation/results/v2_dialogues_baseline.json
backend/.venv/bin/python evaluation/run_dialogues.py --mode llm --output evaluation/results/v2_dialogues_llm.json
```

Gemini runs consume quota. The dialogue runner uses extraction plus conversational help, not persisted API operations. Existing integration tests separately exercise persistence. Errors and unexpected missing-slot requests remain in outputs. Compare entire turn frames to detect wrong entity assignments; the slot-request difference is a proxy, not a human rating of unnecessary questions.

For matching, collect choices with `{id, action: "select"|"abstain", fdc_id: number|null}`. For summary, collect `{id, result:{record_ids,known_total,missing_values,no_records}}` from the implementation under test. Do not copy gold results into predictions. Then use `score_prepared.py --suite matching|summary --predictions FILE --output FILE`. Missing predictions count as failures. The collection adapters are `evaluation/collect_matching.mjs` and `evaluation/collect_summary_fixtures.py`; a scoring script alone is not a completed evaluation.

Static checks only: `backend/.venv/bin/python evaluation/validate_prepared.py`. This does not invoke Gemini, USDA, or the app.
