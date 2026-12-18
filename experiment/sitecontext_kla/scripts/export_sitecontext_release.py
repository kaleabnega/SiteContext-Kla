"""Export verified, label-free site indices and prediction scores for a release."""

import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
from statistics import mean


SEEDS = (42, 123, 777, 2025, 3407)
LOCK_SHA256 = "7bf570becb2fc2dcf3878d20d7bb8ed276dd7ddc8658c23b664a0a39b8388d00"
MANIFEST_SHA256 = "f3fbb6dddf346fd0086d693f783ec476ec802eb56586ed3225a2eda82f72551b"
KLADB_FULL_SHA256 = "ea354cdf8d48a562dd5dfb7dc43237025ad7d60cf1c2bf5f4a6f7e6ebb078b71"
KLADB_1TO5_SHA256 = "befc840e0ad1d5c25a8c0ba05da0455d678c95778a35c32a6066b24da194e698"
COMPARATOR_FILES = {
    "TransKla": "transkla_seed_{seed}.csv",
    "AttentionKla": "attentionkla_seed_{seed}.csv",
    "PCBert-Kla": "comparators_seed_{seed}/pcbert_kla_predictions.csv",
    "DeepKla (adapted)": "comparators_seed_{seed}/deepkla_aligned_predictions.csv",
    "HybridKla (adapted)": "comparators_seed_{seed}/hybridkla_aligned_predictions.csv",
}
EXPECTED_AUPRC = {
    "SiteContext-Kla": 0.8943,
    "TransKla": 0.8592,
    "AttentionKla": 0.8057,
    "PCBert-Kla": 0.8178,
    "DeepKla (adapted)": 0.8174,
    "HybridKla (adapted)": 0.8467,
}


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def read_manifest(path):
    if sha256(path) != MANIFEST_SHA256:
        raise ValueError("CLEAR-Lactyl manifest does not match the locked version")
    sites = {}
    with path.open(newline="") as stream:
        for row in csv.DictReader(stream):
            key = row["accession"], int(row["position_1based"])
            if key in sites:
                raise ValueError(f"duplicate manifest site: {key}")
            if row["label"] not in ("0", "1"):
                raise ValueError(f"invalid label: {key}")
            sites[key] = row
    expected = {"train": 20599, "validation": 2944, "internal_test": 5888}
    actual = {name: sum(row["partition"] == name for row in sites.values()) for name in expected}
    if actual != expected or len(sites) != sum(expected.values()):
        raise ValueError(f"unexpected CLEAR-Lactyl partition counts: {actual}")
    return sites


def read_cohort(path, expected_count):
    sites = {}
    with path.open(newline="") as stream:
        for row in csv.DictReader(stream):
            key = row["accession"], int(row["position_1based"])
            if key in sites or row["label"] not in ("0", "1"):
                raise ValueError(f"duplicate site or invalid label in {path}: {key}")
            sites[key] = row
    if len(sites) != expected_count:
        raise ValueError(f"unexpected cohort size in {path}: {len(sites)}")
    return sites


def read_predictions(path, expected_sites):
    scores = {}
    with path.open(newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != ["accession", "position_1based", "label", "score"]:
            raise ValueError(f"unexpected prediction columns in {path}")
        for row in reader:
            key = row["accession"], int(row["position_1based"])
            if key in scores or key not in expected_sites:
                raise ValueError(f"duplicate or unknown site in {path}: {key}")
            if row["label"] != expected_sites[key]["label"]:
                raise ValueError(f"label mismatch in {path}: {key}")
            score = float(row["score"])
            if not math.isfinite(score) or not 0 <= score <= 1:
                raise ValueError(f"invalid score in {path}: {key}")
            scores[key] = score
    if scores.keys() != expected_sites.keys():
        raise ValueError(f"missing sites in {path}: {len(expected_sites) - len(scores)}")
    return scores


def average_precision(scores, labels):
    ranked = sorted(zip(scores, labels), key=lambda pair: pair[0], reverse=True)
    positives = sum(labels)
    if positives == 0:
        raise ValueError("AUPRC requires positive labels")
    true_positive = 0
    seen = 0
    ap = 0.0
    previous_positive = 0
    for index, (score, label) in enumerate(ranked):
        seen += 1
        true_positive += label
        if index + 1 == len(ranked) or ranked[index + 1][0] != score:
            ap += (true_positive - previous_positive) / positives * (true_positive / seen)
            previous_positive = true_positive
    return ap


def write_csv(path, header, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def export_predictions(path, files, sites, check_auprc=None):
    rows = []
    auprc = {}
    ordered_keys = sorted(sites)
    labels = [int(sites[key]["label"]) for key in ordered_keys]
    for model, seed, source in files:
        scores = read_predictions(source, sites)
        rows.extend((model, seed, key[0], key[1], format(scores[key], ".17g")) for key in ordered_keys)
        auprc.setdefault(model, []).append(average_precision([scores[key] for key in ordered_keys], labels))
    if check_auprc:
        for model, target in check_auprc.items():
            observed = mean(auprc[model])
            if abs(observed - target) > 0.0001:
                raise ValueError(f"{model} AUPRC {observed:.6f} differs from manuscript {target:.4f}")
    write_csv(path, ["model", "seed", "accession", "position_1based", "score"], rows)
    return {model: round(mean(values), 8) for model, values in auprc.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--locked-manifest", type=Path, required=True)
    parser.add_argument("--split-audit", type=Path, required=True)
    parser.add_argument("--comparison-evaluation", type=Path, required=True)
    parser.add_argument("--sitecontext-evaluation", type=Path, required=True)
    parser.add_argument("--sitecontext-checkpoints", type=Path, required=True)
    parser.add_argument("--kladb-full", type=Path, required=True)
    parser.add_argument("--kladb-1to5", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()

    if sha256(args.split_audit) != LOCK_SHA256:
        raise ValueError("CLEAR-Lactyl split audit does not match the locked version")
    if sha256(args.kladb_full) != KLADB_FULL_SHA256 or sha256(args.kladb_1to5) != KLADB_1TO5_SHA256:
        raise ValueError("KlaDB cohort file does not match the screened version")
    manifest = read_manifest(args.locked_manifest)
    validation = {key: row for key, row in manifest.items() if row["partition"] == "validation"}
    heldout = {key: row for key, row in manifest.items() if row["partition"] == "internal_test"}
    kladb_full = read_cohort(args.kladb_full, 2990)
    kladb_1to5 = read_cohort(args.kladb_1to5, 1464)
    if not kladb_1to5.keys() <= kladb_full.keys():
        raise ValueError("KlaDB 1:5 sites are not a subset of the full cohort")
    if any(row["label"] != kladb_full[key]["label"] for key, row in kladb_1to5.items()):
        raise ValueError("KlaDB cohort labels differ for shared sites")

    out = args.output_dir
    write_csv(
        out / "clear_lactyl_site_index.csv",
        ["accession", "position_1based", "homology_group", "partition"],
        ((key[0], key[1], manifest[key]["homology_group"], manifest[key]["partition"])
         for key in sorted(manifest)),
    )

    selected_files = [
        ("SiteContext-Kla", seed, args.sitecontext_evaluation / "clear_heldout" / f"sitecontext_kla_seed_{seed}.csv")
        for seed in SEEDS
    ]
    comparison_files = [
        (model, seed, args.comparison_evaluation / "heldout" / template.format(seed=seed))
        for model, template in COMPARATOR_FILES.items() for seed in SEEDS
    ]
    ap = export_predictions(
        out / "predictions" / "clear_heldout.csv",
        selected_files + comparison_files, heldout, EXPECTED_AUPRC,
    )
    validation_files = [
        ("SiteContext-Kla", seed, args.sitecontext_checkpoints / f"seed_{seed}" / "validation_predictions.csv")
        for seed in SEEDS
    ]
    ap["SiteContext-Kla validation"] = export_predictions(
        out / "predictions" / "clear_validation.csv", validation_files, validation,
        {"SiteContext-Kla": 0.9047},
    )["SiteContext-Kla"]
    for cohort_name, sites in (("kladb_full", kladb_full), ("kladb_1to5", kladb_1to5)):
        cohort_files = [
            ("SiteContext-Kla", seed, args.sitecontext_evaluation / cohort_name / f"sitecontext_kla_seed_{seed}.csv")
            for seed in SEEDS
        ]
        ap[f"SiteContext-Kla {cohort_name}"] = export_predictions(
            out / "predictions" / f"{cohort_name}.csv", cohort_files, sites,
            {"SiteContext-Kla": 0.1818 if cohort_name == "kladb_full" else 0.3156},
        )["SiteContext-Kla"]

    release_files = [out / "clear_lactyl_site_index.csv", *sorted((out / "predictions").glob("*.csv"))]
    report = {
        "locked_manifest_sha256": MANIFEST_SHA256,
        "split_audit_sha256": LOCK_SHA256,
        "kladb_full_sha256": KLADB_FULL_SHA256,
        "kladb_1to5_sha256": KLADB_1TO5_SHA256,
        "seeds": SEEDS,
        "cohort_sizes": {"train": 20599, "validation": 2944, "clear_heldout": 5888,
                         "kladb_full": 2990, "kladb_1to5": 1464},
        "mean_auprc_verified": ap,
        "files": {str(path.relative_to(out)): {"sha256": sha256(path), "bytes": path.stat().st_size}
                  for path in release_files},
    }
    (out / "verification.json").write_text(json.dumps(report, indent=2) + "\n")
    for file, details in report["files"].items():
        print(f"{file}: {details['sha256']}")
    print("verified AUPRC:", json.dumps(ap, sort_keys=True))


if __name__ == "__main__":
    main()
