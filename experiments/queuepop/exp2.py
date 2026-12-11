import time, json, statistics
from collections import deque
REPS=5
def med(fn):
    r=[]
    for _ in range(REPS):
        t=time.perf_counter(); fn(); r.append(time.perf_counter()-t)
    return statistics.median(r)
Ns=[2000,4000,8000,16000,32000,64000]
rows=[]
for n in Ns:
    def drain_list(n=n):
        q=list(range(n))
        while q: q.pop(0)
    def drain_deque(n=n):
        q=deque(range(n))
        while q: q.popleft()
    def drain_cursor(n=n):
        q=list(range(n)); i=0; L=n
        while i<L: i+=1
    ml=med(drain_list); md=med(drain_deque); mc=med(drain_cursor)
    rows.append(dict(n=n, list_ms=ml*1000, deque_ms=md*1000, cursor_ms=mc*1000,
                     list_per_us=ml*1e6/n, deque_per_us=md*1e6/n, cursor_ns=mc*1e9/n))
    print(n, round(ml*1000,2), round(md*1000,2), round(mc*1000,3), flush=True)
json.dump(dict(rows=rows, reps=REPS), open('/home/user/.sdd/data/queuepop/r2.json','w'), indent=1)
