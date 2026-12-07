# USDA Candidate Retrieval Fixture

## Purpose

`usda_search.json` preserves USDA candidate responses used by `evaluation/prepare_v2.py` to construct the fixed-candidate food-matching dataset. Holding the candidate pool constant allows matching behavior to be evaluated independently of changes in live retrieval.

## Use and interpretation

The preparation script consumes this file as an input fixture. Dataset structure and scoring are documented in the [prepared benchmark protocol](../datasets/v2_prepared/README.md).

This fixture does not establish current USDA service availability, comprehensive food coverage or live retrieval accuracy. Results obtained with these candidates describe selection within a controlled candidate pool.
