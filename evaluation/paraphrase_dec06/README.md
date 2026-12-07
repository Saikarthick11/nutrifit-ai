# Exploratory Paraphrase Sensitivity Study

## Objective and experimental design

This model-assisted evaluation contains 12 paired scenarios (24 messages): one straightforward and one varied expression per scenario. It is synthetic, not independently reviewed, and not a representative accuracy benchmark. There were no follow-ups or implementation tuning in this experiment.

## Recorded results

| Wording | Rule-based | LLM |
| --- | ---: | ---: |
| Straightforward | 12/12 | 12/12 |
| Varied | 0/12 | 11/12 |
| Overall | 12/24 | 23/24 |

`results.json` contains the completed historical run, its model/version metadata, input and implementation hashes, predictions and errors. The remaining LLM exact-match failure expresses 250 milliliters as 0.25 liters. It is a representation mismatch under the strict scorer, not a different consumed volume. Results describe this test only.

## Annotation provenance

`protocol.txt` records the procedure. Original labels and the interrupted initial connection-failure run are preserved for provenance. Canonical unit labels were corrected consistently before any successful LLM response. The completed run and interrupted attempt have separate result files.

## Reproduction procedure

To rerun both methods with the shared runner from the repository root (requires Gemini credentials and quota):

```sh
backend/.venv/bin/python evaluation/run.py --modes baseline llm --dataset evaluation/paraphrase_dec06/cases.json --output evaluation/results/paraphrase_rerun.json
```

The general runner evaluates both clarification settings; use the `clarification: false` rows to compare with this experiment. Use `--modes baseline` for an offline-only check. Write new results under `evaluation/results/` rather than overwriting the historical evidence. Equivalent-unit scoring and larger unseen datasets remain future evaluation improvements.
