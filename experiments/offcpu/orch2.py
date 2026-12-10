import subprocess, json, time, statistics

PY = '/opt/python3.12/bin/python3'
D = '/home/user/.sdd/data/offcpu'

def one(freq, rounds=120, burn=6.0, sl=4.0, peers=1, rep=5):
    rows = []
    for _ in range(rep):
        main = subprocess.Popen(['taskset', '-c', '0', PY, f'{D}/work.py', str(rounds),
                                 str(burn), str(sl), 'plain'], stdout=subprocess.PIPE, text=True)
        pid = int(main.stdout.readline().strip())
        extra = []
        for _ in range(peers - 1):
            p = subprocess.Popen(['taskset', '-c', '0', PY, f'{D}/work.py', str(rounds),
                                  str(burn), str(sl), 'plain'], stdout=subprocess.PIPE, text=True)
            p.stdout.readline()
            extra.append(p)
        pr = subprocess.run(['taskset', '-c', '1', PY, f'{D}/probe.py', str(pid), str(freq),
                             str(rounds * (burn + sl) / 1000.0 + 0.45)], capture_output=True, text=True)
        out = main.stdout.read(); main.wait()
        for p in extra:
            p.stdout.read(); p.wait()
        wk = json.loads([l for l in out.splitlines() if l.startswith('{')][0])
        pb = json.loads(pr.stdout.strip().splitlines()[-1])
        tot = sum(pb['counts'].values())
        rows.append({'wall': wk['wall_s'], 'cpu': wk['cpu_s'], 'sleep': wk['sleep_s'],
                     'share': {k: pb['counts'][k] / max(1, tot) for k in ['R', 'S', 'D']},
                     'rundelay': (pb['run_delay_ns'] or 0) / 1e9, 'n': tot})
    return rows

if __name__ == '__main__':
    out = []
    for peers in [1, 2, 3]:
        for freq in [500, 2000]:
            rows = one(freq, peers=peers)
            wall = statistics.median([r['wall'] for r in rows])
            cpu = statistics.median([r['cpu'] for r in rows])
            rd = statistics.median([r['rundelay'] for r in rows])
            R = statistics.median([r['share']['R'] for r in rows])
            S = statistics.median([r['share']['S'] for r in rows])
            rec = {'peers': peers, 'freq': freq, 'wall': wall, 'cpu': cpu, 'S': S,
                   'R': R, 'rundelay': rd,
                   'cpu_share_true': cpu / wall,
                   'cpu_share_stateR': R,
                   'R_over_true': R / (cpu / wall),
                   'rundelay_share': rd / wall,
                   'R_minus_rd_share': R - rd / wall}
            out.append(rec)
            print(json.dumps(rec, ensure_ascii=False), flush=True)
    json.dump(out, open(f'{D}/raw2.json', 'w'), ensure_ascii=False, indent=1)