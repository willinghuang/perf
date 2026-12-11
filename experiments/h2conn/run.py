#!/opt/python3.12/bin/python3
"""h2 单连接多路复用 vs h1 多连接的每请求服务端 CPU 成本
服务端 nginx 1.18.0 绑 0 核，客户端 curl 绑 1 核，每例 N 次请求，5 次取中位。
服务端 CPU 由 worker /proc/<pid>/stat 的 utime+stime 差分得到（10 ms 刻度）。
"""
import json, os, subprocess, sys, time

HTML = "/tmp/h2srv/html"
MASTER = int(open("/tmp/h2srv/nginx.pid").read().strip())
N = 20000
N256 = 3000
REPS = 5


def workers(pid):
    out = []
    for d in os.listdir("/proc"):
        if not d.isdigit():
            continue
        try:
            st = open("/proc/%s/stat" % d).read().split()
            if int(st[3]) == pid and st[2] != "Z":
                out.append(int(d))
        except Exception:
            pass
    return out


def cpu_ticks(pids):
    tot = 0
    for p in pids:
        try:
            st = open("/proc/%d/stat" % p).read().split()
            tot += int(st[13]) + int(st[14])
        except Exception:
            pass
    return tot


def args_for(case, size):
    global N
    N = N256 if size == "256k" else 20000
    path = "a4k.bin" if size == "4k" else "a256k.bin"
    if case.startswith("h2"):
        port, extra = 10082, ["--http2"]
    else:
        port, extra = 10081, ["--http1.1"]
    par = []
    if "parallel" in case:
        par = ["-Z", "--parallel-max", "100"]
    if "parallel20" in case:
        par = ["-Z", "--parallel-max", "20"]
    a = ["curl", "-sk"] + par + extra + ["-w", "%{num_connects} "]
    url = "https://127.0.0.1:%d/%s" % (port, path)
    for _ in range(N):
        a += ["-o", "/dev/null", url]
    return a


def run(case, size):
    a = args_for(case, size)
    for p in workers(MASTER):
        pass
    pids = workers(MASTER)
    time.sleep(0.05)
    t0 = time.time()
    c0 = cpu_ticks(pids)
    r = subprocess.run(["taskset", "-c", "1"] + a, capture_output=True, text=True)
    c1 = cpu_ticks(pids)
    t1 = time.time()
    if r.returncode != 0:
        return {"err": r.stderr[:300]}
    conns = sum(int(x) for x in r.stdout.split() if x.isdigit())
    dt = t1 - t0
    dticks = c1 - c0
    cpu_us = dticks * 10000.0 / N
    return {"case": case, "size": size, "n": N, "wall_ms": round(dt * 1000, 1),
            "cpu_us_per_req": round(cpu_us, 1), "connects": conns,
            "rps": round(N / dt, 1)}


if __name__ == "__main__":
    print("workers", workers(MASTER))
    cases = ["h1_serial", "h1_parallel", "h2_serial", "h2_parallel", "h2_parallel20"]
    # 热身
    for c in cases:
        subprocess.run(["taskset", "-c", "1", "curl", "-sk", "-o", "/dev/null",
                        "https://127.0.0.1:%d/a4k.bin" % (10082 if c.startswith("h2") else 10081)],
                       capture_output=True)
    res = []
    for size in ("4k", "256k"):
        for c in cases:
            rows = []
            for _ in range(REPS):
                rr = run(c, size)
                if "err" in rr:
                    print("ERR", c, size, rr["err"])
                    continue
                rows.append(rr)
                print(json.dumps(rr), flush=True)
            if rows:
                med = sorted(r["cpu_us_per_req"] for r in rows)[len(rows) // 2]
                best = [r for r in rows if r["cpu_us_per_req"] == med][0]
                med2 = dict(best)
                med2["wall_med_ms"] = sorted(r["wall_ms"] for r in rows)[len(rows) // 2]
                med2["rps_med"] = sorted(r["rps"] for r in rows)[len(rows) // 2]
                med2["reps"] = len(rows)
                res.append(med2)
    json.dump(res, open("/home/user/.sdd/data/h2h1/r1.json", "w"), indent=1)
    print("== median ==")
    for r in res:
        print("%-14s %-5s cpu_us=%-8.1f wall=%-8.1f rps=%-8.1f conns=%d"
              % (r["case"], r["size"], r["cpu_us_per_req"], r["wall_med_ms"], r["rps_med"], r["connects"]))
