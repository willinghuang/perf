import json, time, tracemalloc
from collections import deque

RATE = 100.0          # 每秒放行上限
CAP  = 10             # 令牌桶桶容量（常见配置：只留 10 个突发额度）

class Fixed:
    def __init__(self, rate, period=1.0):
        self.rate, self.period = rate, period
        self.win, self.n = None, 0
    def allow(self, t):
        w = int(t // self.period)
        if w != self.win:
            self.win, self.n = w, 0
        if self.n < self.rate:
            self.n += 1
            return True
        return False

class Token:
    def __init__(self, rate, cap):
        self.rate, self.cap = rate, cap
        self.tokens, self.last = float(cap), None
    def allow(self, t):
        if self.last is None:
            self.last = t
        self.tokens = min(self.cap, self.tokens + (t - self.last) * self.rate)
        self.last = t
        if self.tokens >= 1.0:
            self.tokens -= 1.0
            return True
        return False

class Sliding:
    def __init__(self, rate, period=1.0):
        self.rate, self.period = rate, period
        self.log = deque()
    def allow(self, t):
        while self.log and self.log[0] <= t - self.period:
            self.log.popleft()
        if len(self.log) < self.rate:
            self.log.append(t)
            return True
        return False

# 到达轨迹：0.90~1.00s 与 1.00~1.10s 各 100 个请求（正好跨固定窗口边界），
# 1.10~3.00s 再均匀来 150 个，模拟突发后的常态流量
def trace():
    ts = []
    for i in range(100): ts.append(0.90 + 0.10 * i / 100.0)
    for i in range(100): ts.append(1.00 + 0.10 * i / 100.0)
    for i in range(150): ts.append(1.10 + 1.90 * i / 150.0)
    return sorted(ts)

def worst_1s(adm):
    j, best, n = 0, 0, len(adm)
    for i in range(n):
        while adm[j] < adm[i] - 1.0:
            j += 1
        best = max(best, i - j + 1)
    return best

def run(name, lim, ts=None):
    ts = ts or trace()
    adm = []
    for t in ts:
        if lim.allow(t):
            adm.append(t)
    # 100ms 分桶
    buckets = {}
    for t in adm:
        b = int(t * 10) / 10.0
        buckets[round(b, 1)] = buckets.get(round(b, 1), 0) + 1
    return {"name": name, "total": len(ts), "admitted": len(adm),
            "worst1s": worst_1s(adm), "series": [adm],
            "buckets": [[k, buckets[k]] for k in sorted(buckets)]}

def cpu_cost(cls):
    """真实计时：连做 20 万次判定，折算单次 µs（用固定假时钟避免 sleep 干扰）"""
    lim = cls()
    for i in range(1000): lim.allow(i / 10000.0)
    t0 = time.perf_counter()
    n = 200000
    for i in range(n): lim.allow(1.0 + i / 10000.0)
    dt = time.perf_counter() - t0
    return dt / n * 1e6

def mem_cost(cls):
    lim = cls()
    for i in range(1000): lim.allow(i / 10000.0)   # 灌满到 RATE 条
    tracemalloc.start()
    lim2 = cls()
    for i in range(1000): lim2.allow(i / 10000.0)
    cur, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return peak / 1024.0

res = []
build = {"fixed": lambda: Fixed(RATE), "token": lambda: Token(RATE, CAP),
         "sliding": lambda: Sliding(RATE)}
for nm in ("fixed", "token", "sliding"):
    cls = build[nm]
    r = run(nm, cls())
    r["cpu_us"] = cpu_cost(cls)
    r["mem_kb"] = mem_cost(cls)
    res.append(r)
    print("%-8s 放行 %3d/%3d  任意1秒最大 %3d  判定 %.2f µs  内存 %.1f KB"
          % (nm, r["admitted"], r["total"], r["worst1s"], r["cpu_us"], r["mem_kb"]))

# 稳态对照：每秒 200 个到达持续 5 秒，看三者是否都收敛到 100/s
def steady():
    return [i * 1.0 / 200.0 for i in range(1000)]
build2 = {"fixed": lambda: Fixed(RATE), "token": lambda: Token(RATE, CAP), "sliding": lambda: Sliding(RATE)}
steady_rows = []
for nm in ("fixed", "token", "sliding"):
    st = run(nm, build2[nm](), steady())
    steady_rows.append({"name": nm, "total": st["total"], "admitted": st["admitted"], "worst1s": st["worst1s"]})
    print("稳态 %-8s 放行 %d/%d  任意1秒最大 %d" % (nm, st["admitted"], st["total"], st["worst1s"]))

json.dump({"rate": RATE, "cap": CAP, "rows": res, "steady": steady_rows}, open("/home/user/.sdd/data/ratelimit/sim.json", "w"), ensure_ascii=False, indent=1)
