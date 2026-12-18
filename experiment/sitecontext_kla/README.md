# SiteContext-Kla implementation

This directory contains the model implementation, benchmark preparation,
comparator training, evaluation, and inference tools. The SiteContext-Kla
predictor is `MeanProteinContext` in
[`src/sitecontext_kla/positional_selected_followup_ablations.py`](src/sitecontext_kla/positional_selected_followup_ablations.py).

| Task | Entry point |
|---|---|
| Predict candidate sites | [`scripts/predict_sitecontext_kla.py`](scripts/predict_sitecontext_kla.py) and [`examples/README.md`](examples/README.md) |
| Prepare the CLEAR-Lactyl benchmark | `scripts/prepare_clear_lactyl.py`, `scripts/lock_clear_lactyl.py`, and [`review_data/clear_lactyl_v1/README.md`](review_data/clear_lactyl_v1/README.md) |
| Train SiteContext-Kla and local-path controls | `scripts/run_clear_selected_site_followup_ablations.py` |
| Evaluate the fitted model | `scripts/evaluate_sitecontext_kla.py` |
| Evaluate matched comparators | `scripts/evaluate_r2_five_seeds.py` and comparator-specific Slurm jobs |
| Test the implementation | `python -m unittest discover -s tests -v` |

Install `requirements.txt` in a suitable Python environment. The exact HPC
training environment is recorded in
[`artifacts/environment/sitecontext-training.freeze.txt`](../../artifacts/environment/sitecontext-training.freeze.txt).
The frozen `facebook/esm2_t30_150M_UR50D` snapshot has identifier
`a695f6045e2e32885fa60af20c13cb35398ce30c` and must be supplied
separately. Fitted weights and reports are described in the
[`checkpoint catalog`](../../artifacts/checkpoints/README.md).

The [CLEAR-Lactyl protocol](review_data/clear_lactyl_v1/README.md) and
[screened KlaDB protocol](review_data/clear_kladb_external_v1/README.md)
document the evaluation cohorts. Raw source data and generated working
outputs are not tracked in Git; the benchmark documentation gives source
checksums and reconstruction procedures. Prediction scores are not calibrated
probabilities, and sites without recorded lactylation are putative negatives.
