# NutriFit AI

### Conversational Information Extraction for Nutrition and Activity Tracking

**CS 678 — Advanced Natural Language Processing, George Mason University**
Saikarthick Chandrasekaran · Daksh Mohan

[Methodology](#methodology) · [Architecture](#system-architecture) · [Evaluation](#experimental-design-and-results) · [Installation](#run-locally) · [Reproducibility](#reproduce-the-baseline-without-external-api-calls)

## Abstract

NutriFit AI is a conversational application that transforms natural-language meal and workout descriptions into structured, user-confirmed journal records. The system integrates intent classification, slot filling, entity normalization and contextual dialogue handling with nutrition retrieval from USDA FoodData Central. A rule-based extractor and a prompted pretrained language model provide alternative approaches to structured prediction. Schema validation, deterministic nutrient calculations and explicit user confirmation separate language interpretation from record persistence. Evaluation examines extraction correctness, clarification and conversational consistency on synthetic development data, with an additional exploratory study of paraphrase sensitivity.

## Problem formulation and research questions

A tracking message may contain several entities, incomplete portions, relative dates or corrections to earlier statements. The extraction task is to map the message and conversation context to a structured frame containing intent, foods, quantities, units, activities, durations and temporal fields. Food references must subsequently be linked to suitable nutrition records before portion-based totals can be calculated.

The project investigates three questions:

1. **Extraction:** How does prompted LLM extraction compare with an explicit rule-based baseline under a shared schema and scoring procedure?
2. **Clarification:** How does additional user information affect final-frame correctness when the initial description is incomplete?
3. **Context and robustness:** Can the system retain the appropriate draft across corrections and interpret different expressions of the same information?

## Technical contributions

- An integrated conversational pipeline connecting structured NLP output to reviewed nutrition records and persistent meal/workout entries.
- Two extraction approaches evaluated against common reference frames, including conditions with and without scripted clarification.
- Stateful draft handling for follow-up responses and corrections, with validation before confirmation.
- A reproducible evaluation suite that separates extraction, dialogue behavior and application-level verification.

## Methodology

### Structured extraction

The rule-based approach uses dictionaries and explicit patterns. The LLM approach supplies conversation history, the reference date and the previous draft to a pretrained Gemini model, requesting JSON constrained by the extraction schema. Pydantic validates the returned structure. These are alternative extraction modes; the application does not automatically switch to rules after an LLM failure.

The default model is `gemini-3.5-flash-lite`, configurable through `GEMINI_MODEL`. No model training or fine-tuning is performed. Transient extraction failures receive one retry before an error is returned.

| NLP component | Role in the system |
| --- | --- |
| Intent classification | Identify meal, workout, combined logging, history and unknown requests. |
| Slot filling | Extract food names, quantities, units, activity names, durations and dates. |
| Entity normalization | Map supported name variants, units and activity aliases to consistent representations. |
| Temporal interpretation | Resolve relative dates and date ranges using a controlled reference date. |
| Dialogue state management | Associate clarification replies and corrections with the current draft. |
| Food entity linking | Retrieve USDA candidates for extracted mentions and support user-confirmed selection. |
| Journal question answering | Interpret supported questions and compute responses from confirmed records. |

### Validation, grounding and confirmation

Language extraction produces a draft rather than a saved record. Users can supply missing information and edit food preparations, portions or dates before confirming. Nutrition calculations use selected USDA records or reviewed label values; the language model does not generate nutrient totals.

The application excludes unsaved drafts from journal answers and distinguishes missing nutrition from zero intake. USDA caching and explicit saving with nutrition pending support interrupted lookups. These mechanisms preserve the distinction between an interpreted description, a reviewed food match and a confirmed record.

## System architecture

```mermaid
flowchart TD
    UI[React / TypeScript interface] --> API[FastAPI and conversation state]
    API --> EX[Rule-based or LLM extraction]
    EX --> VAL[Pydantic validation]
    VAL --> REVIEW[Editable draft and user review]
    USDA[USDA FoodData Central] --> REVIEW
    REVIEW --> CALC[Deterministic portion calculations]
    CALC --> CONFIRM[Explicit confirmation]
    CONFIRM --> DB[(PostgreSQL journal)]
    DB --> QA[Queries and aggregate calculations]
    QA --> UI
```

| Layer | Technologies and responsibilities |
| --- | --- |
| Interface | React, TypeScript and Vite; conversational input, review forms and visual summaries. |
| API and validation | Python, FastAPI and Pydantic; requests, structured schemas and draft transitions. |
| Language processing | Rule-based parsing and the Gemini API; extraction and supported query interpretation. |
| Nutrition | USDA FoodData Central and reviewed nutrition labels; candidate retrieval and portion calculations. |
| Persistence | SQLAlchemy and PostgreSQL; confirmed journal records and cached nutrition data. |

Application functionality includes meal/workout logging, saved-entry editing, nutrition-label review, meal shortcuts, daily goals and weekly comparisons. The interface supports desktop and mobile web layouts.

## Experimental design and results

### Evaluation protocol

The primary dataset contains **200 synthetic examples across 40 scenario families**: 50 complete meals, 40 incomplete descriptions, 40 workouts, 30 history queries, 30 challenge cases and 10 combined entries. Each case supplies a reference date, an expected frame and, where applicable, scripted clarification responses.

The experiment crosses extraction method (rules or LLM) with clarification (disabled or enabled). A separate dialogue suite evaluates 60 scripted conversations containing 126 user messages. The exploratory paraphrase study uses 12 paired scenarios, each expressed in straightforward and varied wording.

| Metric | Definition |
| --- | --- |
| Frame exact match | Entire annotated output matches the reference, including entity ordering. |
| Slot accuracy | Fraction of expected fields with matching values. |
| Intent macro F1 | Classification performance averaged across intent classes. |
| Entity-name micro F1 | Exact typed-name matching across cases; this is not token-span NER. |
| Quantity linking | Correct food-name, quantity and unit associations. |
| Dialogue correctness | Exact per-message frames and conversations in which every frame matches. |

### Primary extraction benchmark — December 5, 2026

| Method | Without clarification | With clarification |
| --- | ---: | ---: |
| Rule-based | 155/200 | 200/200 |
| LLM | 155/200 | 200/200 |

Both methods resolve 45 additional cases with clarification. The no-clarification condition is scored against the final target, which can include details absent from the initial message. Accordingly, the difference reflects the value of additional information as well as extraction behavior; it is not a controlled measure of model capability alone.

### Paraphrase sensitivity — December 6, 2026

| Input wording | Rule-based | LLM |
| --- | ---: | ---: |
| Straightforward | 12/12 | 12/12 |
| Varied | 0/12 | 11/12 |
| Overall | 12/24 | 23/24 |

The LLM handles more wording variations in this exploratory sample. Its remaining exact-match failure represents 250 milliliters as 0.25 liters, illustrating the sensitivity of strict comparison to equivalent unit representations. The [paraphrase protocol and predictions](evaluation/paraphrase_dec06/README.md) are included in the repository.

### Dialogue consistency — December 5, 2026

| Method | Exact messages | Entire conversations correct |
| --- | ---: | ---: |
| Rule-based | 126/126 | 60/60 |
| LLM | 125/126 | 59/60 |

One external LLM request failed. All returned dialogue predictions matched their references. This distinguishes prediction correctness from service availability, both of which affect end-to-end behavior. Dialogue extraction tests are separate from persisted API workflows and browser interactions.

### Interpretation and threats to validity

The datasets were authored with model assistance and used during development, including baseline tuning. Repeated scenario families limit diversity, and independent human annotation agreement has not been measured. The reported results therefore characterize development-set behavior rather than unseen-user accuracy. The small paraphrase study does not establish general model superiority, and equivalent-unit mismatches can understate semantic correctness under strict scoring.

Results correspond to the dated experiments rather than every subsequent source revision. The [evaluation documentation](evaluation/README.md) records scoring details, model/prompt versions and reproduction commands. Raw December 5 predictions and provenance remain in the local, Git-ignored results directory and are not distributed in a fresh clone.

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

In a second terminal, open the frontend directory in your clone:

```sh
cd nutrifit-ai/frontend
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

Optional presentation records: follow [demo/README.md](demo/README.md). The synthetic dataset contains 56 meal/snack entries and 10 workouts. The installer backs up existing entries and skips duplicate demo IDs. Demo data is not evaluation evidence.

### Reproduce the baseline without external API calls

From the repository root, after installing backend dependencies:

```sh
backend/.venv/bin/python evaluation/run.py --modes baseline --dataset evaluation/datasets/v2_prepared/extraction_200.json --output evaluation/results/submission_baseline.json
backend/.venv/bin/python evaluation/run_dialogues.py --mode baseline --output evaluation/results/submission_dialogues_baseline.json
backend/.venv/bin/python evaluation/summarize_v2.py --prefix submission
```

Live LLM runs require credentials and consume quota. Extraction/dialogue benchmarks do not save journal records or request USDA nutrition.

## Software verification

Run these application and evaluation checks from the repository root:

```sh
(cd backend && .venv/bin/python -m pytest -q)
backend/.venv/bin/python -m unittest discover -s evaluation -p 'test_*.py'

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

## Limitations and future directions

**Nutrition coverage.** Regional dishes and branded products may lack suitable supported records. Broader candidate coverage and improved matching remain areas for development.

**External dependencies.** LLM and USDA requests can time out or reach quota limits despite retries and caching. Automatic rule-based fallback is not implemented.

**Deployment scope.** The application is a local single-user prototype without authentication. Clients sharing a backend share its journal. Workout duration is recorded without estimating calorie expenditure.

**Further evaluation.** Larger unseen datasets, independent annotation and real-user task studies are needed to assess generalization, task completion and correction effort.

**Personalized recommendations.** A future extension could translate confirmed nutrition/activity patterns and user goals into actionable suggestions beyond existing summaries and comparisons.

## Resources

- [USDA FoodData Central](https://fdc.nal.usda.gov/)
- [Gemini API](https://ai.google.dev/)
- [Public-corpus sources and licensing](evaluation/public_data/README.md)
- [Synthetic demo data](demo/README.md)
