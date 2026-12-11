import time, json, statistics
from collections import deque
REPS=5
TOTAL=20000; PROD=64; CONS=32
def med(fn):
    r=[]
    for _ in range(REPS):
        t=time.perf_counter(); fn(); r.append(time.perf_counter()-t)
    return statistics.median(r)

def w_pop0():
    q=[]; done=0
    while done<TOTAL:
        q.extend(range(PROD)); done+=CONS
        for _ in range(CONS): q.pop(0)

def w_deque():
    q=deque(); done=0
    while done<TOTAL:
        q.extend(range(PROD)); done+=CONS
        for _ in range(CONS): q.popleft()

def w_cursor():
    q=[]; head=0; done=0
    while done<TOTAL:
        q.extend(range(PROD)); done+=CONS
        head+=CONS
        if head>len(q)-64 and head>4096:
            q=q[head:]; head=0

def w_slice():
    q=[]; done=0
    while done<TOTAL:
        q.extend(range(PROD)); done+=CONS
        del q[:CONS]

def w_batch():
    q=[]; done=0
    while done<TOTAL:
        q.extend(range(PROD)); done+=CONS
        b=q[:CONS]; del q[:CONS]

rows=[]
for name,fn in [('pop(0)',w_pop0),('popleft',w_deque),('游标+压缩',w_cursor),('del 切片',w_slice),('拷贝批+del',w_batch)]:
    r=[]
    for _ in range(REPS):
        t=time.perf_counter(); fn(); r.append(time.perf_counter()-t)
    m=statistics.median(r)
    rows.append(dict(variant=name, ms=m*1000, ns_per_item=m*1e9/TOTAL, range_ms=[min(r)*1000,max(r)*1000]))
    print(name, round(m*1000,2), round(m*1e9/TOTAL,1), flush=True)
json.dump(dict(total=TOTAL, prod=PROD, cons=CONS, rows=rows), open('/home/user/.sdd/data/queuepop/r3.json','w'), indent=1)
