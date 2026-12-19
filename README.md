# Performance Truth Table — measured numbers with their conditions

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25080454.svg)](https://doi.org/10.5281/zenodo.25080454)

实测数据仓库：每个数字都带测量条件，可以照着命令重跑并反驳。

引用：概念 DOI `10.5281/zenodo.25080454` 永远指向最新版本；要钉住某次快照就用那一版的版本 DOI（v1.1.3 是 `10.5281/zenodo.25418620`）。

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
| `data/gpu-specs.json` | 24 GPUs with per-field provenance: vendor source URL, source tier (`official` / `official-system` / `third-party`), `missing` for fields the vendor never published, and `site_note` where a vendor page has gone offline. Merged from `https://chinasvip.com/api/gpu-specs.json` by `scripts/fetch.py`, so hand-kept fields (`arch`, `process`, `ecc`…) survive the refresh |
| `experiments/` | Raw measurement scripts and result files behind ten of the articles |
| `tools/` | Three runnable tools: the matrix collector, a cross-machine comparison, and a GPU VRAM/decode estimator that reads `data/gpu-specs.json` instead of copying its numbers |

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

## Tools

数据能读，也能算。三个脚本都只用标准库，clone 下来直接跑：

```bash
# 同一指标跨机器对比，延迟类指标自动按"越小越好"排；>15% 变异的行单独拎出来
python3 tools/matrix_report.py --metric 双核扩展比
python3 tools/matrix_report.py --cv-limit 15

# 显存够不够、解码卡在带宽还是算力：参数直接读 data/gpu-specs.json，不另存一份
python3 tools/gpu_vram_calc.py --card l4 --model "Llama-3-8B" --precision int4 --ctx 4096 --batch 8

# 在自己的机器上重跑同一套基线，产出可以与 bench-table.csv 对表的 JSON
python3 tools/bench.py all https://your.site/
```

`gpu_vram_calc.py` 的真实输出（不是示例）：

```
L4 x Llama-3-8B（int4, ctx=4096, batch=8, tp=1）
  权重 4.0 GB + KV 4.29 GB，含 8% 预留共需 8.61 GB
  可用 24.0 GB -> 装得下
  带宽上限 289.3 tok/s，算力上限 3025.0 tok/s（FP16 算力取自 gpu-specs），可达 289.3 tok/s（卡在带宽）
  KV 口径：数据文件给定
```

同一组输入换到 Tesla P40：可达 **4.6 tok/s**，瓶颈从带宽转到算力——P40 的 FP16 被削减到 FP32 的 1/64。

这个 0.183 TFLOPS 要说明来源：NVIDIA 的 P40 datasheet 规格表只有 FP32 12 TFLOPS、INT8 47 TOPS、24GB、346 GB/s、250W，没有 FP16 行；0.183 是 12 TFLOPS × 1/64 的推导值。`data/gpu-specs.json` 里它挂在 `derived_fields` 下、`missing` 写明「官方未列，按官方字段推导」，工具输出会写成 `FP16 算力取自 gpu-specs·推导值`——推导可以复算，但不该冒充厂商公布的数字。

工具改的是可复现性，不是结论：**结论仍然只有数据能改**。三个脚本里没有硬编码的机器参数，卡规格缺字段时会回落到 `gpu-ledger.json` 并在输出里注明来源。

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