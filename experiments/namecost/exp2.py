import time, json, statistics, dis, sys, io

GLOBAL_K = 3
L = [1, 2, 3, 4]
def inc(x): return x + 1
class Obj:
    def m(self, x): return x + 1
OBJ = Obj()

def base(N):
    s = 0
    t = time.perf_counter_ns()
    for i in range(N): s += i
    return time.perf_counter_ns() - t, s

def v_localvar(N):
    k = 3; s = 0
    t = time.perf_counter_ns()
    for i in range(N): s += k
    return time.perf_counter_ns() - t, s

def v_globalvar(N):
    s = 0
    t = time.perf_counter_ns()
    for i in range(N): s += GLOBAL_K
    return time.perf_counter_ns() - t, s

def v_dict(N):
    d = {"k": 3}; s = 0
    t = time.perf_counter_ns()
    for i in range(N): s += d["k"]
    return time.perf_counter_ns() - t, s

def v_dictget(N):
    d = {"k": 3}; g = d.get; s = 0
    t = time.perf_counter_ns()
    for i in range(N): s += g("k")
    return time.perf_counter_ns() - t, s

def v_gcall(N):
    s = 0
    t = time.perf_counter_ns()
    for i in range(N): s += inc(i)
    return time.perf_counter_ns() - t, s

def v_lcall(N):
    f = inc; s = 0
    t = time.perf_counter_ns()
    for i in range(N): s += f(i)
    return time.perf_counter_ns() - t, s

def v_dcall(N, _f=inc):
    s = 0
    t = time.perf_counter_ns()
    for i in range(N): s += _f(i)
    return time.perf_counter_ns() - t, s

def v_attrcall(N):
    s = 0
    t = time.perf_counter_ns()
    for i in range(N): s += OBJ.m(i)
    return time.perf_counter_ns() - t, s

def v_attrcached(N):
    m = OBJ.m; s = 0
    t = time.perf_counter_ns()
    for i in range(N): s += m(i)
    return time.perf_counter_ns() - t, s

def v_builtin(N):
    s = 0
    t = time.perf_counter_ns()
    for i in range(N): s += len(L)
    return time.perf_counter_ns() - t, s

def v_builtin_alias(N, _len=len):
    s = 0
    t = time.perf_counter_ns()
    for i in range(N): s += _len(L)
    return time.perf_counter_ns() - t, s

VARIANTS = [("空循环基线", base), ("局部变量", v_localvar), ("全局变量", v_globalvar),
            ("字典 d[k]", v_dict), ("字典 d.get 别名", v_dictget),
            ("全局函数调用", v_gcall), ("局部别名调用", v_lcall), ("默认参数调用", v_dcall),
            ("实例方法调用", v_attrcall), ("先取方法再调用", v_attrcached),
            ("内建 len 直读", v_builtin), ("内建 len 别名", v_builtin_alias)]

def run(fn, N, reps=5):
    fn(N // 20)
    xs = []
    for _ in range(reps):
        dt, s = fn(N)
        xs.append(dt / N)
    return statistics.median(xs), xs

N = 2_000_000
out = {"N": N, "rows": []}
for name, fn in VARIANTS:
    med, xs = run(fn, N)
    out["rows"].append({"name": name, "ns": round(med, 2), "all": [round(x, 2) for x in xs]})

scale = {}
for name, fn in [("空循环基线", base), ("全局函数调用", v_gcall), ("局部别名调用", v_lcall), ("实例方法调用", v_attrcall)]:
    scale[name] = {}
    for n in (100_000, 500_000, 1_000_000, 4_000_000):
        med, _ = run(fn, n, reps=5)
        scale[name][str(n)] = round(med, 2)
out["scale"] = scale

def dump(fn):
    f = io.StringIO(); old = sys.stdout; sys.stdout = f
    try: dis.dis(fn, adaptive=True, show_caches=False)
    finally: sys.stdout = old
    return f.getvalue()
for _, fn in VARIANTS: fn(20000)
out["dis"] = {n: dump(f) for n, f in [("gcall", v_gcall), ("lcall", v_lcall), ("attrcall", v_attrcall), ("builtin", v_builtin), ("base", base)]}
json.dump(out, open("r2.json", "w"), ensure_ascii=False, indent=1)
b = out["rows"][0]["ns"]
for r in out["rows"]:
    print(f"{r['name']:18s} {r['ns']:7.2f} ns  净 {r['ns']-b:6.2f}")
print("---scale---")
for k, v in scale.items(): print(k, v)
