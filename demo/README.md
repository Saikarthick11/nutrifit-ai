# Synthetic Journal Demonstration Dataset

## Purpose and provenance

The dataset supports reproducible demonstrations of journal queries, nutrition summaries and activity comparisons. It contains 56 meal/snack entries and 10 workouts across two consecutive weeks. Nutrient values were calculated from 13 public USDA FoodData Central records; each food retains its USDA identifier, description, gram amount and source URL.

These are synthetic records, not personal health data, an accuracy benchmark or dietary recommendations.

## Installation

Install the backend dependencies and start the local PostgreSQL database. Preserve the existing `backend/.env` and credentials. From the repository root, using the configured Python environment:

```sh
backend/.venv/bin/python backend/seed_demo.py
backend/.venv/bin/python backend/seed_demo.py --apply
```

The first command previews the installation; the second backs up existing records and inserts the samples. Replace `.venv` with `.venv-local` if that is the environment name. On Windows, use `backend\.venv\Scripts\python.exe`.

The installer reads `backend/.env` and requires no live LLM or USDA requests. Inserts run in one transaction. Only missing demo identifiers are inserted; existing records and goals remain unchanged. Repeated installation skips existing identifiers, including edited demo entries. Before insertion, a private backup is created under `backups/`, which is excluded from Git.

## Reproducible demonstration

Use the `start` and `end` values printed by the installer to identify the installed interval. Refresh the application and set **Insights → Week ending** to that end value. Selecting Protein compares the final seven days with the preceding seven days.

The final week contains 28 meals/snacks, six workout sessions, 205 workout minutes and six activity days. To test contextual questions, replace the placeholders below with the final week's bounds:

```text
Which days did I do weight training from <week-start> to <week-end>?
And running?
```

Within that week, weight training occurs on the first and fourth days, totaling 75 minutes; running occurs on the second and fifth days, totaling 55 minutes. Existing records in the same interval also contribute to totals, so installations can produce different combined values. Pending nutrition remains explicitly incomplete.

## Temporal configuration and data lifecycle

The default interval is defined in the fixture and installer. To shift the dataset, supply `--end-date` with a past or current ISO-formatted date (`YYYY-MM-DD`), together with `--apply`. Future end dates are rejected. Shifting preserves relative spacing but can change the weekdays.

Each end date generates a distinct identifier set. Avoid installing overlapping intervals unless the resulting combined records are intended. Demo records are identified by the exact `demo-insights-YYYYMMDD-` prefix. The installer does not delete or overwrite records.
