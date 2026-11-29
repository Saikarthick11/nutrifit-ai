# Public-corpus pilot

Sources: https://cs.ijs.si/repository/FoodBase/foodbase.zip and https://github.com/mayaepps/exercise-logs (author repository; MIT license).

Downloaded raw corpora and sampled text are local-only and ignored by Git. No pickle files were executed. FoodBase redistribution permissions have not been established.

The deterministic sample uses seed 1128, 20 examples per corpus. Exercise Logs uses the authored test split (600 sentences). FoodBase has 1000 curated documents; only 484 aligned exactly with the adapter tokenizer. The other 516 were excluded before sampling. This is a biased eligibility subset and a small pilot, not a full-corpus benchmark.

Run `python evaluation/public_ner.py --prepare` after restoring the raw XML and exercise_testDataWithPOS.csv. Then run without --prepare to call Gemini (40 requests). Results contain token offsets, not the raw text. The prompt is a separate span-NER adapter, not the production logging extractor. Baseline is a small token vocabulary adapter. Do not compare these scores directly with custom-frame exact match.
