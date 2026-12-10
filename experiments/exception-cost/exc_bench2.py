#!/usr/bin/env python3
"""实测二：异常成本随调用栈深度的变化，以及 except 里记 traceback 的价格。"""
import json
import statistics
import sys
import time
import traceback

D = {f"k{i}": i for i in range(256)}
HIT = [f"k{i}" for i in range(256)]
MISS = [f"missing{i}" for i in range(1024)]


def rec_hit(d, key):
    if d == 0:
        return D[key]
    return rec_hit(d - 1, key)


def rec_miss(d, key):
    if d == 0:
        try:
            return D[key]
        except KeyError:
            return None
    return rec_miss(d - 1, key)


def bench(fn, n, reps=5):
    fn(min(n, 2000))
    ts = []
    for _ in range(reps):
        t0 = time.perf_counter_ns()
        fn(n)
        t1 = time.perf_counter_ns()
        ts.append((t1 - t0) / n)
    return statistics.median(ts)


def fmt_exc(n):
    for i in range(n):
        try:
            raise KeyError(MISS[i & 1023])
        except KeyError:
            traceback.format_exc()


def fmt_only(n):
    # 只构造异常字符串，不做栈回溯格式化
    for i in range(n):
        try:
            raise KeyError(MISS[i & 1023])
        except KeyError as e:
            str(e)


def plain_loop(n):
    x = 0
    for i in range(n):
        x += D[HIT[i & 255]]
    return x


def main():
    depths = [1, 2, 4, 8, 16, 32, 64]
    rows = []
    for d in depths:
        n = 60000 if d <= 8 else 12000
        hit = bench(lambda n, d=d: [rec_hit(d, HIT[i & 255]) for i in range(n)], n)
        miss = bench(lambda n, d=d: [rec_miss(d, MISS[i & 1023]) for i in range(n)], n)
        rows.append({"depth": d, "hit_ns": round(hit, 2), "miss_ns": round(miss, 2),
                     "extra_ns": round(miss - hit, 2)})
        print(f"depth {d:3d}  hit {hit:8.1f}  miss {miss:8.1f}  extra {miss-hit:8.1f} ns", flush=True)

    fe = bench(fmt_exc, 20000)
    fo = bench(fmt_only, 10000)
    base = bench(plain_loop, 400000)
    print(f"\ntraceback.format_exc() 每次 {fe:.0f} ns = {fe/1000:.1f} µs")
    print(f"只取 str(e) / 构造异常对象 {fo:.0f} ns = {fo/1000:.1f} µs")
    print(f"普通字典命中循环 {base:.1f} ns")

    json.dump({"machine": "2 vCPU / 4 GiB / kernel 6.6.95 / CPython 3.12.11",
               "depth_table": rows,
               "format_exc_ns": round(fe, 2),
               "str_exc_ns": round(fo, 2),
               "baseline_loop_ns": round(base, 2)},
              open("/home/user/.sdd/data/exc_bench2_20261208.json", "w"),
              ensure_ascii=False, indent=1)


main()