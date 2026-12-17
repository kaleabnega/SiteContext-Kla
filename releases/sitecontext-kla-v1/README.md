# SiteContext-Kla manuscript release

This directory contains the site index and per-site scores for the
SiteContext-Kla manuscript. The `v1.0.0` GitHub release published the selected
model and predictions; `v1.0.2` adds four comparator checkpoint families.
The five SiteContext-Kla runs use seeds 42, 123, 777, 2025, and 3407. Each
seed is an independent fitted network; scores are not averaged across seeds.

## Files

| File | Contents |
|---|---|
| `clear_lactyl_site_index.csv` | Accession, one-based candidate position, homology group, and locked partition for all 29,431 CLEAR-Lactyl sites. No source windows or labels are redistributed here. |
| `predictions/clear_validation.csv` | SiteContext-Kla scores for all five seeds on the 2,944-site validation partition. |
| `predictions/clear_heldout.csv` | Five-seed scores for SiteContext-Kla, TransKla, AttentionKla, PCBert-Kla, adapted DeepKla, and adapted HybridKla on the 5,888-site held-out partition. |
| `predictions/kladb_full.csv` | SiteContext-Kla scores on the screened 2,990-site KlaDB cohort. |
| `predictions/kladb_1to5.csv` | SiteContext-Kla scores on the screened 1,464-site KlaDB 1:5 subset. |
| `verification.json` | Input hashes, cohort sizes, output hashes, and mean AUPRC values checked against the manuscript. |

Prediction files use the columns `model,seed,accession,position_1based,score`.
The score is a ranking output, not a calibrated biological probability.
The `clear_heldout.csv` file contains one record per method, seed, and site;
it does not represent a cross-seed ensemble. Adapted HybridKla retains its
own within-seed fold ensemble. Join scores to the regenerated locked manifest
by accession and one-based position to recover labels for metric calculation.
The [comparator checkpoint release](COMPARATOR_CHECKPOINTS.md) provides
TransKla, AttentionKla, PCBert-Kla, and adapted DeepKla weights. Adapted
HybridKla weights are not included. See the
[checkpoint catalog](../../artifacts/checkpoints/README.md) for their
original experiment paths.

## Dataset provenance

The CLEAR-Lactyl full labeled manifest is derived from the
[AttentionKla data release](https://github.com/lee190632/AttentionKla/tree/main/data),
the pinned human UniProt proteome, and a KlaDB conflict screen. It is **not**
redistributed in this release because permission to republish the complete
source-derived sequences and labels has not been established. The
[benchmark protocol](../../experiment/pcbert_kla_clean/review_data/clear_lactyl_v1/README.md)
provides source checksums, selection rules, MMseqs2 parameters, split seed,
and commands to regenerate the labeled manifest. The tracked
[protein-group assignments](../../experiment/pcbert_kla_clean/review_data/clear_lactyl_v1/protein_group_assignments.csv)
identify each protein's locked partition. The regenerated
`outputs/clear_lactyl_locked/full_manifest.csv` must have SHA-256
`f3fbb6dddf346fd0086d693f783ec476ec802eb56586ed3225a2eda82f72551b`;
its `split_audit.json` must have SHA-256
`7bf570becb2fc2dcf3878d20d7bb8ed276dd7ddc8658c23b664a0a39b8388d00`.

The screened KlaDB cohort construction and source checksums are documented
in the [KlaDB cohort protocol](../../experiment/pcbert_kla_clean/review_data/clear_kladb_external_v1/README.md).
These cohorts are separate-source sensitivity evaluations, not an untouched
study-disjoint test.

## Model and inference

The five SiteContext-Kla weights and seed reports are in
[`artifacts/checkpoints/sitecontext-kla/`](../../artifacts/checkpoints/sitecontext-kla/).
The model requires the frozen `facebook/esm2_t30_150M_UR50D` snapshot at
revision `a695f6045e2e32885fa60af20c13cb35398ce30c`. That pretrained
backbone is distributed by its original publisher and is not included here.
Use the [inference guide and example](../../experiment/pcbert_kla_clean/examples/README.md)
with [`predict_sitecontext_kla.py`](../../experiment/pcbert_kla_clean/scripts/predict_sitecontext_kla.py).
Training configuration and environment information are in the
[Slurm job documentation](../../experiment/pcbert_kla_clean/hpc/README.md)
and [`artifacts/environment/`](../../artifacts/environment/).

## Verification

Run `sha256sum` on the CSV files and compare the values with
`verification.json`. The export script is
[`export_sitecontext_release.py`](../../experiment/pcbert_kla_clean/scripts/export_sitecontext_release.py);
it checks source hashes, site coverage, labels, score ranges, and mean AUPRC
before writing the label-free files. The verified mean held-out AUPRC is
0.89432828 for SiteContext-Kla, 0.85919734 for TransKla, 0.84671969 for
adapted HybridKla, 0.81784732 for PCBert-Kla, 0.81742317 for adapted
DeepKla, and 0.80570783 for AttentionKla. The selected-model KlaDB mean
AUPRC is 0.18180535 for the full cohort and 0.31564121 for the 1:5 subset.
