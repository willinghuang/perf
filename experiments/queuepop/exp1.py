import time, json, statistics, sys
from collections import deque

REPS=5
N_POP=1000

def med(fn, reps=REPS):
    r=[]
    for _ in range(reps):
        t=time.perf_counter(); fn(); r.append(time.perf_counter()-t)
    return statistics.median(r), min(r), max(r)

def fill_list(n):
    return list(range(n))
def fill_deque(n):
    return deque(range(n))

def pop_append_list(n, k=N_POP):
    q=fill_list(n)
    p=q.pop; a=q.append
    def run():
        for _ in range(k):
            p(0); a(0)
    return run

def append_list(n, k=N_POP):
    q=fill_list(n)
    a=q.append
    def run():
        for _ in range(k):
            a(0); q.pop()   # 与 pop_append 保持同规模写操作，扣除尾部 pop
    return run

def pop_append_deque(n, k=N_POP):
    q=fill_deque(n)
    p=q.popleft; a=q.append
    def run():
        for _ in range(k):
            p(); a(0)
    return run

def append_deque(n, k=N_POP):
    q=fill_deque(n)
    a=q.append; p=q.pop
    def run():
        for _ in range(k):
            a(0); p()
    return run

sizes=[8,16,32,64,128,256,512,1024,2048,4096,8192,16384]
res=[]
for n in sizes:
    l_pop,lmin,lmax=med(pop_append_list(n))
    l_app,lamin,lamax=med(append_list(n))
    d_pop,dmin,dmax=med(pop_append_deque(n))
    d_app,damin,damax=med(append_deque(n))
    ns_list=(l_pop-l_app)/N_POP*1e9
    ns_deque=(d_pop-d_app)/N_POP*1e9
    res.append(dict(n=n, list_ns=ns_list, deque_ns=ns_deque,
                    list_raw_ms=l_pop*1000, list_app_ms=l_app*1000,
                    deque_raw_ms=d_pop*1000, deque_app_ms=d_app*1000,
                    ratio=ns_list/ns_deque if ns_deque>0 else None,
                    list_range_ms=[lmin*1000,lmax*1000], deque_range_ms=[dmin*1000,dmax*1000]))
    print(n, round(ns_list,1), round(ns_deque,1), file=sys.stderr)
json.dump(dict(sizes=sizes, rows=res, reps=REPS, n_pop=N_POP), open('/home/user/.sdd/data/queuepop/r1.json','w'), indent=1)
print("ok")
