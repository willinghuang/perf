import subprocess, time, json, os, statistics as st

def read_stat():
    with open('/proc/stat') as f:
        p = f.readline().split()
    v = [int(x) for x in p[1:]]
    idle = v[3] + (v[4] if len(v) > 4 else 0)
    return sum(v), idle

busy_cmd = "python3 -c \"import time;s=time.time()\nwhile time.time()-s<10**9: pass\""

def spin_procs(dur):
    return [subprocess.Popen(['/opt/python3.12/bin/python3', '-c',
        'import time\ns=time.time()\nwhile time.time()-s<' + str(dur) + ': pass'],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) for _ in range(2)]

# ---- A. 阶跃负载 40 秒，20 毫秒采样 ----
t0 = time.time()
tot0, idle0 = read_stat()
samples = []          # (t, total, idle)
spike_marks = []
load_start = 8.0
load_dur = 40.0
procs = []
while True:
    t = time.time() - t0
    if t >= load_start and not procs:
        procs = spin_procs(load_dur)
        spike_marks.append(('step', load_start, load_start + load_dur))
    if t >= load_start + load_dur and procs:
        for p in procs: p.wait()
        procs = []
    tot, idl = read_stat()
    samples.append((t, tot, idl))
    if t > load_start + load_dur + 6:
        break
    time.sleep(0.02)

json.dump({'samples': samples, 't0': t0}, open('step.json', 'w'))

# ---- B. 尖峰：不同宽度各 3 次 ----
spikes = []
for width in (0.05, 0.1, 0.2, 0.5, 1.0, 2.0):
    for rep in range(3):
        tt0 = time.time()
        tot_a, id_a = read_stat()
        ps = spin_procs(width + 0.02)
        rec = []
        while time.time() - tt0 < width + 0.06:
            rec.append((time.time() - tt0,) + read_stat())
            time.sleep(0.005)
        for p in ps: p.wait()
        spikes.append({'width': width, 'rep': rep, 'start': tt0, 'rec': rec,
                       'pre': [tot_a, id_a]})
json.dump(spikes, open('spikes.json', 'w'))
print('done', len(samples), len(spikes))
