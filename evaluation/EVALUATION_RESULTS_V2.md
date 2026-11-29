# Evaluation results — prepared version 2

Status: **automated local runs complete; live Gemini evaluation incomplete because of quota/rate rejection**. No report/demo work is claimed here. Application hashes stayed unchanged during the run. Cases are synthetic and model-authored, with static checks but no independent human validation. Families repeat, so these are validation results, not independent unseen-family accuracy estimates.

## App verification

| Check | Result |
|---|---:|
| Backend regression tests | 128 passed |
| Persistence-related tests using disposable PostgreSQL schemas | 40 passed |
| Dashboard calculation tests | 8 passed |
| Frontend production build | Passed |
| Evaluation-tool tests | 7 passed |
| Isolated API workflow checks | 60/60 passed |
| Live USDA arithmetic checks | 9/9 passed |

The PostgreSQL subset overlaps the backend suite; do not add them as distinct examples. Workflow tests use six families and fixture nutrition. USDA arithmetic uses three live-source records at three weights; it does not prove general matching accuracy. Mobile Home, Journal and Insights at 390px and desktop Home at 1440px were inspected read-only; no horizontal overflow was observed. This is not exhaustive browser/device coverage or an accessibility audit. Personal journal records were not changed.

## Extraction: 200 prepared messages

| Method | Follow-up | Final-target exact matches | Coverage |
|---|---|---:|---|
| Rule-based | No | 60/200 (30.0%) | Complete |
| Rule-based | Yes | 75/200 (37.5%) | Complete |
| Gemini | No | 52/72 (72.2%) | Partial; 128 initial cases unattempted |
| Gemini | Yes | Not run | 200 paired branches unattempted |

Gemini matched 67/72 **initial-evidence** targets (93.1%), including one provider failure counted as incorrect. Final-target scores penalize unavailable details in the no-follow-up condition and must not be confused with initial understanding. On the same first 72 cases, rule-based final-target exact match was 16/72. The partial Gemini subset follows dataset order and is not a balanced random sample; do not compare its percentage directly with the full 200-case baseline.

The quota error persisted after a 60-second retry. The worker stopped at 72 attempted cases; 328 of the planned 400 Gemini case-condition rows remain unattempted. Its exact reset time and whether the limit was daily or per-minute were not established. Existing failed rows remain failures; resume does not silently replace them with successful retries.

For the planned paired comparison, the clarification branch reuses the exact initial no-follow-up prediction and only calls Gemini for additional turns. This avoids duplicate initial calls and random variation. The worker was checkpointed/restarted once before clarification to implement this pairing; one in-flight request may have been interrupted and resumed. Original frozen70 results were not modified.

## Dialogue checks

Rule-based extraction/help adapter: **39/60 dialogues matched every turn**, and **105/126 turns matched exactly**. Twelve turns had unexpected missing-slot requests; no expected missing-slot flags were omitted. These are slot-based proxies for clarification quality, not human ratings. Gemini dialogue checks were not started because of the provider limit.

The adapter tests extraction state plus help handling, not all persisted API behavior. Twenty patterns have three variants each. Fraction correction in the full API has an additional handler, so a raw adapter failure must not automatically be labelled an app failure.

## Food suggestions: actual FoodPicker effect

**17/20 passed; required abstention passed in 2/5 cases.** The harness executes the actual component mount effect with controlled React hooks and API responses. It records the proposed detail lookup; it does not confirm or save a food. No initial recommendation while asking for rice/bread type counts as abstention.

Three unsuitable initial suggestions were observed:
- Rye toast with only whole-wheat options available.
- Fried chicken breast with only other preparations available.
- Banana chips with raw-banana options available.

The component still needs a stronger suitability gate before proposing the first result. Manual confirmation prevents these tests from automatically writing incorrect nutrition, but the suggestions themselves fail the intended checks. These fixtures cover only three positive food groups; they do not establish broad live retrieval performance.

## Summaries

**20/20 structured summary fixtures passed**, and **20/20 displayed-total/date/incompleteness assertions passed**. These use the real history endpoint and answer formatter with a synthetic database and a controlled query plan. They cover draft exclusion, date boundaries, empty windows, workout totals and missing nutrition. They do not measure Gemini's ability to interpret arbitrary questions or a general unsupported-claim rate.

Ten direct query-planner cases were prepared, but their live execution was not started after quota rejection. Do not describe them as passed.

## Evidence and resuming

Raw files are in `evaluation/results/`: v2_baseline.json, v2_llm.json, v2_dialogues_baseline.json, v2_matching_predictions.json, v2_matching_scores.json, v2_summary_predictions.json, v2_summary_scores.json, v2_summary_text_checks.json, v2_summary.json, v2_ui_checks.json and v2_implementation_manifest.json. Initial Gemini mismatches are in v2_llm_initial_failures.json.

After access is available, from project root:

```sh
backend/.venv/bin/python evaluation/run_v2_live.py
backend/.venv/bin/python evaluation/run_dialogues.py --mode llm --output evaluation/results/v2_dialogues_llm.json
backend/.venv/bin/python evaluation/check_planner.py
backend/.venv/bin/python evaluation/summarize_v2.py
```

Keep the application and labels unchanged if continuing this exact run. A later app fix should use a new run/version, preserving these failures. No background evaluation worker remains active after this handoff.
