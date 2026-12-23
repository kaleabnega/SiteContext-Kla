# SiteContext-Kla

SiteContext-Kla predicts human protein lysine lactylation sites using the
sequence surrounding a candidate lysine and a representation of its full
protein. The local pathway encodes a 51-residue, lysine-centered window with
learned residue and position embeddings and a two-layer bidirectional LSTM.
The protein-context pathway uses frozen ESM2-150M residue representations.
Candidate-site and pooled context vectors from both pathways are combined by
one classifier. Each training seed yields a separate fitted predictor; the
reported five-run results are not a cross-seed ensemble.

![SiteContext-Kla architecture](docs/sitecontext_kla_architecture.png)



## Study data and evaluation

The primary benchmark contains 29,431 accession-verified CLEAR-Lactyl
candidate sites, partitioned into protein- and qualifying homology-group-
disjoint training, validation, and held-out sets. The held-out set contains
5,888 sites. Across five independent training seeds, SiteContext-Kla achieved
held-out AUPRC 0.8943 +/- 0.0031 (mean +/- sample standard deviation).
Screened KlaDB cohorts provide separate-source evaluations at lower annotated-
positive fractions. Sites without reported lactylation are putative negatives;
model outputs are prediction scores, not calibrated biological probabilities.

The [benchmark protocol](experiment/sitecontext_kla/review_data/clear_lactyl_v1/README.md)
specifies source checksums, quality control, homology grouping, and partition
generation. Source-derived sequences and labels are not redistributed here.
The [release manifest](releases/sitecontext-kla-v1/README.md) supplies a
label-free site index and per-site scores, with instructions for reconstructing
the labeled benchmark from its original sources.

## Repository layout

| Location | Contents |
|---|---|
| [`experiment/sitecontext_kla/src/sitecontext_kla/`](experiment/sitecontext_kla/src/sitecontext_kla/) | Model, data processing, training, and metric implementations |
| [`experiment/sitecontext_kla/scripts/`](experiment/sitecontext_kla/scripts/) | Dataset preparation, training, evaluation, and inference entry points |
| [`experiment/sitecontext_kla/hpc/`](experiment/sitecontext_kla/hpc/) | Slurm job definitions and execution notes |
| [`experiment/sitecontext_kla/tests/`](experiment/sitecontext_kla/tests/) | Automated tests |
| [`experiment/sitecontext_kla/review_data/`](experiment/sitecontext_kla/review_data/) | Benchmark protocols and audit outputs |
| [`baselines/`](baselines/) | Comparator source material and upstream provenance |
| [`artifacts/checkpoints/`](artifacts/checkpoints/) | SiteContext-Kla checkpoints and comparator checkpoint catalog |
| [`releases/sitecontext-kla-v1/`](releases/sitecontext-kla-v1/) | Site index, saved predictions, hashes, and release notes |
| [`archive/`](archive/) | Auxiliary provenance analysis and exploratory records |

## Inference

The [inference guide](experiment/sitecontext_kla/examples/README.md) provides
example FASTA and candidate-site CSV inputs, expected output, checkpoint
selection, and input validation rules. From `experiment/sitecontext_kla`, with
dependencies installed from `requirements.txt`, run:

```bash
python scripts/predict_sitecontext_kla.py \
  --proteins examples/proteins.fasta \
  --sites examples/sites.csv \
  --checkpoint ../../artifacts/checkpoints/sitecontext-kla/seed_42/model.pt \
  --snapshot /path/to/esm2_t30_150M_UR50D/snapshots/a695f6045e2e32885fa60af20c13cb35398ce30c \
  --output examples/predictions.csv \
  --device auto
```

The frozen ESM2-150M snapshot must be obtained separately from its original
provider at the pinned snapshot identifier. Candidate positions are one-based and must
be lysines with 25 canonical residues on each side; the script does not score
terminal sites lacking a complete window.

## Reproducibility resources

Five fitted SiteContext-Kla checkpoints, seed reports, the training environment,
and the [checkpoint catalog](artifacts/checkpoints/README.md) are in
`artifacts/`. The [versioned release](https://github.com/kaleabnega/SiteContext-Kla/releases/tag/v1.0.2)
also provides five-seed checkpoints for TransKla, AttentionKla, PCBert-Kla,
and adapted DeepKla. Adapted HybridKla checkpoints are catalogued but are
not publicly distributed. See the [Slurm documentation](experiment/sitecontext_kla/hpc/README.md)
for training and evaluation commands and the [release notes](releases/sitecontext-kla-v1/README.md)
for prediction-file formats and checksums.
