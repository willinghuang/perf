import os, sqlite3, time, json, sys
import numpy as np

DB = '/home/user/.sdd/data/walbench/t.db'
ROWS = 40000
PAYLOAD = b'x' * 96


def run(autock, label):
    for p in (DB, DB + '-wal', DB + '-shm'):
        if os.path.exists(p):
            os.remove(p)
    con = sqlite3.connect(DB)
    con.execute('pragma journal_mode=wal')
    con.execute('pragma synchronous=normal')
    con.execute('pragma wal_autocheckpoint=%d' % autock)
    con.execute('create table t(id integer primary key, v text, n int)')
    con.commit()
    lat, wal, marks = [], [], []
    con.execute('begin immediate')
    t_all = time.perf_counter()
    for i in range(ROWS):
        con.execute('insert into t(v,n) values(?,?)', (PAYLOAD, i))
        t0 = time.perf_counter()
        con.execute('commit')
        lat.append((time.perf_counter() - t0) * 1e3)
        if i % 500 == 0:
            wal.append(os.path.getsize(DB + '-wal') / 1024.0 if os.path.exists(DB + '-wal') else 0)
        con.execute('begin immediate')
    con.execute('rollback')
    total = time.perf_counter() - t_all
    con.close()
    a = np.array(lat)
    r = {'label': label, 'autock': autock, 'n': len(a), 'total_s': round(total, 2),
         'rate': round(ROWS / total, 0),
         'p50': round(float(np.percentile(a, 50)), 3),
         'p90': round(float(np.percentile(a, 90)), 3),
         'p99': round(float(np.percentile(a, 99)), 3),
         'p999': round(float(np.percentile(a, 99.9)), 3),
         'max': round(float(a.max()), 2),
         'spike10ms': int((a > 10).sum()),
         'spike1ms': int((a > 1).sum()),
         'wal_max_kb': round(max(wal), 1), 'wal_avg_kb': round(sum(wal) / len(wal), 1)}
    np.save('/home/user/.sdd/data/walbench/lat_%d.npy' % autock, a)
    np.save('/home/user/.sdd/data/walbench/wal_%d.npy' % autock, np.array(wal))
    return r


if __name__ == '__main__':
    os.makedirs('/home/user/.sdd/data/walbench', exist_ok=True)
    out = []
    for ac, lab in [(100, '100 页（400 KB）'), (1000, '1000 页（默认，4 MB）'),
                    (5000, '5000 页（20 MB）'), (20000, '20000 页（80 MB）')]:
        r = run(ac, lab)
        print(json.dumps(r, ensure_ascii=False), flush=True)
        out.append(r)
    json.dump(out, open('/home/user/.sdd/data/walbench/wal.json', 'w'), ensure_ascii=False, indent=1)