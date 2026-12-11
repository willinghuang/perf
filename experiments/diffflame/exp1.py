import sys, time, json, re, hashlib, threading, statistics, os
N = 1500000
REC = "order_2026_%d|customer=abc123|amount=%d|status=paid"

def work_A(n):            # 校验用正则（落到 C 的 re 引擎）
    acc = 0
    for i in range(n):
        s = REC % (i, i % 997)
        parts = s.split("|")
        if re.match(r"^order_\d{4}_\d+$", parts[0]):
            acc += int(parts[2].split("=")[1])
        h = hashlib.md5(parts[1].encode()).hexdigest()
        acc += len(h)
    return acc

def parse_head(head):     # 校验用 str 方法 + 独立函数（纯 Python 帧）
    if not head.startswith("order_"):
        return False
    rest = head[6:].split("_")
    return len(rest) >= 2 and rest[0].isdigit() and rest[1].isdigit()

def work_B(n):
    acc = 0
    for i in range(n):
        s = REC % (i, i % 997)
        parts = s.split("|")
        if parse_head(parts[0]):
            acc += int(parts[2].split("=")[1])
        h = hashlib.md5(parts[1].encode()).hexdigest()
        acc += len(h)
    return acc

def run(fn, n, interval, timeout=30.0):
    tid_box = {}
    done = threading.Event()
    def body():
        tid_box['tid'] = threading.get_ident()
        fn(n)
        done.set()
    t = threading.Thread(target=body, daemon=True)
    t.start()
    frames = {}
    stacks = {}
    samples = 0
    time.sleep(0.02)
    t0 = time.perf_counter()
    while not done.is_set():
        tid = tid_box.get('tid')
        if tid is None: continue
        fr = sys._current_frames().get(tid)
        if fr is not None:
            samples += 1
            names = []
            f = fr
            while f is not None and len(names) < 8:
                nm = f.f_code.co_name
                if nm not in ("body", "run", "_bootstrap", "_bootstrap_inner"):
                    names.append(nm)
                f = f.f_back
            leaf = names[0] if names else "?"
            frames[leaf] = frames.get(leaf, 0) + 1
            key = ">".join(reversed(names[:4]))
            stacks[key] = stacks.get(key, 0) + 1
        time.sleep(interval)
    wall = time.perf_counter() - t0
    return dict(wall_ms=wall*1000, samples=samples, frames=frames, stacks=stacks)

def main():
    out = {"N": N, "runs": {}}
    for name, fn in (("A_regex", work_A), ("B_strmethod", work_B)):
        walls, frames_all, stacks_all, samples_all = [], {}, {}, 0
        for rep in range(5):
            r = run(fn, N, 0.0002)
            walls.append(r["wall_ms"]); samples_all += r["samples"]
            for k, v in r["frames"].items(): frames_all[k] = frames_all.get(k, 0) + v
            for k, v in r["stacks"].items(): stacks_all[k] = stacks_all.get(k, 0) + v
        out["runs"][name] = dict(wall_ms_median=statistics.median(walls), walls=walls,
                                 samples=samples_all, frames=frames_all, stacks=stacks_all)
    print(json.dumps(out, ensure_ascii=False))

main()
