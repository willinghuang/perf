import sys, time, json, statistics, threading
RESULT = {}
def busy(ms):
    end = time.perf_counter() + ms/1000.0
    x = 0
    while time.perf_counter() < end:
        for _ in range(200): x += 1
    return x

def spike_work():
    busy(0.2)

def body_rare(iters):
    sp = 0; n = 0
    for k in range(iters):
        busy(0.8)
        if k % 40 == 39:
            t = time.perf_counter(); spike_work(); sp += time.perf_counter()-t; n += 1
    RESULT['spike_s'] = sp; RESULT['n'] = n

def run(interval, switch, iters=900):
    RESULT.clear()
    sys.setswitchinterval(switch)
    tid_box = {}; done = threading.Event()
    def body():
        tid_box['tid'] = threading.get_ident()
        body_rare(iters); done.set()
    t = threading.Thread(target=body, daemon=True); t.start()
    time.sleep(0.02)
    samples = spike = 0; gaps = []
    last = time.perf_counter(); t0 = last
    while not done.is_set():
        tid = tid_box.get('tid')
        if tid is not None:
            fr = sys._current_frames().get(tid)
            if fr is not None:
                samples += 1
                f = fr; hit = False
                while f is not None and len(gaps) >= 0:
                    if f.f_code.co_name in ("spike_work", "spike_work_frame"):
                        hit = True; break
                    f = f.f_back
                if hit: spike += 1
        time.sleep(interval)
        now = time.perf_counter(); gaps.append((now-last)*1000); last = now
    wall = time.perf_counter()-t0
    sys.setswitchinterval(0.005)
    return dict(interval_req_ms=interval*1000, switch_ms=switch*1000, wall_ms=wall*1000,
                samples=samples, spike_samples=spike,
                measured_share=spike/samples if samples else 0.0,
                true_share=RESULT.get('spike_s',0.0)/wall, n_spikes=RESULT.get('n',0),
                gap_median_ms=statistics.median(gaps),
                gap_p99_ms=sorted(gaps)[max(0,int(len(gaps)*0.99)-1)])

out = {"runs": []}
for sw in (0.005, 0.001, 0.0005):
    for iv in (0.0001, 0.0003, 0.001, 0.003, 0.01):
        for rep in range(3):
            out["runs"].append(run(iv, sw))
print(json.dumps(out, ensure_ascii=False))
