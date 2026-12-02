# Demo and release checklist

1. Start Docker Desktop and the existing database (`docker compose up -d --wait db`). Do not recreate or remove the volume.
2. Start the backend from backend with `.venv/bin/python -m uvicorn main:app --reload`; start the frontend with `npm run dev` from frontend.
3. Open Home. Enter “I ate 2 eggs and walked today.” Answer the duration question with “25 minutes.” Review an appropriate egg preparation/portion and confirm once. Verify the assistant confirms both activities.
4. Open Dashboard / Journal. Verify both foods and workout minutes, then edit the entry if needed. Use clearly identified demo records; avoid deleting personal records.
5. Ask “How long did I exercise today?” in Questions and check it against the journal. Ask a weekly protein comparison and show that unlogged days are not treated as zero intake.
6. Show an incomplete entry and explain why it is not saved. Show an unsupported question and the bounded response.
7. Present the retained complete comparison separately from post-fix regression results. Explain the small public-data pilot and pending reviewer agreement honestly.

Automated regression commands:

```sh
(cd backend && .venv/bin/python -m pytest tests -q)
backend/.venv/bin/python evaluation/integration_validation.py
backend/.venv/bin/python -m unittest discover -s evaluation -p 'test_*.py'
(cd frontend && node --experimental-strip-types --test tests/data.test.mjs && npm run build)
```

Live scripts `evaluation/live_release_check.py` and `evaluation/live_workflow_check.py` consume API quota. The latter uses in-memory storage, not your journal. Saved results are already available; rerunning is optional.

Before submission: complete independent reviewer labels, reconcile after calculating agreement, confirm the instructor's format, and review the report draft. Publishing or pushing has not been performed. Keep .env, personal databases, raw corpus text and secrets out of a release.
