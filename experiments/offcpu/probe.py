import os, sys, time, json

pid = int(sys.argv[1])
freq = float(sys.argv[2])
dur = float(sys.argv[3])

stat_p = f'/proc/{pid}/stat'
sch_p = f'/proc/{pid}/schedstat'

cnt = {'R': 0, 'S': 0, 'D': 0, 'other': 0}
n = 0
rd0 = None
rd1 = None

def read_state():
    with open(stat_p, 'rb') as f:
        b = f.read()
    # state 是最后一个 ')' 之后的第一个字段
    r = b.rfind(b')')
    return b[r + 2:r + 3].decode('latin1')

def read_run_delay():
    with open(sch_p, 'rb') as f:
        return int(f.read().split()[1])

t0 = time.perf_counter()
try:
    rd0 = read_run_delay()
except Exception:
    pass
interval = 1.0 / freq
nextt = t0
while True:
    now = time.perf_counter()
    if now - t0 >= dur:
        break
    st = read_state()
    n += 1
    if st in ('R','S','D'):
        cnt[st] += 1
    else:
        cnt['other'] += 1
        break
    nextt += interval
    d = nextt - time.perf_counter()
    if d > 0:
        time.sleep(d)
    else:
        nextt = time.perf_counter()
el = time.perf_counter() - t0
try:
    rd1 = read_run_delay()
except Exception:
    pass
print(json.dumps({'freq': freq, 'samples': n, 'elapsed_s': el, 'counts': cnt,
                  'run_delay_ns': (rd1 - rd0) if (rd0 is not None and rd1 is not None) else None}),
      flush=True)