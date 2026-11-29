# Independent label agreement exercise

Each teammate labels their own 20 inputs before seeing the other sheet or the existing answer key. Do not discuss labels until both are finished. Use the initial message only; do not invent follow-up answers. Reference date is November 25, 2026.

Replace each null `label` with an object containing intent, foods, workouts, date and end_date. Missing values stay null; empty entity lists are []. Foods have name, quantity and unit. Workouts have name and duration_minutes. Intent is meal_log, workout_log, history or unknown. Use the conventions in ../datasets/v1_1_frozen/ANNOTATION_GUIDE.md. Do not open LABEL_REVIEW.md while labeling.

After both files are complete:

```sh
python3 evaluation/annotation/agreement.py evaluation/annotation/saikarthick_blind.json evaluation/annotation/daksh_blind.json --output evaluation/annotation/agreement_results.json
```

The script reports raw intent agreement, Cohen's kappa, exact frame agreement and disagreements. Resolve disagreements only after recording independent scores. A score has not been produced: neither teammate has submitted labels. These familiar development cases provide a small agreement exercise, not a new independent test set. AI-generated labels cannot stand in for either teammate.
