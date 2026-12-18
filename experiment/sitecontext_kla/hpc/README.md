# Slurm workflows

These jobs train or evaluate SiteContext-Kla and the documented comparator
models on the locked CLEAR-Lactyl partitions. Submit them from this directory
on the configured Slurm cluster. Job files use the `cvlab-a5000` partition,
verify required source checksums, and write generated results under the
ignored `../outputs/` working directory.

| Purpose | Job |
|---|---|
| Train SiteContext-Kla and selected controls for five seeds | `project_selected_site_followup_ablations_five_seeds.sbatch` |
| Evaluate the five fitted SiteContext-Kla checkpoints | `project_sitecontext_kla_five_seed_evaluation.sbatch` |
| Train the matched comparator set | `project_r2_comparators_five_seeds.sbatch` |
| Fit conventional ESM2-plus-window controls | `project_sitecontext_conventional.sbatch` |
| Profile model resources | `project_sitecontext_kla_resource_profile.sbatch` |
| Measure residual local-window similarity | `project_window_similarity.sbatch` |

Before submission, prepare the source files and locked manifest using the
[benchmark protocol](../review_data/clear_lactyl_v1/README.md), install the
[training environment](../../../artifacts/environment/README.md), and obtain
the pinned ESM2-150M snapshot. Read the selected job file for its required
environment variables, expected input hashes, GPU requirements, and output
location. Several jobs require `EXPECTED_COMMIT` to match the clean checkout
on the cluster; they will refuse to run against a different commit or missing
inputs. The five study seeds are 42, 123, 777, 2025, and 3407.

Fitted SiteContext-Kla weights and run reports are catalogued in
[`artifacts/checkpoints/`](../../../artifacts/checkpoints/README.md).
The [release files](../../../releases/sitecontext-kla-v1/README.md) contain
the site index, per-site scores, and verification hashes. Do not use held-out
labels for model selection.
