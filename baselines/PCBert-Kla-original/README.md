# PCBert-Kla Original Baseline

This directory contains the PCBert-Kla source notebook and benchmark files.
They are kept separate from the SiteContext-Kla implementation and are not
modified by the matched CLEAR-Lactyl evaluation.

## Contents

```text
PCBert-Kla.ipynb
data/
├── train.csv
├── test.csv
├── feature_train.csv
└── feature_test.csv
```

The benchmark audit and comparator tools in `experiment/sitecontext_kla/`
read these source files without altering them.

## Benchmark Role

The baseline provides:

- 51-amino-acid lysine-centered sequence windows,
- binary Kla/non-Kla labels,
- physicochemical and residue-composition feature tables,
- the original nominal test split retained for historical comparison.

An audit found substantial exact train/test window overlap in this split, so
scores on its nominal test set are not evidence of generalization to unseen
sequence contexts. The primary evaluation protocol is documented in
[`review_data/clear_lactyl_v1/README.md`](../../experiment/sitecontext_kla/review_data/clear_lactyl_v1/README.md).

The original notebook is retained as source material. The source-comparison
runner is:

```text
experiment/sitecontext_kla/scripts/run_replication.py
```
