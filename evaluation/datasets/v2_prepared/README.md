# Synthetic Benchmark Design and Validation

We completed the extraction and dialogue evaluations with both the rule-based baseline and the LLM. Both methods matched 155 of 200 final frames without clarification and 200 of 200 with scripted replies. The baseline matched 126 of 126 dialogue messages. The LLM matched 125 of 126, including one failed request in the denominator. The food-matching and journal-summary checks each passed 20 of 20 cases.

See the [evaluation protocol](../../README.md), [recorded metrics](../../evidence/dec05_final_summary.json), [predictions and provenance](../../evidence/) and [separate paraphrase study](../../paraphrase_dec06/). The synthetic primary cases were used during development. Static validation checks the structure of the inputs independently of model performance.

## Dataset composition

- **200 extraction messages:** 50 complete meals, 40 missing-detail cases, 40 workouts, 30 history queries, 30 challenges, 10 combined entries. Forty scenario patterns with five variants each. Simulated reference dates are per-case, including dates later than the creation date; they are controlled clocks, not real logged events.
- **60 dialogues:** twenty patterns with three variants each. Each turn has a complete expected draft. Covers additions/removals, replacements, amount/unit/date corrections, multiple entities, bare answers, hours/minutes, help, and history bounds. These are templated sequences, not independent human conversations.
- **20 matching cases:** fifteen positive variants across three food groups and five abstention cases. Candidates come from previously saved USDA responses; compatible alternative records are accepted. No new USDA request was made. This is a small closed-candidate matching challenge, not broad live-retrieval coverage. The fixtures evaluate candidate suggestions; users confirm selections in the application.
- **20 summary fixtures:** ranges, excluded drafts, out-of-range records, workout totals, empty ranges and partial nutrition, with exact expected structured results. Nutrient numbers are fictional arithmetic fixtures, not USDA assertions. They measure structured totals rather than free-text factuality.

## Annotation provenance and validity

The project included human review during verification. The reference labels were generated with model assistance. `validation.json` records structural checks, unique inputs, date bounds, permitted answer slots, candidate membership and independent fixture arithmetic checks. Structural validity does not establish semantic label accuracy. Execution results are documented separately in the evaluation README.

The manifest hashes the inputs. All families are currently in one prepared-validation pool; no new independent held-out score is claimed. Keep family variants together in any future split. Results are version-specific.

## Execution and scoring

From the project root:

```sh
backend/.venv/bin/python evaluation/run.py --dataset evaluation/datasets/v2_prepared/extraction_200.json --modes baseline llm --output evaluation/results/v2_extraction.json
backend/.venv/bin/python evaluation/run_dialogues.py --mode baseline --output evaluation/results/v2_dialogues_baseline.json
backend/.venv/bin/python evaluation/run_dialogues.py --mode llm --output evaluation/results/v2_dialogues_llm.json
```

Live LLM evaluation requires credentials and consumes API quota. The dialogue runner uses extraction plus conversational help, not persisted API operations. Existing integration tests separately exercise persistence. Errors and unexpected missing-slot requests remain in outputs. Compare entire turn frames to detect wrong entity assignments; the slot-request difference is a proxy, not a human rating of unnecessary questions.

For matching, collect choices with `{id, action: "select"|"abstain", fdc_id: number|null}`. For summary, collect `{id, result:{record_ids,known_total,missing_values,no_records}}` from the implementation under test. Then use `score_prepared.py --suite matching|summary --predictions FILE --output FILE`. Missing predictions count as failures. The collection adapters are `evaluation/collect_matching.mjs` and `evaluation/collect_summary_fixtures.py`.

Static checks only: `backend/.venv/bin/python evaluation/validate_prepared.py`. This does not invoke Gemini, USDA, or the app.
