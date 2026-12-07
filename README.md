# NutriFit AI

A conversational nutrition and activity journal developed for CS 678 Advanced NLP. Built with React, TypeScript, FastAPI, PostgreSQL, Gemini, and USDA FoodData Central.

## Features

- Meal and workout logging with follow-up questions, editable dates and quantities, meal labels, and optional notes.
- USDA food matching, portion-based nutrition calculations, and nutrition-label scanning.
- Confirmed-entry storage, editing, meal shortcuts, and daily goals.
- Journal, dashboard, and weekly summaries.
- Cached nutrition lookup and saving meals with nutrition pending during outages.

## Setup

Requirements: Python 3.14 (tested), Node.js 22.6+, and Docker Desktop.

```sh
git clone https://github.com/Saikarthick11/nutrifit-ai.git
cd nutrifit-ai
cp .env.example .env
cp backend/.env.example backend/.env
```

Set `POSTGRES_PASSWORD` in the root `.env`. In `backend/.env`, configure `DATABASE_URL` with the same password and port `5433`, plus `GEMINI_API_KEY` and `USDA_API_KEY`. Environment files and databases are excluded from Git.

Start the database and backend:

```sh
docker compose up -d --wait db
cd backend
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m uvicorn main:app --reload
```

In another terminal:

```sh
cd frontend
npm ci
npm run dev
```

Open http://localhost:5173. API documentation: http://localhost:8000/docs.
On Windows, use `.venv\Scripts\python.exe` in place of `.venv/bin/python`.

## Usage

Enter a message such as “I ate 2 slices of toast and 2 eggs today” or “I walked for 30 minutes today.” Answer any follow-up questions, review the date and amounts, then select **Save meal** or **Save workout**. The date defaults to today and can be changed. Refreshing starts a fresh chat while saved journal entries remain. Use the journal to edit entries and Questions or Weekly insights to explore saved records.

The Dashboard shows workouts for its selected day, and Insights shows sessions, minutes, activity days and dated workouts for the seven days ending on its selected date. Ask “Which days did I do weight training this week?” or “Which days did I run this week?” to see matching dates and durations. Follow up with “And running?” to keep the date range, “Last week?” to keep the activity, or “Show all workouts” to clear the activity filter. “This week” means Monday through today; “last week” means the previous Monday through Sunday. Strength training and weightlifting match weight training. Only confirmed entries count; missing durations remain unknown, and days without logs do not imply rest days.

## Presentation data

See [the reproducible Insights demo](demo/README.md) to add the synthetic two-week dataset to a local database. The installer preserves existing entries, backs them up locally, and skips duplicate demo IDs.

## Tests and evaluation

```sh
# From backend/
.venv/bin/python -m pytest -q

# From frontend/
node --experimental-strip-types --test tests/*.test.mjs
npm run build
```

The December 5 evaluation compares rule-based and Gemini extraction on 200 synthetic development cases. Both achieved 155/200 (77.5%) final-target exact match without clarification and 200/200 (100%) with clarification, with no failed extraction attempts remaining after the configured retry policy. On 60 separate scripted dialogues, rule-based matched 126/126 turns and Gemini matched 125/126; one Gemini request failed. These are development-set results, not independent real-user accuracy estimates. See [evaluation](evaluation/README.md) for setup, metrics, results and limitations.

## Scope

Local single-user prototype without authentication. Supports meal, workout, and combined same-day entries. Nutrition comes from USDA or reviewed labels; missing values remain unknown. Workout duration is recorded without estimating calorie burn. Gemini is used through its API without training or fine-tuning.

## Data sources

- [USDA FoodData Central](https://fdc.nal.usda.gov/)
- [Gemini API](https://ai.google.dev/)
- [Evaluation dataset sources and licenses](evaluation/public_data/README.md)
