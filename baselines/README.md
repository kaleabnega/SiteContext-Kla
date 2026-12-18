# Comparator source material

This directory keeps third-party benchmark material separate from the
SiteContext-Kla implementation. `PCBert-Kla-original/` contains the reference
notebook, feature specification, and published split files used for
source-level comparison and the benchmark-integrity audit. `UPSTREAM_MODELS.md`
records upstream DeepKla and
Auto-Kla sources and the implementation boundaries of local comparators.

Matched CLEAR-Lactyl comparator implementations and evaluation entry points
are maintained under [`experiment/sitecontext_kla/`](../experiment/sitecontext_kla/).
Scores reported for those methods come from their fitted models on the
documented partitions, not from the source notebooks or published values on
different datasets. Downloaded upstream repositories belong in the ignored
`upstream_sources/` working directory.
