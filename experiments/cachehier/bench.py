import numpy as np, time, json, os
np.random.seed(7)
MIB=1024*1024
sizes_bw=[1,2,4,8,16,32,48,64,96,128,256]  # MiB
res={"bw":[], "lat":[]}
def bw_once(S):
    a=np.ones(S*MIB//8, dtype=np.float64)
    total=512*MIB//8
    reps=max(1, total//a.size)
    t=time.perf_counter()
    s=0.0
    for _ in range(reps): s+=a.sum()
    dt=time.perf_counter()-t
    return (reps*a.size*8)/dt/1e9  # GB/s
for S in sizes_bw:
    xs=[]
    for _ in range(5):
        xs.append(bw_once(S))
    med=float(np.median(xs)); res["bw"].append({"mib":S,"gbps":round(med,3),"raw":[round(x,2) for x in xs]})
    print("bw",S,round(med,2),flush=True)
sizes_lat=[1,2,4,8,16,32,48,64,96,128]
def lat_once(S):
    n=S*MIB//8
    idx=np.random.permutation(n).astype(np.int64)  # random cycle permutation
    nxt=idx.copy()
    steps=1000000
    p=0
    t=time.perf_counter()
    for _ in range(steps):
        p=int(nxt[p])
    dt=time.perf_counter()-t
    return dt/steps*1e9
for S in sizes_lat:
    xs=[lat_once(S) for _ in range(5)]
    med=float(np.median(xs)); res["lat"].append({"mib":S,"ns":round(med,2),"raw":[round(x,1) for x in xs]})
    print("lat",S,round(med,1),flush=True)
json.dump(res, open("cache.json","w"), indent=1)
