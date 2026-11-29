# NutriFit reserved-case evaluation

> Historical experiment: the no-post-evaluation-change statement below describes the original freeze. Later app fixes are documented in FINAL_REPORT_DRAFT.md; the scores and frozen snapshot were not changed.

Synthetic, case-held-out evaluation with AI-assisted label review and user authorization. This is not an independent human-labelled or unseen-task-family benchmark.

Scope: structured extraction and scripted clarification. This does not measure USDA accuracy, saved-record behavior, response quality, mobile layout, or real user completion time.

## Findings

All 280 case-condition runs finished. There was one RuntimeError in Gemini with clarification; the original runner records only the exception type, so its exact cause is not established. It remains a failed case in the score, not silently rerun or replaced.

Gemini with clarification matched 58/70 final targets (82.9%), compared with 39/70 (55.7%) without clarification. The narrow rule-based parser matched 7/70 with clarification and 5/70 without. These results support Gemini plus clarification on this synthetic sample, not a universal accuracy claim.

The 12 Gemini clarification mismatches comprise:

- Seven naming/unit-form differences with otherwise matching fields: kiwi/kiwis, tablespoon/tablespoons, weights/weight training, hike/hiking, rowed/rowing, danced/dancing, jogged/jogging.
- One missing explicit count: “a muffin” lost its one-item quantity.
- One calendar-convention mismatch: “this week” started Sunday rather than the documented Monday.
- Two unknown-food problems: a completed unnamed meal was interpreted as history, or the placeholder “it” became a food name.
- One RuntimeError for the vegetable-curry clarification case.

No extractor or label changes were made after seeing reserved-case predictions. All frozen code and data hashes were verified after completion. Future fixes should use a new version and fresh evaluation cases; reusing these 70 cases would be regression testing, not new unseen evidence.

## Review provenance

The user authorized AI-assisted review and the single cheese/crackers wording correction before execution. Expected targets and scripted answers stayed unchanged. The v1 draft remains intact. This is not two-person independent human review; task patterns overlap development. The test was fixed before its first execution.

## Overall results

| Method | Follow-up | Exact match | Intent correct | Valid output | Slot accuracy |
|---|---|---|---|---|---|
| baseline | False | 5/70 | 12/70 | 70/70 | 37.2% |
| baseline | True | 7/70 | 12/70 | 70/70 | 38.3% |
| llm | False | 39/70 | 69/70 | 70/70 | 89.9% |
| llm | True | 58/70 | 68/70 | 69/70 | 95.7% |

Exact match uses the final target in both conditions. Without follow-up, missing information cannot be recovered; that score is not pure initial-understanding accuracy. Strict capitalization, names and units can also cause mismatches. Slot accuracy scores expected fields; extra fields are tracked separately in the raw report.

## Results by category

| Method | Follow-up | Category | Exact match | Intent correct | Slot accuracy | Complete |
|---|---|---|---|---|---|---|
| baseline | False | challenge | 3/10 | 3/10 | 57.9% | 0/10 |
| baseline | False | complete_meal | 0/17 | 1/17 | 29.7% | 0/17 |
| baseline | False | history | 2/11 | 6/11 | 58.2% | 1/11 |
| baseline | False | missing_meal | 0/18 | 1/18 | 27.7% | 0/18 |
| baseline | False | workout | 0/14 | 1/14 | 36.9% | 0/14 |
| baseline | True | challenge | 3/10 | 3/10 | 57.9% | 0/10 |
| baseline | True | complete_meal | 0/17 | 1/17 | 29.7% | 0/17 |
| baseline | True | history | 3/11 | 6/11 | 61.8% | 2/11 |
| baseline | True | missing_meal | 0/18 | 1/18 | 29.1% | 0/18 |
| baseline | True | workout | 1/14 | 1/14 | 38.1% | 1/14 |
| llm | False | challenge | 8/10 | 9/10 | 94.7% | 5/10 |
| llm | False | complete_meal | 15/17 | 17/17 | 98.4% | 17/17 |
| llm | False | history | 9/11 | 11/11 | 92.7% | 8/11 |
| llm | False | missing_meal | 2/18 | 18/18 | 80.1% | 0/18 |
| llm | False | workout | 5/14 | 14/14 | 88.1% | 8/14 |
| llm | True | challenge | 8/10 | 9/10 | 94.7% | 6/10 |
| llm | True | complete_meal | 15/17 | 17/17 | 98.4% | 17/17 |
| llm | True | history | 10/11 | 11/11 | 98.2% | 10/11 |
| llm | True | missing_meal | 16/18 | 17/18 | 93.6% | 14/18 |
| llm | True | workout | 9/14 | 14/14 | 94.0% | 13/14 |

Completeness is not correctness. Unknown-intent and deliberately unanswered cases may correctly remain incomplete.

## Operational checks

- Errors: {'RuntimeError': 1}
- Gemini attempts: 167
- Dataset SHA-256: `97dc5db6ce952bd80241716e3259d4fdc85ec0e8f1a1e4ce0ca43c7477b91fa7`
- Model: `gemini-3.5-flash-lite`
- Prompt version: `nutrifit-v4-names`
- Normalization version: `names-units-unknown-v2`
- Elapsed seconds include pacing and retry waits. They are not user task-completion time.

## Follow-up-condition mismatches

### baseline / complete_meal_09

For lunch today, I finished 240 grams of chicken fried rice.

Expected:
```json
{"intent": "meal_log", "foods": [{"name": "chicken fried rice", "quantity": 240, "unit": "grams"}], "workouts": [], "date": "2026-11-25", "end_date": null}
```
Observed:
```json
{"intent": "meal_log", "foods": [{"name": "chicken", "quantity": 240.0, "unit": "grams"}, {"name": "rice", "quantity": null, "unit": null}], "workouts": [], "date": "2026-11-25", "end_date": null}
```

### baseline / complete_meal_10

My dinner yesterday was 175 grams of grilled tofu.

Expected:
```json
{"intent": "meal_log", "foods": [{"name": "grilled tofu", "quantity": 175, "unit": "grams"}], "workouts": [], "date": "2026-11-24", "end_date": null}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / complete_meal_11

This morning I ate 0.75 cups of oatmeal.

Expected:
```json
{"intent": "meal_log", "foods": [{"name": "oatmeal", "quantity": 0.75, "unit": "cups"}], "workouts": [], "date": "2026-11-25", "end_date": null}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / complete_meal_12

On 2026-11-18, I ate 90 grams of steamed broccoli.

Expected:
```json
{"intent": "meal_log", "foods": [{"name": "steamed broccoli", "quantity": 90, "unit": "grams"}], "workouts": [], "date": "2026-11-18", "end_date": null}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / complete_meal_13

Today I had 200 milliliters of orange juice.

Expected:
```json
{"intent": "meal_log", "foods": [{"name": "orange juice", "quantity": 200, "unit": "milliliters"}], "workouts": [], "date": "2026-11-25", "end_date": null}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / complete_meal_14

Yesterday I drank 250 ml of milk.

Expected:
```json
{"intent": "meal_log", "foods": [{"name": "milk", "quantity": 250, "unit": "milliliters"}], "workouts": [], "date": "2026-11-24", "end_date": null}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / complete_meal_15

For breakfast today: 160 grams of Greek yogurt and 40 grams of blueberries.

Expected:
```json
{"intent": "meal_log", "foods": [{"name": "Greek yogurt", "quantity": 160, "unit": "grams"}, {"name": "blueberries", "quantity": 40, "unit": "grams"}], "workouts": [], "date": "2026-11-25", "end_date": null}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / complete_meal_16

I finished 1 cup of lentil soup at lunch today.

Expected:
```json
{"intent": "meal_log", "foods": [{"name": "lentil soup", "quantity": 1, "unit": "cups"}], "workouts": [], "date": "2026-11-25", "end_date": null}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / complete_meal_17

I ate 28 grams of almonds two days ago.

Expected:
```json
{"intent": "meal_log", "foods": [{"name": "almonds", "quantity": 28, "unit": "grams"}], "workouts": [], "date": "2026-11-23", "end_date": null}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / complete_meal_18

Today I ate half a cup of chickpeas.

Expected:
```json
{"intent": "meal_log", "foods": [{"name": "chickpeas", "quantity": 0.5, "unit": "cups"}], "workouts": [], "date": "2026-11-25", "end_date": null}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / complete_meal_19

Yesterday I ate a quarter cup of raisins.

Expected:
```json
{"intent": "meal_log", "foods": [{"name": "raisins", "quantity": 0.25, "unit": "cups"}], "workouts": [], "date": "2026-11-24", "end_date": null}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / complete_meal_20

I ate 6 ounces of baked cod today.

Expected:
```json
{"intent": "meal_log", "foods": [{"name": "baked cod", "quantity": 6, "unit": "ounces"}], "workouts": [], "date": "2026-11-25", "end_date": null}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / complete_meal_21

On November 22, 2026, I ate 1 pear and 2 kiwis.

Expected:
```json
{"intent": "meal_log", "foods": [{"name": "pear", "quantity": 1, "unit": "count"}, {"name": "kiwi", "quantity": 2, "unit": "count"}], "workouts": [], "date": "2026-11-22", "end_date": null}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / complete_meal_22

I ate 100 grams of pasta and 60 grams of tomato sauce yesterday.

Expected:
```json
{"intent": "meal_log", "foods": [{"name": "pasta", "quantity": 100, "unit": "grams"}, {"name": "tomato sauce", "quantity": 60, "unit": "grams"}], "workouts": [], "date": "2026-11-24", "end_date": null}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / complete_meal_23

Today I ate 1 tablespoon of peanut butter.

Expected:
```json
{"intent": "meal_log", "foods": [{"name": "peanut butter", "quantity": 1, "unit": "tablespoons"}], "workouts": [], "date": "2026-11-25", "end_date": null}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / complete_meal_24

I ate 2 teaspoons of honey today.

Expected:
```json
{"intent": "meal_log", "foods": [{"name": "honey", "quantity": 2, "unit": "teaspoons"}], "workouts": [], "date": "2026-11-25", "end_date": null}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / complete_meal_25

I had 1 small bowl of vegetable curry for dinner yesterday.

Expected:
```json
{"intent": "meal_log", "foods": [{"name": "vegetable curry", "quantity": 1, "unit": "small bowl"}], "workouts": [], "date": "2026-11-24", "end_date": null}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / missing_meal_08

Lunch today was chicken fried rice.

Expected:
```json
{"intent": "meal_log", "foods": [{"name": "chicken fried rice", "quantity": 220, "unit": "grams"}], "workouts": [], "date": "2026-11-25", "end_date": null}
```
Observed:
```json
{"intent": "meal_log", "foods": [{"name": "chicken", "quantity": 220.0, "unit": "grams"}, {"name": "rice", "quantity": null, "unit": null}], "workouts": [], "date": "2026-11-25", "end_date": null}
```

### baseline / missing_meal_09

I had Greek yogurt for breakfast.

Expected:
```json
{"intent": "meal_log", "foods": [{"name": "Greek yogurt", "quantity": 170, "unit": "grams"}], "workouts": [], "date": "2026-11-24", "end_date": null}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / missing_meal_10

I finished 2 bowls of vegetable soup.

Expected:
```json
{"intent": "meal_log", "foods": [{"name": "vegetable soup", "quantity": 2, "unit": "bowls"}], "workouts": [], "date": "2026-11-22", "end_date": null}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / missing_meal_11

I drank milk today.

Expected:
```json
{"intent": "meal_log", "foods": [{"name": "milk", "quantity": 200, "unit": "milliliters"}], "workouts": [], "date": "2026-11-25", "end_date": null}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / missing_meal_12

I ate 80 of almonds yesterday.

Expected:
```json
{"intent": "meal_log", "foods": [{"name": "almonds", "quantity": 80, "unit": "grams"}], "workouts": [], "date": "2026-11-24", "end_date": null}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / missing_meal_13

For dinner today I ate tofu and 100 grams of spinach.

Expected:
```json
{"intent": "meal_log", "foods": [{"name": "tofu", "quantity": 160, "unit": "grams"}, {"name": "spinach", "quantity": 100, "unit": "grams"}], "workouts": [], "date": "2026-11-25", "end_date": null}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / missing_meal_14

Today I ate 1 pear and some grapes.

Expected:
```json
{"intent": "meal_log", "foods": [{"name": "pear", "quantity": 1, "unit": "count"}, {"name": "grapes", "quantity": 75, "unit": "grams"}], "workouts": [], "date": "2026-11-25", "end_date": null}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / missing_meal_15

Yesterday I ate bowls of lentil stew.

Expected:
```json
{"intent": "meal_log", "foods": [{"name": "lentil stew", "quantity": 2, "unit": "bowls"}], "workouts": [], "date": "2026-11-24", "end_date": null}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / missing_meal_16

I had oatmeal.

Expected:
```json
{"intent": "meal_log", "foods": [{"name": "oatmeal", "quantity": 0.5, "unit": "cups"}], "workouts": [], "date": "2026-11-25", "end_date": null}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / missing_meal_17

I ate 3 slices of pizza.

Expected:
```json
{"intent": "meal_log", "foods": [{"name": "pizza", "quantity": 3, "unit": "slices"}], "workouts": [], "date": "2026-11-19", "end_date": null}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / missing_meal_18

I finished 1.5 of pasta today.

Expected:
```json
{"intent": "meal_log", "foods": [{"name": "pasta", "quantity": 1.5, "unit": "cups"}], "workouts": [], "date": "2026-11-25", "end_date": null}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / missing_meal_19

Today I had soup, but I did not measure the amount.

Expected:
```json
{"intent": "meal_log", "foods": [{"name": "soup", "quantity": null, "unit": null}], "workouts": [], "date": "2026-11-25", "end_date": null}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / missing_meal_20

Yesterday I ate 30 grams of cheese. I also ate crackers, but have not said how much.

Expected:
```json
{"intent": "meal_log", "foods": [{"name": "cheese", "quantity": 30, "unit": "grams"}, {"name": "crackers", "quantity": 20, "unit": "grams"}], "workouts": [], "date": "2026-11-24", "end_date": null}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / missing_meal_21

I drank orange juice and ate a muffin today.

Expected:
```json
{"intent": "meal_log", "foods": [{"name": "orange juice", "quantity": 180, "unit": "milliliters"}, {"name": "muffin", "quantity": 1, "unit": "count"}], "workouts": [], "date": "2026-11-25", "end_date": null}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / missing_meal_22

I ate a few strawberries yesterday.

Expected:
```json
{"intent": "meal_log", "foods": [{"name": "strawberries", "quantity": 60, "unit": "grams"}], "workouts": [], "date": "2026-11-24", "end_date": null}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / missing_meal_23

I ate 2 tablespoons of hummus, but I cannot remember the date.

Expected:
```json
{"intent": "meal_log", "foods": [{"name": "hummus", "quantity": 2, "unit": "tablespoons"}], "workouts": [], "date": null, "end_date": null}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / missing_meal_24

I ate 120 grams of beans and 1 cup of quinoa.

Expected:
```json
{"intent": "meal_log", "foods": [{"name": "beans", "quantity": 120, "unit": "grams"}, {"name": "quinoa", "quantity": 1, "unit": "cups"}], "workouts": [], "date": "2026-11-23", "end_date": null}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / missing_meal_25

I had 250 of vegetable curry.

Expected:
```json
{"intent": "meal_log", "foods": [{"name": "vegetable curry", "quantity": 250, "unit": "grams"}], "workouts": [], "date": "2026-11-24", "end_date": null}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / workout_07

I swam for half an hour this morning.

Expected:
```json
{"intent": "workout_log", "foods": [], "workouts": [{"name": "swimming", "duration_minutes": 30}], "date": "2026-11-25", "end_date": null}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / workout_08

Yesterday I did yoga for 40 minutes.

Expected:
```json
{"intent": "workout_log", "foods": [], "workouts": [{"name": "yoga", "duration_minutes": 40}], "date": "2026-11-24", "end_date": null}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / workout_09

I lifted weights for 1 hour today.

Expected:
```json
{"intent": "workout_log", "foods": [], "workouts": [{"name": "weight training", "duration_minutes": 60}], "date": "2026-11-25", "end_date": null}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / workout_10

I hiked for 90 minutes two days ago.

Expected:
```json
{"intent": "workout_log", "foods": [], "workouts": [{"name": "hiking", "duration_minutes": 90}], "date": "2026-11-23", "end_date": null}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / workout_11

On 2026-11-17 I rowed for 22 minutes.

Expected:
```json
{"intent": "workout_log", "foods": [], "workouts": [{"name": "rowing", "duration_minutes": 22}], "date": "2026-11-17", "end_date": null}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / workout_12

Today I danced for 12.5 minutes.

Expected:
```json
{"intent": "workout_log", "foods": [], "workouts": [{"name": "dancing", "duration_minutes": 12.5}], "date": "2026-11-25", "end_date": null}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / workout_13

I did Pilates yesterday.

Expected:
```json
{"intent": "workout_log", "foods": [], "workouts": [{"name": "Pilates", "duration_minutes": 50}], "date": "2026-11-24", "end_date": null}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / workout_14

I went swimming for 35 minutes.

Expected:
```json
{"intent": "workout_log", "foods": [], "workouts": [{"name": "swimming", "duration_minutes": 35}], "date": "2026-11-21", "end_date": null}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / workout_15

I finished a strength training session.

Expected:
```json
{"intent": "workout_log", "foods": [], "workouts": [{"name": "strength training", "duration_minutes": 45}], "date": "2026-11-25", "end_date": null}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / workout_16

I played basketball today.

Expected:
```json
{"intent": "workout_log", "foods": [], "workouts": [{"name": "basketball", "duration_minutes": 60}], "date": "2026-11-25", "end_date": null}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / workout_17

Yesterday I jogged for 1 hour and 15 minutes.

Expected:
```json
{"intent": "workout_log", "foods": [], "workouts": [{"name": "jogging", "duration_minutes": 75}], "date": "2026-11-24", "end_date": null}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / workout_18

I stretched for 600 seconds today.

Expected:
```json
{"intent": "workout_log", "foods": [], "workouts": [{"name": "stretching", "duration_minutes": 10}], "date": "2026-11-25", "end_date": null}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / workout_20

I exercised on the elliptical yesterday, but I do not know for how long.

Expected:
```json
{"intent": "workout_log", "foods": [], "workouts": [{"name": "elliptical", "duration_minutes": null}], "date": "2026-11-24", "end_date": null}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / history_06

Give me my nutrition totals for the last 7 days.

Expected:
```json
{"intent": "history", "foods": [], "workouts": [], "date": "2026-11-19", "end_date": "2026-11-25"}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / history_07

Show my logged calories this week.

Expected:
```json
{"intent": "history", "foods": [], "workouts": [], "date": "2026-11-23", "end_date": "2026-11-25"}
```
Observed:
```json
{"intent": "history", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / history_08

What were my nutrition totals last week?

Expected:
```json
{"intent": "history", "foods": [], "workouts": [], "date": "2026-11-16", "end_date": "2026-11-22"}
```
Observed:
```json
{"intent": "history", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / history_09

Show my meal history for this month so far.

Expected:
```json
{"intent": "history", "foods": [], "workouts": [], "date": "2026-11-01", "end_date": "2026-11-25"}
```
Observed:
```json
{"intent": "history", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / history_10

How much fat did I log two days ago?

Expected:
```json
{"intent": "history", "foods": [], "workouts": [], "date": "2026-11-23", "end_date": "2026-11-23"}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / history_11

List the workouts I logged on 2026-11-17.

Expected:
```json
{"intent": "history", "foods": [], "workouts": [], "date": "2026-11-17", "end_date": "2026-11-17"}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / history_12

Summarize my logged carbs from November 5 through November 9, 2026.

Expected:
```json
{"intent": "history", "foods": [], "workouts": [], "date": "2026-11-05", "end_date": "2026-11-09"}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / history_13

Show my meal records for the previous calendar month.

Expected:
```json
{"intent": "history", "foods": [], "workouts": [], "date": "2026-10-01", "end_date": "2026-10-31"}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / challenge_06

I had 300 grams of vegetable curry today. Correction: I ate only half of that amount.

Expected:
```json
{"intent": "meal_log", "foods": [{"name": "vegetable curry", "quantity": 150, "unit": "grams"}], "workouts": [], "date": "2026-11-25", "end_date": null}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / challenge_07

I swam for 50 minutes today; sorry, it was 35 minutes.

Expected:
```json
{"intent": "workout_log", "foods": [], "workouts": [{"name": "swimming", "duration_minutes": 35}], "date": "2026-11-25", "end_date": null}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / challenge_08

I ate 140 grams of tofu yesterday. Correction: it was today.

Expected:
```json
{"intent": "meal_log", "foods": [{"name": "tofu", "quantity": 140, "unit": "grams"}], "workouts": [], "date": "2026-11-25", "end_date": null}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / challenge_12

What is the protein content of tofu?

Expected:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```
Observed:
```json
{"intent": "history", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / challenge_13

I ate something today, but I cannot remember what it was.

Expected:
```json
{"intent": "meal_log", "foods": [], "workouts": [], "date": "2026-11-25", "end_date": null}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / challenge_14

I ate 2 portions of it yesterday, but I have not named the food.

Expected:
```json
{"intent": "meal_log", "foods": [], "workouts": [], "date": "2026-11-24", "end_date": null}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### baseline / challenge_15

I ate 100 grams of chickpeas today, not 200 grams.

Expected:
```json
{"intent": "meal_log", "foods": [{"name": "chickpeas", "quantity": 100, "unit": "grams"}], "workouts": [], "date": "2026-11-25", "end_date": null}
```
Observed:
```json
{"intent": "unknown", "foods": [], "workouts": [], "date": null, "end_date": null}
```

### llm / complete_meal_21

On November 22, 2026, I ate 1 pear and 2 kiwis.

Expected:
```json
{"intent": "meal_log", "foods": [{"name": "pear", "quantity": 1, "unit": "count"}, {"name": "kiwi", "quantity": 2, "unit": "count"}], "workouts": [], "date": "2026-11-22", "end_date": null}
```
Observed:
```json
{"intent": "meal_log", "foods": [{"name": "pear", "quantity": 1.0, "unit": "count"}, {"name": "kiwis", "quantity": 2.0, "unit": "count"}], "workouts": [], "date": "2026-11-22", "end_date": null}
```

### llm / complete_meal_23

Today I ate 1 tablespoon of peanut butter.

Expected:
```json
{"intent": "meal_log", "foods": [{"name": "peanut butter", "quantity": 1, "unit": "tablespoons"}], "workouts": [], "date": "2026-11-25", "end_date": null}
```
Observed:
```json
{"intent": "meal_log", "foods": [{"name": "peanut butter", "quantity": 1.0, "unit": "tablespoon"}], "workouts": [], "date": "2026-11-25", "end_date": null}
```

### llm / missing_meal_21

I drank orange juice and ate a muffin today.

Expected:
```json
{"intent": "meal_log", "foods": [{"name": "orange juice", "quantity": 180, "unit": "milliliters"}, {"name": "muffin", "quantity": 1, "unit": "count"}], "workouts": [], "date": "2026-11-25", "end_date": null}
```
Observed:
```json
{"intent": "meal_log", "foods": [{"name": "orange juice", "quantity": 180.0, "unit": "milliliters"}, {"name": "muffin", "quantity": null, "unit": null}], "workouts": [], "date": "2026-11-25", "end_date": null}
```

### llm / missing_meal_25

I had 250 of vegetable curry.

Expected:
```json
{"intent": "meal_log", "foods": [{"name": "vegetable curry", "quantity": 250, "unit": "grams"}], "workouts": [], "date": "2026-11-24", "end_date": null}
```
Observed:
```json
{}
```

### llm / workout_09

I lifted weights for 1 hour today.

Expected:
```json
{"intent": "workout_log", "foods": [], "workouts": [{"name": "weight training", "duration_minutes": 60}], "date": "2026-11-25", "end_date": null}
```
Observed:
```json
{"intent": "workout_log", "foods": [], "workouts": [{"name": "weights", "duration_minutes": 60.0}], "date": "2026-11-25", "end_date": null}
```

### llm / workout_10

I hiked for 90 minutes two days ago.

Expected:
```json
{"intent": "workout_log", "foods": [], "workouts": [{"name": "hiking", "duration_minutes": 90}], "date": "2026-11-23", "end_date": null}
```
Observed:
```json
{"intent": "workout_log", "foods": [], "workouts": [{"name": "hike", "duration_minutes": 90.0}], "date": "2026-11-23", "end_date": null}
```

### llm / workout_11

On 2026-11-17 I rowed for 22 minutes.

Expected:
```json
{"intent": "workout_log", "foods": [], "workouts": [{"name": "rowing", "duration_minutes": 22}], "date": "2026-11-17", "end_date": null}
```
Observed:
```json
{"intent": "workout_log", "foods": [], "workouts": [{"name": "rowed", "duration_minutes": 22.0}], "date": "2026-11-17", "end_date": null}
```

### llm / workout_12

Today I danced for 12.5 minutes.

Expected:
```json
{"intent": "workout_log", "foods": [], "workouts": [{"name": "dancing", "duration_minutes": 12.5}], "date": "2026-11-25", "end_date": null}
```
Observed:
```json
{"intent": "workout_log", "foods": [], "workouts": [{"name": "danced", "duration_minutes": 12.5}], "date": "2026-11-25", "end_date": null}
```

### llm / workout_17

Yesterday I jogged for 1 hour and 15 minutes.

Expected:
```json
{"intent": "workout_log", "foods": [], "workouts": [{"name": "jogging", "duration_minutes": 75}], "date": "2026-11-24", "end_date": null}
```
Observed:
```json
{"intent": "workout_log", "foods": [], "workouts": [{"name": "jogged", "duration_minutes": 75.0}], "date": "2026-11-24", "end_date": null}
```

### llm / history_07

Show my logged calories this week.

Expected:
```json
{"intent": "history", "foods": [], "workouts": [], "date": "2026-11-23", "end_date": "2026-11-25"}
```
Observed:
```json
{"intent": "history", "foods": [], "workouts": [], "date": "2026-11-22", "end_date": "2026-11-25"}
```

### llm / challenge_13

I ate something today, but I cannot remember what it was.

Expected:
```json
{"intent": "meal_log", "foods": [], "workouts": [], "date": "2026-11-25", "end_date": null}
```
Observed:
```json
{"intent": "history", "foods": [], "workouts": [], "date": "2026-11-25", "end_date": "2026-11-25"}
```

### llm / challenge_14

I ate 2 portions of it yesterday, but I have not named the food.

Expected:
```json
{"intent": "meal_log", "foods": [], "workouts": [], "date": "2026-11-24", "end_date": null}
```
Observed:
```json
{"intent": "meal_log", "foods": [{"name": "it", "quantity": 2.0, "unit": "portions"}], "workouts": [], "date": "2026-11-24", "end_date": null}
```

