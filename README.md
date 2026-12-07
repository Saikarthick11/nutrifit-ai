# NutriFit AI

**Conversational information extraction for nutrition and activity tracking**

CS 678 — Advanced Natural Language Processing, George Mason University

Saikarthick Chandrasekaran and Daksh Mohan

NutriFit AI converts natural-language meal and workout descriptions into structured journal entries. It combines a rule-based extraction baseline with a prompted pretrained LLM, validates the extracted fields, retrieves USDA nutrition records, and asks users to review entries before saving. Users can query confirmed records and inspect nutrition and activity summaries.

## NLP methodology

The research question is whether a pretrained LLM improves extraction over explicit rules, and how clarification affects completeness and correctness.

| Component | Implementation |
| --- | --- |
| Intent classification | Distinguish meal, workout, combined logging, history and unknown requests. |
| Information extraction / slot filling | Extract food names, quantities, units, activities, durations and dates. |
| Rule-based baseline | Dictionaries and patterns provide an explicit comparison method. |
| LLM extraction | Prompt Gemini to return JSON constrained by the extraction schema; validate with Pydantic. |
| Entity normalization | Normalize food/unit expressions and activity aliases. |
| Temporal interpretation | Resolve relative dates and requested date ranges using a reference date. |
| Dialogue state | Maintain drafts across clarification replies, additions and corrections. |
| Food entity linking | Retrieve USDA candidates and let users confirm food identity and portion. |
| Journal question answering | Interpret supported queries and compute answers from confirmed records. |

The LLM is used through an API, without training or fine-tuning. The configured default is `gemini-3.5-flash-lite`; `GEMINI_MODEL` can override it. Rule-based extraction is a separate mode, **not an automatic fallback** after an LLM failure. Transient extraction failures receive one retry before an error is returned.

## System architecture

```text
React / TypeScript interface
        |
FastAPI endpoints and conversation state
        |
Rule-based or LLM extraction -> Pydantic validation
        |
USDA candidate retrieval -> User review -> Portion-based calculation
        |
PostgreSQL confirmed journal -> Questions, dashboard and insights
```

The model interprets language; application logic computes nutrition totals from selected records. Unsaved drafts are excluded from answers. Missing nutrition remains unknown rather than zero. USDA caching and explicit saving with nutrition pending support interrupted lookups.

## Application features

- Meal and workout logging, editable dates/amounts, preparation selection and confirmation.
- Nutrition-label scanning with user review, saved-entry editing, meal shortcuts and daily goals.
- Daily journal and weekly nutrition/activity summaries.
- Date-aware questions and contextual follow-ups over confirmed records.
- Responsive desktop/mobile web interface.

## Run locally

### Requirements

- Python 3.14 (tested).
- Node.js 22.6 or newer with npm.
- Docker Desktop for PostgreSQL.
- Gemini and USDA API credentials for live extraction and nutrition lookup. Offline baseline evaluation does not require them.

### 1. Configure a fresh clone

```sh
git clone https://github.com/Saikarthick11/nutrifit-ai.git
cd nutrifit-ai
cp .env.example .env
cp backend/.env.example backend/.env
```

For an existing installation, keep the existing environment files and database. Set `POSTGRES_PASSWORD` in the root `.env`. In `backend/.env`, set:

| Variable | Purpose |
| --- | --- |
| `DATABASE_URL` | PostgreSQL connection using the same password, database/user `nutrifit`, and host port `5433`. URL-encode reserved characters in the password. |
| `GEMINI_API_KEY` | LLM credentials. |
| `GEMINI_MODEL` | Model ID; the example file supplies the default. |
| `USDA_API_KEY` | FoodData Central credentials. |
| `APP_TIMEZONE` | Date interpretation, default `America/New_York`. |
| `FRONTEND_ORIGIN` | Allowed frontend origin, default `http://localhost:5173`. |

### 2. Start the database and backend

From the repository root:

```sh
docker compose up -d --wait db
python3 -m venv backend/.venv
backend/.venv/bin/python -m pip install -r backend/requirements.txt
cd backend
.venv/bin/python -m uvicorn main:app --reload
```

### 3. Start the frontend

In a second terminal:

```sh
cd nutrifit-ai/frontend  # Use the path to your clone.
npm ci
npm run dev
```

Open **http://localhost:5173**. API documentation is at **http://localhost:8000/docs**. The frontend development server proxies `/api` to the backend. On Windows, replace `.venv/bin/python` with `.venv\Scripts\python.exe`.

Stop the servers with Ctrl+C. `docker compose stop db` stops the database while retaining its volume. Environment files, local databases, backups and generated results are excluded from Git.

## Example workflow

1. Enter “I ate 2 slices of toast and 2 eggs today” or “I walked for 30 minutes today.”
2. Provide missing details when requested, or adjust them in the review form. Review food matches and portions before confirming.
3. Save the meal/workout and inspect it in Dashboard / Journal.
4. Ask “What did I eat for lunch today and how much protein was there?” or “Which days did I do weight training this week?”
5. Follow up with “And running?” to retain the date range, or “Last week?” to retain the activity.

“This week” means Monday through today. “Last week” means the previous Monday through Sunday. Insights uses the seven days ending on its selected date. Days without logs do not imply zero intake or rest days.

Optional presentation records: follow [demo/README.md](demo/README.md). The synthetic dataset contains 56 meal/snack entries and 10 workouts. Installation is explicit, backs up existing entries and skips duplicate demo IDs. Demo data is not evaluation evidence.

## NLP evaluation

The original benchmark contains **200 synthetic development examples across 40 scenario families**. We compare both extraction methods with and without scripted clarification. Metrics include frame exact match, slot accuracy, intent F1 and food–quantity–unit linking.

Recorded December 5, 2026 results:

| Method | No clarification: exact frames | With clarification: exact frames |
| --- | ---: | ---: |
| Rule-based | 155/200 | 200/200 |
| LLM | 155/200 | 200/200 |

Separate dialogue tests cover context and corrections across 60 conversations:

| Method | Exact messages | Entire conversations correct |
| --- | ---: | ---: |
| Rule-based | 126/126 | 60/60 |
| LLM | 125/126 | 59/60 |

One LLM request failed; all returned dialogue predictions matched. These are historical development-set results, not a fresh evaluation of every subsequent change. The examples were used during development and are not an independent unseen benchmark. No-clarification scores use the final target, which may contain details absent from the initial input. Perfect scores on these cases do not imply universal accuracy.

See [evaluation/README.md](evaluation/README.md) for protocol, metrics, provenance and live-run commands. Raw December 5 outputs are local and Git-ignored, not included in a fresh clone.

### Reproduce the baseline without external API calls

From the repository root, after installing backend dependencies:

```sh
backend/.venv/bin/python evaluation/run.py --modes baseline --dataset evaluation/datasets/v2_prepared/extraction_200.json --output evaluation/results/submission_baseline.json
backend/.venv/bin/python evaluation/run_dialogues.py --mode baseline --output evaluation/results/submission_dialogues_baseline.json
backend/.venv/bin/python evaluation/summarize_v2.py --prefix submission
```

Live LLM runs require credentials and consume quota. Extraction/dialogue benchmarks do not save journal records or request USDA nutrition.

A separate [December 6 exploratory paraphrase test](evaluation/paraphrase_dec06/README.md) contains 12 paired scenarios. Rules matched 12/24 messages and the LLM 23/24 under strict exact match. Its predictions and provenance are included; this small synthetic test does not establish general superiority.

## Software verification

These checks verify application and evaluation code, separately from model accuracy:

```sh
# From the repository root:
(cd backend && .venv/bin/python -m pytest -q)
backend/.venv/bin/python -m unittest discover -s evaluation -p 'test_*.py'

# Frontend tests and production build:
(cd frontend && npm test && npm run build)
```

## Repository guide

| Path | Contents |
| --- | --- |
| `backend/` | API, extraction, dialogue handling, nutrition retrieval and persistence. |
| `frontend/src/` | React interface and typed client logic. |
| `backend/tests/`, `frontend/tests/` | Application regression tests. |
| `evaluation/` | Benchmark runners, fixtures, scoring and protocol documentation. |
| `demo/` | Optional synthetic presentation data and installation instructions. |

## Limitations and future work

- Regional dishes and branded products may lack suitable supported nutrition records.
- External LLM/USDA requests can time out or reach quota limits despite recovery mechanisms.
- This is a local single-user prototype without authentication: clients sharing a backend share its journal.
- Workout duration is recorded without estimating calorie expenditure.
- Evaluation is synthetic and development-oriented; independent user evaluation remains future work.
- Future work includes personalized suggestions from confirmed patterns and goals, broader food coverage and separate user accounts.

## Data sources

- [USDA FoodData Central](https://fdc.nal.usda.gov/)
- [Gemini API](https://ai.google.dev/)
- [Evaluation data sources and licensing](evaluation/public_data/README.md)
