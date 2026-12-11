#!/opt/python3.12/bin/python3
"""交替复测：同一时段内 10081(h1) / 10082(h2 默认) / 10083(h2 max=100000) 三个端口
串行各 5 轮，交替顺序消除漂移，验证 256 KB 上 h2 比 h1 贵多少。
"""
import json, os, subprocess, time

MASTER = int(open("/tmp/h2srv/nginx.pid").read().strip())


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


def batch(port, path, n, extra):
    a = ["curl", "-sk"] + extra + ["-w", "%{num_connects} "]
    url = "https://127.0.0.1:%d/%s" % (port, path)
    for _ in range(n):
        a += ["-o", "/dev/null", url]
    return a


PORTS = {"h1": (10081, ["--http1.1"]), "h2def": (10082, ["--http2"]),
         "h2big": (10083, ["--http2"])}


def run_one(tag, path, n):
    port, extra = PORTS[tag]
    pids = workers(MASTER)
    time.sleep(0.05)
    c0 = cpu_ticks(pids)
    t0 = time.time()
    r = subprocess.run(["taskset", "-c", "1"] + batch(port, path, n, extra),
                       capture_output=True, text=True)
    t1 = time.time()
    c1 = cpu_ticks(pids)
    conns = sum(int(x) for x in r.stdout.split() if x.isdigit())
    return {"tag": tag, "wall_ms": round((t1 - t0) * 1000, 1),
            "cpu_us_per_req": round((c1 - c0) * 10000.0 / n, 1), "connects": conns, "n": n}


if __name__ == "__main__":
    out = {}
    for size, path, n in (("4k", "a4k.bin", 20000), ("256k", "a256k.bin", 3000)):
        rows = {k: [] for k in PORTS}
        for rep in range(5):
            for tag in ("h1", "h2def", "h2big"):  # 交替顺序
                r = run_one(tag, path, n)
                rows[tag].append(r)
                print(json.dumps(r), flush=True)
        for tag, rs in rows.items():
            rs.sort(key=lambda x: x["cpu_us_per_req"])
            med = rs[len(rs) // 2]
            walls = sorted(x["wall_ms"] for x in rs)
            med = dict(med)
            med["wall_med_ms"] = walls[len(walls) // 2]
            med["rps_med"] = round(n / (med["wall_med_ms"] / 1000.0), 1)
            out[tag + "_" + size] = med
            print("MED", tag, size, med, flush=True)
    json.dump(out, open("/home/user/.sdd/data/h2h1/r3.json", "w"), indent=1)
    for k, v in out.items():
        print(k, v)
