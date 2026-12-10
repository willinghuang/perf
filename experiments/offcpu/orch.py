import subprocess, json, sys, time, statistics, os

PY = '/opt/python3.12/bin/python3'
D = '/home/user/.sdd/data/offcpu'

def run_case(burn, sleep_ms, mode, freq, rounds=120, rep=5):
    est = []
    for r in range(rep):
        w = subprocess.Popen(['taskset', '-c', '0', PY, f'{D}/work.py', str(rounds),
                              str(burn), str(sleep_ms), mode],
                             stdout=subprocess.PIPE, text=True)
        pid = int(w.stdout.readline().strip())
        time.sleep(0.02)
        pr = subprocess.run(['taskset', '-c', '1', PY, f'{D}/probe.py', str(pid),
                             str(freq), str(rounds * (burn + sleep_ms) / 1000.0 + 0.45)],
                            capture_output=True, text=True)
        out = w.stdout.read()
        w.wait()
        try:
            wk = json.loads([l for l in out.splitlines() if l.startswith('{')][0])
            pb = json.loads(pr.stdout.strip().splitlines()[-1])
        except Exception as e:
            print('ERR', e, out[:200], pr.stdout[:200], pr.stderr[:300], file=sys.stderr)
            continue
        tot = sum(pb['counts'].values())
        rec = {'wall': wk['wall_s'], 'cpu': wk['cpu_s'], 'sleep': wk['sleep_s'],
               'fsync': wk['fsync_s'], 'counts': pb['counts'], 'n': tot,
               'rundelay': pb['run_delay_ns'], 'probe_el': pb['elapsed_s']}
        est.append(rec)
    return est

def med(rows, key):
    return statistics.median([r[key] for r in rows])

if __name__ == '__main__':
    out = []
    cases = []
    for freq in [100, 500, 2000, 8000]:
        cases.append(('plain_6_4', 6.0, 4.0, 'plain', freq))
    for freq in [100, 500, 2000, 8000]:
        cases.append(('short_6_0.5', 6.0, 0.5, 'plain', freq))
    for freq in [500, 2000, 8000]:
        cases.append(('fsync_6_4', 6.0, 4.0, 'fsync', freq))
    for name, burn, sl, mode, freq in cases:
        rows = run_case(burn, sl, mode, freq)
        if not rows:
            continue
        tot_cpu = med(rows, 'cpu'); tot_slp = med(rows, 'sleep'); tot_fs = med(rows, 'fsync')
        tot_wall = med(rows, 'wall')
        share = {s: statistics.median([r['counts'][s] / max(1, r['n']) for r in rows])
                 for s in ['R', 'S', 'D', 'other']}
        rd = statistics.median([(r['rundelay'] or 0) / 1e9 for r in rows])
        noncpu = tot_wall - tot_cpu
        est_off = tot_wall * (share['S'] + share['D'] + share['other'])
        item = {'case': name, 'freq': freq, 'wall': tot_wall, 'cpu': tot_cpu,
                'sleep': tot_slp, 'fsync': tot_fs, 'noncpu': noncpu,
                'share': share, 'rundelay_s': rd,
                'est_offcpu_s': est_off,
                'offcpu_err_ratio': (noncpu / est_off) if est_off > 0 else None,
                'oncpu_err_ratio': (tot_cpu / (tot_wall * share['R'])) if share['R'] > 0 else None,
                'rep': len(rows)}
        out.append(item)
        print(json.dumps(item, ensure_ascii=False), flush=True)
    json.dump(out, open(f'{D}/raw.json', 'w'), ensure_ascii=False, indent=1)