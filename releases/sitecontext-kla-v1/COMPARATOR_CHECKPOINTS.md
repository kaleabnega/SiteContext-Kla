# Comparator checkpoint release

The `v1.0.1` comparator release is currently a draft, not a public download.
The smaller TransKla, AttentionKla, PCBert-Kla, and adapted DeepKla archives
have been uploaded to the draft. The approximately 15 GB of HybridKla
archives remain on the HPC host pending approval for public transfer. Do not
claim comparator checkpoint availability until the complete release is
published.

The prepared archives cover five fitted runs of each held-out comparator. The seeds are 42,
123, 777, 2025, and 3407. These files correspond to the adapted methods and
training protocols in this repository; they are not the authors' original
published checkpoints. They are not combined across seeds. HybridKla uses a
within-seed ensemble of five folds for each of eight branches plus one fitted
meta-model.

| Method | Release assets | Contents |
|---|---|---|
| TransKla | `transkla-five-seeds.tar.zst` | Five refit checkpoints and reports |
| AttentionKla | `attentionkla-five-seeds.tar.zst` | Five adapters, tokenizer files, and reports |
| DeepKla (adapted) | `deepkla-five-seeds.tar.zst` | Five fitted checkpoints |
| PCBert-Kla | `pcbert-kla-seed-<seed>.tar.zst` | One checkpoint and its fitted feature scaler per seed |
| HybridKla (adapted) | `hybridkla-seed-<seed>-esm2-fold-<fold>.tar.zst` and `hybridkla-seed-<seed>-other-branches.tar.zst` | Five ESM2 branch folds, 35 other branch folds, and one meta-model per seed |

Once published, download the assets of interest and `COMPARATOR_SHA256SUMS`
from the release. Verify them before extracting:

```sh
sha256sum -c COMPARATOR_SHA256SUMS
```

The checksum command expects all listed assets in the same directory; when
downloading only a subset, select the corresponding checksum lines. To restore
the small-model archives under `artifacts/checkpoints/`:

```sh
tar -C artifacts/checkpoints -I zstd -xf transkla-five-seeds.tar.zst
```

Each PCBert-Kla archive likewise extracts under `artifacts/checkpoints/`.
For a HybridKla seed, create `artifacts/checkpoints/hybridkla/seed_<seed>/results/`
and extract its six archives there. Their internal path is `checkpoints/`.
All six assets are required to reconstruct a complete 41-file ensemble.
Do not treat one HybridKla fold or branch as a full predictor.

The [checkpoint catalog](../../artifacts/checkpoints/README.md) maps these
files to training runs. The training scripts and environment specification
are in `experiment/pcbert_kla_clean/`. External pretrained backbones are
distributed by their original providers; the release does not republish them.
The SiteContext-Kla model itself is in the tagged source archive under
`artifacts/checkpoints/sitecontext-kla/`.
