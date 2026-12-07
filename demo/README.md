# Insights demo dataset

This fixture contains **synthetic presentation data**, not a person's actual food intake or exercise history. It includes 56 meal/snack entries and 10 workouts across November 23–December 6, 2026. Nutrient values were calculated from 13 public USDA FoodData Central records; each food retains its USDA ID, description, gram amount and source URL. This is demo content, not an accuracy benchmark or a dietary recommendation.

## Install on another laptop

Pull the code, install the backend dependencies, and start that laptop's own PostgreSQL database. Keep the laptop's existing `backend/.env` and credentials. From the project root, using the existing Python environment:

```sh
# Preview without adding records:
backend/.venv-local/bin/python backend/seed_demo.py

# Back up existing entries and add the samples:
backend/.venv-local/bin/python backend/seed_demo.py --apply
```

If the environment is named `.venv`, replace `.venv-local` accordingly. Windows users can use `backend\.venv\Scripts\python.exe`.

The script loads `backend/.env` and uses its database connection. It requires no live Gemini or USDA requests. It inserts only missing demo IDs, leaves existing records and goals unchanged, and runs the inserts in one transaction. Running it again skips those IDs, including any demo entries you have since edited. Before adding records, it saves a private local backup under `backups/`; backups and credentials are excluded from Git.

Refresh the app and set **Insights → Week ending → December 6, 2026**. Select Protein to compare November 30–December 6 with November 23–29. The latest demo week has 28 meals/snacks, six workout sessions, 205 workout minutes and six days with activity.

Questions with fixed dates remain reproducible after the presentation date changes:

```text
Which days did I do weight training from 2026-11-30 to 2026-12-06?
And running?
```

Expected: weight training on November 30 and December 3, 75 minutes total; running on December 1 and 4, 55 minutes total. Existing entries on the same dates also count, so totals can differ between laptops. Existing pending nutrition is not filled with invented values or hidden.

To shift the entire fixture, pass a past/current end date, for example `--end-date 2026-12-06 --apply`. A different end date creates a separate set of IDs; avoid installing overlapping sets unless intended. Shifted dates also shift the weekdays. Future end dates are rejected.

To remove the samples later, identify entries by the exact `demo-insights-YYYYMMDD-` prefix. The installer does not delete or overwrite data.
