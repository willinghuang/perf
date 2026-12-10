import numpy as np, time, json
MIB=1024*1024
sizes=[1,2,4,8,16,24,32,48,64,96,128,256]
arrs={S:np.ones(S*MIB//8) for S in sizes}
total=2048*MIB//8
def one(a):
    reps=max(1,total//a.size)
    t=time.perf_counter(); s=0.0
    for _ in range(reps): s+=a.sum()
    return (reps*a.size*8)/(time.perf_counter()-t)/1e9
res={S:[] for S in sizes}
for r in range(5):
    for S in sizes:
        res[S].append(one(arrs[S]))
out=[{"mib":S,"gbps":round(float(np.median(v)),2),"raw":[round(x,2) for x in v]} for S,v in res.items()]
json.dump(out,open("bw2.json","w"),indent=1)
for o in out: print(o["mib"],o["gbps"],o["raw"])
