#!/usr/bin/env python3
"""实测：热路径里用异常做分支的钱花在哪。2 vCPU / 4 GiB / cp3.12.11。"""
import json
import statistics
import time

D = {f"k{i}": i for i in range(256)}
HIT = [f"k{i}" for i in range(256)]


def seq(miss_ratio, n=1024):
    """构造长度为 n 的键序列，其中 miss_ratio 比例的键不在字典里。"""
    m = int(round(n * miss_ratio))
    m = max(0, min(n, m))
    out = []
    for i in range(n):
        if i < m:
            out.append(f"missing{i}")
        else:
            out.append(HIT[i % 256])
    return out


def lookup_guard(key):
    return D.get(key)


def lookup_try(key):
    try:
        return D[key]
    except KeyError:
        return None


def bench(fn, n, reps=5):
    fn(min(n, 20000))  # warmup
    ts = []
    for _ in range(reps):
        t0 = time.perf_counter_ns()
        fn(n)
        t1 = time.perf_counter_ns()
        ts.append((t1 - t0) / n)
    return statistics.median(ts)


def make_loop(f, keys):
    k = keys

    def run(n):
        x = None
        for i in range(n):
            x = f(k[i & 1023])
        return x

    return run


def raise_only(n):
    for _ in range(n):
        try:
            raise KeyError("x")
        except KeyError:
            pass


def main():
    N = 400_000
    cases = {}
    for ratio in (0.0, 0.10, 0.50, 1.0):
        keys = seq(ratio)
        cases[f"guard_{int(ratio*100)}"] = bench(make_loop(lookup_guard, keys), N)
        cases[f"try_{int(ratio*100)}"] = bench(make_loop(lookup_try, keys), N)
    cases["raise_bare"] = bench(raise_only, 200_000)

    keys10 = seq(0.10)
    cases["guard_10_nofunc"] = bench(
        lambda n: [D.get(keys10[i & 1023]) for i in range(n)], 300_000
    )

    out = {"machine": "2 vCPU / 4 GiB / kernel 6.6.95 / CPython 3.12.11",
           "n_per_case": N, "reps": 5, "unit": "ns_per_call",
           "cases": {k: round(v, 2) for k, v in cases.items()}}
    json.dump(out, open("/home/user/.sdd/data/exc_bench_20261208.json", "w"),
              ensure_ascii=False, indent=1)
    for k, v in out["cases"].items():
        print(f"{k:18s} {v:10.2f} ns")
    # 派生数字
    extra10 = cases["try_10"] - cases["guard_10"]
    per_throw = (cases["try_100"] - cases["guard_100"])
    print(f"\n10% 缺失时 try/except 比 .get 每次多花 {extra10:.1f} ns")
    print(f"单次抛+捕获净成本 ≈ {per_throw:.1f} ns（={per_throw/1000:.2f} µs）")
    print(f"0% 缺失时两者差 {cases['try_0']-cases['guard_0']:.1f} ns")
    print(f"纯 raise/catch 循环 {cases['raise_bare']:.1f} ns")


main()