# NutriFit AI — final report draft

Status: evidence-based draft, awaiting independent reviewer labels and course-format review. Prepared 28 November 2026.

## Objective
NutriFit converts conversational meal and exercise descriptions into structured, reviewable records. It asks for missing quantities, units, durations and dates, retrieves nutrition from USDA, and requires confirmation before saving. The research question is whether a pretrained language model with clarification improves complete-record extraction compared with a narrow rule-based parser.

## Implementation
React/TypeScript provides tracking chat, journal/dashboard and insights. FastAPI validates extraction with Pydantic and stores confirmed records in PostgreSQL. Gemini performs structured extraction; no model training or fine-tuning is performed. USDA nutrient values are scaled by reviewed gram weights or source-specific portions. Unknown values remain unknown. Summaries calculate values from confirmed records rather than generating nutritional numbers.

Current application changes support same-day combined meal/workout entries, targeted follow-ups, draft corrections, saved-entry edits, label review, meal shortcuts and goals. Combined events on different dates require separate entries. This remains a local single-user prototype, without production authentication or Apple Health integration.

## Study design and provenance
The original synthetic dataset contains 100 cases: 30 development and 70 reserved cases. Labels were AI-assisted and user-authorized, not independently labelled by two humans. The fixed 70 cases were evaluated under four conditions: baseline/Gemini, each with/without clarification. The frozen implementation and labels remain preserved. Post-evaluation fixes are development changes and do not retroactively improve the frozen scores.

## Results

| Method | Final-target exact match |
|---|---:|
| Rules, no clarification | 5/70 (7.1%) |
| Rules, with clarification | 7/70 (10.0%) |
| Gemini, no clarification | 39/70 (55.7%) |
| Gemini, with clarification | 58/70 (82.9%) |

Gemini with clarification achieved entity-name micro F1 0.885, intent macro F1 0.983, and exact food-name/quantity/unit link accuracy 41/45 (91.1%). Successful schema-validated output was 69/70; one provider error remains counted as a failure. Name matching is not span-level NER. No-follow-up scoring uses final targets, so it includes information unavailable in the initial utterance.

A separate task-adapted span-NER pilot used 20 FoodBase documents and 20 Exercise Logs test sentences. Exact-span F1 was 0.919 and 0.800 for Gemini, respectively; vocabulary baselines scored 0.110 and 0.462. Only 484 of 1000 FoodBase documents aligned with the tokenizer, so the sample is selection-biased. These are small adapted-task pilots, not production-extractor or full-corpus accuracy.

Sixty API workflow regressions pass, covering six scenario families with ten quantity variations. These exercise isolated saving, clarification, correction and saved-data queries with fixture nutrition. They are not sixty independent human dialogues. Nine live-source arithmetic comparisons pass at a 0.001 rounding tolerance across three food records and three weights. This small arithmetic check is not a comprehensive nutrition-match study.

## Error analysis and subsequent fixes
Frozen Gemini mismatches included seven name/unit form differences, one missing singular-article count, one week-start convention error, two unnamed-food failures and one provider error. Subsequent development changes normalize known aliases, specify singular counts, enforce Monday week starts, reject placeholder food names, and provide safe connection-error messages. Live smoke checks cover representative repaired behavior; they are regression evidence, not new held-out scores.

## Limitations and outstanding evidence
Independent reviewer agreement is pending. Two blind 20-case sheets and a Cohen-kappa calculator are prepared; no human scores are fabricated. Two hundred additional programmatic candidates exist, but must be diversified/reviewed before claiming 300 reviewed messages. Broader nutrition-match/abstention and unsupported-answer evaluation, human usability evidence, and more diverse dialogue coverage remain incomplete. External quotas and intermittent service failures affect reproducibility. The narrow baseline intentionally lacks broad vocabulary; its low result should not imply all rule systems perform poorly.

## Conclusion
On the fixed synthetic sample, Gemini plus clarification produced more complete exact matches than either the narrow baseline or Gemini without clarification. The app implements a traceable confirmation-based workflow, while the research claims remain bounded by synthetic data, limited independent review, and small public-data pilots.

## Evidence and sources
- FINAL_EVALUATION_20261128.md: immutable original experiment and category tables.
- checkpoint_completion/: derived metrics, workflow traces and live-check evidence.
- public_data/manifest.json: sample definition and source checksums.
- FoodBase: https://pmc.ncbi.nlm.nih.gov/articles/PMC6827550/
- Exercise Logs author repository: https://github.com/mayaepps/exercise-logs
- USDA FoodData Central: https://fdc.nal.usda.gov/
