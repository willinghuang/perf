# Performance Truth Table — measured numbers with their conditions

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25080455.svg)](https://doi.org/10.5281/zenodo.25080455)

实测数据仓库：每个数字都带测量条件，可以照着命令重跑并反驳。

[![License: CC BY 4.0](https://img.shields.io/badge/License-CC%20BY%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)

Most performance numbers you find online come without conditions: "Redis does 100k ops/sec", "fsync costs 0.1 ms". Both are true and useless — on different hardware, with different payloads, the same benchmark gives numbers an order of magnitude apart.

This repo publishes measurements **together with the conditions that produced them**: machine spec, block size, concurrency, sampling rounds, and the raw result file. Everything here can be re-run.

站点：[chinasvip.com](https://chinasvip.com)

## What's inside

| File | What it is |
| --- | --- |
| `data/bench-table.csv` | 14 indicators × 5 machines in long format: one row per indicator and machine, with median, min, max, coefficient of variation, round count, stability and measurement condition |
| `data/bench.json` | Same dataset as JSON, machine-readable |
| `data/triage.json` | Symptom index: 23 symptoms across 9 domains ("P99 spikes but p50 is flat", "CPU 100% but throughput won't grow") with signals, decision branches and the article that measured each one |
| `data/gpu-ledger.json` | 21 GPUs: memory, bandwidth, FP16 dense TFLOPs, and the largest 4K-context model each can actually serve — official figures and derived figures kept separate |
| `data/gpu-specs.json` | The same 21 GPUs with per-field provenance: vendor source URL, source tier (`official` / `official-system` / `third-party`) and crawl date |
| `experiments/` | Raw measurement scripts and result files behind ten of the articles |

## Raw experiments

`experiments/` is not a cleaned-up reproduction — it is the code that actually ran, with the
paths, ports and concurrency values still hard-coded. Each subdirectory maps to one article,
and every conclusion in that article has a number file to point at. Databases, disk images and
hundreds of megabytes of raw logs are left out: they don't reproduce byte-for-byte on another
machine anyway.

See [experiments/README.md](experiments/README.md) for the directory-to-article map.

## The machines

`bench-table.csv` is a matrix, not a single-host table: the same 14 indicators are measured on
five machines, so one number can be read across CPU sizes and roles. `matrix.machines` in
`data/bench.json` is the machine-readable source of truth for every spec below.

| `机器` column | Role | Spec |
| --- | --- | --- |
| 2 vCPU 云主机 | production web node | 2 vCPU Xeon Gold 6148, 3.8 GiB RAM, Ubuntu 22.04, kernel 5.15.0-60, 60 GiB virtio disk |
| 4 vCPU 压测机 | load generator | 4 vCPU Xeon E5-2620 v3, 15 GiB RAM, Debian 12, kernel 6.1.0-58 |
| 4 vCPU 数据库机 | database node | 4 vCPU Xeon E5-2620 v3, 23 GiB RAM, Debian 12, kernel 6.1.0-58 |
| 12 vCPU 纯 CPU 实验机 | general experiment | 12 vCPU Xeon E5-2620 v3, 125 GiB RAM, Ubuntu 24.04, kernel 6.8.0-136 |
| 12 vCPU GPU 实验机 | GPU experiment | 12 vCPU Xeon E5-2620 v3, 125 GiB RAM, Tesla P40 24 GB, Ubuntu 24.04, kernel 6.8.0-155 |

Four of the five are guests on one host: a single 12-core / 24-thread Xeon E5-2620 v3. The two
12 vCPU guests together are allocated every thread the host has, which oversubscribes it. That
is why a single core on a 4 vCPU guest reads 33% higher than on a 12 vCPU guest — same silicon,
different allocation. Traffic between guests crosses the `vmbr0` bridge, a memory copy inside
the host rather than a physical NIC, so cross-machine latency here is a lower bound.

Each row keeps its condition in the `测量条件` column, and `稳定性` reports the coefficient of
variation over 5 rounds: `stable` ≤5%, `moderate` ≤15%, `volatile` above that. Indicators marked
`volatile` move too much between rounds to be compared across machines — read them as a range,
not a point.

## Why conditions matter — one example

Same 34,904 latency samples, two ways of computing the median:

- true median: **0.718 ms**
- median read from a 10 ms histogram bucket: **10 ms**

A 13.9× error, produced by the reporting layer, not the system. This is why every row here ships with its measurement method.

## Use it

```bash
# CSV, opens in any spreadsheet
curl -O https://chinasvip.com/bench/table.csv

# JSON, for scripts
curl https://chinasvip.com/api/bench.json

# symptom index, for building your own runbook
curl https://chinasvip.com/api/triage.json
```

The same data updates at the source. If this repo goes stale, the live pages are canonical:

- Bench truth table — https://chinasvip.com/bench/table
- Symptom index — https://chinasvip.com/troubleshoot
- GPU ledger — https://chinasvip.com/gpu
- All articles — https://chinasvip.com/articles

## License

Data and text: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — use it commercially, just attribute and link back. Code snippets in the articles are CC0.

If you cite a number, cite its condition too. That's the whole point of this repo.

## Contributing

Found a number that doesn't reproduce on your hardware? Open an issue with your machine spec and the command you ran. Disagreement with data is the most useful kind of feedback, and it has already changed several rows here.

## Freshness

`scripts/fetch.py` pulls the current datasets from the site; `.github/workflows/refresh.yml` runs it daily and commits only when something changed. The data here is never more than a day behind the source: