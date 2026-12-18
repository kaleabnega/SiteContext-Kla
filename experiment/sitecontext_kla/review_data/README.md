# Benchmark records

This directory contains protocols and tracked audit outputs for the study
datasets. The principal analysis uses the accession-verified CLEAR-Lactyl
benchmark with protein- and qualifying homology-group-disjoint partitions.

| Location | Purpose |
|---|---|
| [`clear_lactyl_v1/`](clear_lactyl_v1/) | Source checksums, quality control, grouping, split construction, and local-window similarity |
| [`clear_kladb_external_v1/`](clear_kladb_external_v1/) | Construction and checks for screened KlaDB sensitivity cohorts |
| Other study-specific directories | Supporting comparator and source-provenance analyses |

Raw downloaded datasets and reconstructed labeled manifests are not tracked
in Git. Follow the two cohort protocols for source acquisition, expected
hashes, and regeneration. The release's
[label-free site index](../../../releases/sitecontext-kla-v1/README.md) and
per-site predictions provide a stable reference for the reported evaluations.
