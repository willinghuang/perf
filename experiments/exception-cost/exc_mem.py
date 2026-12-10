#!/usr/bin/env python3
"""实测三：把异常对象留下来，内存要多少；对比留存字符串。"""
import json
import time


def rss_kb():
    for line in open("/proc/self/status"):
        if line.startswith("VmRSS:"):
            return int(line.split()[1])
    return -1


CTX = "x" * 1024  # 模拟请求上下文里一个 1 KB 的局部变量


def raise_with_ctx(depth):
    if depth == 0:
        local_ctx = CTX
        try:
            raise KeyError("missing-user-42")
        except KeyError as e:
            return e
    return raise_with_ctx(depth - 1)


def raise_plain(depth):
    if depth == 0:
        local_ctx = CTX
        try:
            raise KeyError("missing-user-42")
        except KeyError as e:
            return ("KeyError", str(e))
    return raise_plain(depth - 1)


def measure(fn, n, depth):
    import gc
    gc.collect()
    before = rss_kb()
    keep = [fn(depth) for _ in range(n)]
    after = rss_kb()
    gc.collect()
    held = rss_kb()
    per = (after - before) * 1024 / n
    held_per = (held - before) * 1024 / n
    # 触发一次以保证对象没被优化掉
    assert len(keep) == n
    return before, after, held, per, held_per


def main():
    N = 50000
    out = {"n": N, "depth": 8, "ctx_bytes": len(CTX)}
    b, a, h, per, hper = measure(raise_with_ctx, N, 8)
    out["keep_exception"] = {"rss_before_kb": b, "rss_after_kb": a, "rss_held_kb": h,
                             "bytes_per_item": round(per), "bytes_per_item_after_gc": round(hper)}
    print(f"保留异常对象：每项 {per:.0f} B（gc 后 {hper:.0f} B，总计 {(h-b)/1024:.1f} MB）")

    b2, a2, h2, per2, hper2 = measure(raise_plain, N, 8)
    out["keep_tuple"] = {"rss_before_kb": b2, "rss_after_kb": a2, "rss_held_kb": h2,
                         "bytes_per_item": round(per2), "bytes_per_item_after_gc": round(hper2)}
    print(f"保留元组：每项 {per2:.0f} B（gc 后 {hper2:.0f} B，总计 {(h2-b2)/1024:.1f} MB）")

    out["ratio"] = round(per / per2, 1) if per2 else None
    print(f"倍数 {out['ratio']}")

    json.dump(out, open("/home/user/.sdd/data/exc_mem_20261208.json", "w"),
              ensure_ascii=False, indent=1)


main()