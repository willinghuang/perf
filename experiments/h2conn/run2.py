#!/opt/python3.12/bin/python3
"""补充实验：
A) h1 每请求新建连接（逐条 curl 进程）vs h1 长连接 → 单次握手摊到每请求的 CPU
B) h2 把 http2_max_requests 从默认 1000 调到 100000（端口 10083）→ 同一连接能撑多少请求、每请求 CPU 差多少
服务端绑 0 核，客户端绑 1 核，5 次取中位。
"""
import json, os, subprocess, time

MASTER = int(open("/tmp/h2srv/nginx.pid").read().strip())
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


def one_batch(port, path, n, extra, parallel):
    a = ["curl", "-sk"]
    if parallel:
        a += ["-Z", "--parallel-max", "100"]
    a += extra + ["-w", "%{num_connects} "]
    url = "https://127.0.0.1:%d/%s" % (port, path)
    for _ in range(n):
        a += ["-o", "/dev/null", url]
    return a


def measure(port, path, n, extra, parallel, reps=REPS, fresh=False):
    pids = workers(MASTER)
    rows = []
    if fresh:
        urls = "https://127.0.0.1:%d/%s" % (port, path)
        # 每请求一个 curl 进程：连接不复用
        t0 = time.time()
        c0 = cpu_ticks(pids)
        conns = 0
        for _ in range(n):
            r = subprocess.run(["taskset", "-c", "1", "curl", "-sk", "-o", "/dev/null",
                                "-w", "%{num_connects}", urls], capture_output=True, text=True)
            conns += int(r.stdout.strip() or 0)
        c1 = cpu_ticks(pids)
        t1 = time.time()
        return {"wall_ms": (t1 - t0) * 1000, "cpu_us_per_req": (c1 - c0) * 10000.0 / n,
                "connects": conns, "n": n}
    for _ in range(reps):
        a = one_batch(port, path, n, extra, parallel)
        time.sleep(0.05)
        c0 = cpu_ticks(pids)
        t0 = time.time()
        r = subprocess.run(["taskset", "-c", "1"] + a, capture_output=True, text=True)
        t1 = time.time()
        c1 = cpu_ticks(pids)
        if r.returncode != 0:
            print("ERR", r.stderr[:200])
            continue
        conns = sum(int(x) for x in r.stdout.split() if x.isdigit())
        rows.append({"wall_ms": round((t1 - t0) * 1000, 1),
                     "cpu_us_per_req": round((c1 - c0) * 10000.0 / n, 1), "connects": conns}
                  )
        print(rows[-1], flush=True)
    rows.sort(key=lambda x: x["cpu_us_per_req"])
    return rows[len(rows) // 2]


if __name__ == "__main__":
    out = {}
    for size, path, n in (("4k", "a4k.bin", 20000), ("256k", "a256k.bin", 3000)):
        # A: 每请求新建连接（N 小一些，进程启动开销大）
        nf = 400
        a = measure(10081, path, nf, ["--http1.1"], False, fresh=True)
        out["h1_freshconn_" + size] = a
        print("A", size, a, flush=True)
        # B: h2 调大 max_requests
        for tag, par in (("serial", False), ("parallel", True)):
            b = measure(10083, path, n, ["--http2"], par)
            out["h2big_" + tag + "_" + size] = b
            print("B", size, tag, b, flush=True)
    json.dump(out, open("/home/user/.sdd/data/h2h1/r2.json", "w"), indent=1)
    print(json.dumps(out, indent=1))
