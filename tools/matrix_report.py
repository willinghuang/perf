#!/usr/bin/env python3
"""把 bench_matrix CSV 读成可对比的表：同一指标跨机器比值 + 稳定性分级。

数据来源是仓库里的 data/bench-table.csv（与 chinasvip.com/bench/table 同一份，
站点页面和 CSV 由同一批采集结果生成，scripts/fetch.py 每天拉一次）。

用法：
  python3 tools/matrix_report.py                      # 全部指标
  python3 tools/matrix_report.py --metric 单核整数循环   # 单看一个指标
  python3 tools/matrix_report.py --cv-limit 5          # 只看 CV > 5% 的（不稳）行
"""
from __future__ import annotations

import argparse
import csv
import pathlib
import sys

CSV = pathlib.Path(__file__).resolve().parent.parent / "data" / "bench-table.csv"


def rows(path: pathlib.Path) -> list[dict]:
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def fnum(v: str) -> float | None:
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default=str(CSV))
    ap.add_argument("--metric", help="指标名，如 单核整数循环")
    ap.add_argument("--cv-limit", type=float, help="只列出 CV 大于该值的行")
    a = ap.parse_args()

    data = rows(pathlib.Path(a.csv))
    if a.metric:
        data = [r for r in data if r["指标"] == a.metric]
    if a.cv_limit is not None:
        data = [r for r in data if (fnum(r["变异系数%"]) or 0) > a.cv_limit]
    if not data:
        print("没有匹配的行", file=sys.stderr)
        return 1

    groups: dict[str, list[dict]] = {}
    for r in data:
        groups.setdefault(r["指标"], []).append(r)

    for metric, rs in groups.items():
        unit = rs[0]["单位"]
        # 延迟类指标越小越好：µs / ms 按升序排，比值也反过来算，否则会把最慢的排第一。
        lower_better = unit in {"µs", "ms"}
        vals = [(r["机器"], fnum(r["中位"]), r) for r in rs if fnum(r["中位"]) is not None]
        vals.sort(key=lambda t: (t[1] is None, (t[1] or 0) if lower_better else -(t[1] or 0)))
        best = vals[0][1] if vals else None
        head = "相对最优（越小越好）" if lower_better else "相对最快"
        print(f"\n### {metric}（{unit}）")
        print(f"| 机器 | 角色 | 中位 | 最小 | 最大 | 变异系数 | {head} | 稳定性 |")
        print("|---|---|---|---|---|---|---|---|")
        for name, med, r in vals:
            ratio = "-" if not best else (
                f"{med / best:.2f}x" if lower_better else f"{med / best:.2f}x")
            cv = f"{r['变异系数%']}%" if r["变异系数%"] else "单次采集"
            print(f"| {name} | {r['角色']} | {med} | {r['最小']} | {r['最大']} | "
                  f"{cv} | {ratio} | {r['稳定性']} |")
        if len(vals) > 1 and vals[-1][1]:
            a, b = vals[0][1], vals[-1][1]
            spread = (b / a) if lower_better else (a / b)
            print(f"最优与最差相差 {spread:.2f} 倍。跨机比单核没有意义，理由见 README 的 The machines 一节。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
