import numpy as np, time, json
MIB=1024*1024
res=json.load(open("cache.json"))
sizes=[20,24,28,36,40,56,80]
for S in sizes:
    a=np.ones(S*MIB//8); total=512*MIB//8; reps=max(1,total//a.size)
    xs=[]
    for _ in range(5):
        t=time.perf_counter(); s=0.0
        for _ in range(reps): s+=a.sum()
        dt=time.perf_counter()-t; xs.append((reps*a.size*8)/dt/1e9)
    res["bw"].append({"mib":S,"gbps":round(float(np.median(xs)),3),"raw":[round(x,2) for x in xs]})
    print("bw",S,round(float(np.median(xs)),2),flush=True)
res["bw"].sort(key=lambda d:d["mib"])
json.dump(res,open("cache.json","w"),indent=1)
