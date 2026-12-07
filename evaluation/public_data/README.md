# Public-Corpus Entity Extraction Pilot

## Objective and sources

This exploratory pilot evaluates span-based entity extraction using external corpora. It uses a separate NER adapter and therefore addresses a different task from the application's structured meal/workout extraction benchmark.

| Corpus | Source and access conditions |
| --- | --- |
| FoodBase | [Corpus archive](https://cs.ijs.si/repository/FoodBase/foodbase.zip); redistribution permissions have not been established. |
| Exercise Logs | [Author repository](https://github.com/mayaepps/exercise-logs); MIT license. |

Downloaded corpora and sampled text remain local and are excluded from Git. No pickle files were executed during preparation.

## Sampling protocol

Sampling is deterministic, using seed `1128` and 20 examples per corpus. Exercise Logs supplies an authored test split of 600 sentences. Of 1,000 curated FoodBase documents, 484 aligned exactly with the adapter tokenizer; the remaining 516 were excluded before sampling.

This alignment requirement introduces selection bias. The resulting 40-example sample is an exploratory pilot, not a representative full-corpus evaluation.

## Execution

Restore the raw XML and `exercise_testDataWithPOS.csv` expected by `evaluation/public_ner.py`, then prepare the sample from the repository root:

```sh
backend/.venv/bin/python evaluation/public_ner.py --prepare
```

Run the script without `--prepare` to invoke the LLM for 40 requests. Live execution requires credentials and quota. Result files contain token offsets rather than the raw text.

## Interpretation

The LLM prompt is a dedicated span-NER adapter, while the baseline uses a limited token vocabulary. Neither adapter is identical to the production logging extractor. Consequently, these scores should not be compared directly with custom-frame exact match. Corpus eligibility, sample size and adapter differences constrain conclusions about generalization.
