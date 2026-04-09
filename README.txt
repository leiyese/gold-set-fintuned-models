Gold Set CLI Benchmark Harness

This repository contains:
- A curated 10-task Gold Set (tiers A/B/C) for coding model evaluation.
- A deterministic Python evaluation harness with hidden tests.
- Metric aggregation for correctness, robustness, efficiency/cost, and quality.
- Telemetry aggregation for post-deployment product-impact metrics.

Primary entrypoint:
  goldset run --manifest gold_set/manifest.json --submissions submissions/<file>.jsonl
