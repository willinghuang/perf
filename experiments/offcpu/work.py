import os, sys, time, json, argparse

p = argparse.ArgumentParser()
p.add_argument('rounds', type=int)
p.add_argument('burn_ms', type=float)
p.add_argument('sleep_ms', type=float)
p.add_argument('mode', default='plain')
p.add_argument('--warm', type=int, default=5)
a = p.parse_args()

path = '/home/user/.sdd/data/offcpu/tmp.dat'
fd = None
if a.mode == 'fsync':
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC)
    os.write(fd, b'x' * 4096)

print(os.getpid(), flush=True)
time.sleep(0.15)

# 热身
for _ in range(a.warm):
    end = time.perf_counter() + a.burn_ms / 1000.0
    while time.perf_counter() < end:
        pass
    time.sleep(a.sleep_ms / 1000.0)

t0 = time.perf_counter()
cpu_t = 0.0
slp_t = 0.0
fsy_t = 0.0
for i in range(a.rounds):
    s = time.perf_counter()
    end = s + a.burn_ms / 1000.0
    while time.perf_counter() < end:
        pass
    cpu_t += time.perf_counter() - s

    s = time.perf_counter()
    time.sleep(a.sleep_ms / 1000.0)
    slp_t += time.perf_counter() - s

    if fd is not None:
        s = time.perf_counter()
        os.pwrite(fd, b'y' * 512, 0)
        os.fdatasync(fd)
        fsy_t += time.perf_counter() - s

wall = time.perf_counter() - t0
if fd is not None:
    os.close(fd)
print(json.dumps({'pid': os.getpid(), 'rounds': a.rounds, 'burn_ms': a.burn_ms,
                  'sleep_ms': a.sleep_ms, 'mode': a.mode,
                  'wall_s': wall, 'cpu_s': cpu_t, 'sleep_s': slp_t, 'fsync_s': fsy_t}), flush=True)