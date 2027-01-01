# JPAIS-IJC

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25866816.svg)](https://doi.org/10.5281/zenodo.25866816)

Research prototype for building and testing an Indonesian judicial corpus. It covers governance standards, corpus registration, judgment metadata, legal annotation, legal taxonomy, case classification, a knowledge graph, legal memory, AI evaluation and synthetic test data.

## Limits
- The judgments, parties and cases are synthetic. The corpus register holds no real judgments.
- The legal taxonomy is a draft. All 43 concepts are waiting for review by legal experts.
- Ten governance documents are ratified by the author at project level. The other eleven are proposals.
- This is independent research. It is not an official system of the Supreme Court of Indonesia, and automated classifications are not legal findings.
- Module 09 (judicial transparency) is in a separate repository.

## Modules and datasets

| Module | Dataset DOI |
|---|---|
| 00 Governance and Standards | https://doi.org/10.34740/kaggle/dsv/23941038 |
| 01 Public Judgment Corpus Synthetic | https://doi.org/10.34740/kaggle/dsv/23940119 |
| 02 Judgment Metadata Synthetic Demo | https://doi.org/10.34740/kaggle/dsv/23939131 |
| 03 Legal Annotation | https://doi.org/10.34740/kaggle/dsv/23938189 |
| 04 Legal Taxonomy MVP | https://doi.org/10.34740/kaggle/dsv/25606595 |
| 05 Case Classification Pilot | https://doi.org/10.34740/kaggle/dsv/23937414 |
| 06 Legal Knowledge Graph Synthetic MVP | https://doi.org/10.34740/kaggle/dsv/23288488 |
| 07 Sovereign Legal Memory Synthetic | https://doi.org/10.34740/kaggle/dsv/23287169 |
| 08 AI Evaluation Synthetic Benchmark | https://doi.org/10.34740/kaggle/ds/13919332 |
| 10 S0 Synthetic Legal Dataset | https://doi.org/10.34740/kaggle/dsv/23277600 |

## Tests

Run `PYTHONPATH=.:src python -m pytest` inside each module folder.

## How to cite

Mustafa, C. (2027). JPAIS-IJC: Research Software for an Indonesian Judicial Corpus (modules 00-08 and 10) (version 1.0.0) [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.25866816

This DOI covers all versions. Version 1.0.0 alone: https://doi.org/10.5281/zenodo.25866817

## Author and licence

Cecep Mustafa, ORCID [0000-0003-0037-497X](https://orcid.org/0000-0003-0037-497X). Code: MIT, see `LICENSE`. Data files keep the licence stated on their Kaggle page.
