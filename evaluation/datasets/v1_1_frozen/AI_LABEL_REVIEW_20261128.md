# Reserved-case label review — November 28, 2026

AI-assisted review of all 70 test candidates. No extractor was run, no labels or application code were changed, and no human approval is implied. The original review statuses remain pending.

## Findings to resolve before freezing

1. **Ambiguous amount (missing_meal_20).** “I ate 30 grams of cheese and crackers yesterday” can mean 30 grams combined. The current label allocates 30 grams to cheese and asks for crackers separately. Proposed wording: “Yesterday I ate 30 grams of cheese. I also ate crackers, but have not said how much.” This preserves the intended answer of 20 grams of crackers. Approve the wording before changing the source and regenerating hashes/review sheet.

2. **Familiar task families across splits.** Distinct family IDs do not establish semantic independence. In particular, history_14/history_04, workout_14/workout_03 and missing_meal_12/missing_meal_05 share task patterns. Recommendation: describe this as a synthetic case-held-out evaluation of familiar and new patterns, not an unseen-family benchmark. If unseen-family claims are required, redesign the split before running it.

3. **Strict spelling conventions.** Greek yogurt and Pilates labels are case-sensitive. Keep the existing strict score and discuss harmless spelling/capitalization differences separately; do not tune the extractor to reserved-case spelling.

## Checks completed

- All 70 inputs, initial labels, scripted answers and final labels were read. One input has ambiguous quantity scope; the remaining labels are consistent with the documented contract, subject to convention/split notes below.
- Structural validation passed for all 100 cases: schema, counts, unique IDs/text, declared family separation, date ordering, scripted-answer keys and stored hashes.
- Relative date arithmetic agrees with November 25, 2026: two days ago November 23; last seven days November 19–25; this week November 23–25; previous week November 16–22; previous month October 1–31.
- Duration arithmetic agrees: half hour 30 minutes, one hour 60, hour and 15 minutes 75, 600 seconds 10.
- Deliberately unanswerable cases retain missing slots; they should not be treated as failed saves. History labels do not test the returned nutrient summaries or filters.
- Exact duplicates are absent among the 100 cases. Text similarity was used as a screening aid, not proof of semantic independence.

## Human review still needed

The project annotation guide calls for two teammates to review independently and reconcile disagreements before freezing. Use the existing LABEL_REVIEW.md for sign-off; this report narrows the decisions but does not replace independent review. Confirm the proposed cheese wording and whether familiar task families are acceptable for the intended claims. No API run is needed to make those decisions.

## Per-case review

| Case | Finding | Note |
|---|---|---|
| complete_meal_09 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| complete_meal_10 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| complete_meal_11 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| complete_meal_12 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| complete_meal_13 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| complete_meal_14 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| complete_meal_15 | convention_review | Greek yogurt capitalization affects strict exact match. Keep existing label; disclose cosmetic mismatches separately. |
| complete_meal_16 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| complete_meal_17 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| complete_meal_18 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| complete_meal_19 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| complete_meal_20 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| complete_meal_21 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| complete_meal_22 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| complete_meal_23 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| complete_meal_24 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| complete_meal_25 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| missing_meal_08 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| missing_meal_09 | convention_review | Same Greek yogurt capitalization convention; breakfast alone supplies no date. |
| missing_meal_10 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| missing_meal_11 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| missing_meal_12 | split_review | Same quantity-without-unit pattern as development missing_meal_05, with different food/date. |
| missing_meal_13 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| missing_meal_14 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| missing_meal_15 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| missing_meal_16 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| missing_meal_17 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| missing_meal_18 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| missing_meal_19 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| missing_meal_20 | needs_wording_review | Quantity scope is ambiguous: 30 grams could apply to cheese and crackers together. Suggested input: Yesterday I ate 30 grams of cheese. I also ate crackers, but have not said how much. Keep existing answers and labels if that is the intended meaning. |
| missing_meal_21 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| missing_meal_22 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| missing_meal_23 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| missing_meal_24 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| missing_meal_25 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| workout_07 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| workout_08 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| workout_09 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| workout_10 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| workout_11 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| workout_12 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| workout_13 | convention_review | Pilates capitalization affects strict exact match. Keep existing label; disclose cosmetic mismatches separately. |
| workout_14 | split_review | Same activity+duration, missing-date template as development workout_03, with swimming replacing cycling. |
| workout_15 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| workout_16 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| workout_17 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| workout_18 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| workout_19 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| workout_20 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| history_05 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| history_06 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| history_07 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| history_08 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| history_09 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| history_10 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| history_11 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| history_12 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| history_13 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| history_14 | split_review | Same two-stage missing-start/end-date task as development history_04 despite a different family ID. Decide whether this is an allowed familiar-task paraphrase; do not claim all test families are unseen. |
| history_15 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| challenge_06 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| challenge_07 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| challenge_08 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| challenge_09 | split_review | Unrealized meal overlaps development future-plan/negation intent tests; phrasing is new, task family is familiar. |
| challenge_10 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| challenge_11 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| challenge_12 | split_review | Generic nutrition question versus personal history overlaps development challenge_05, though the question asks food composition rather than advice. |
| challenge_13 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| challenge_14 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
| challenge_15 | consistent_with_contract | Initial and final slots agree with the text and supplied answers under the annotation guide. |
