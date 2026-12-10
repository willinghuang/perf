import time, json, os
def stealfields():
    d={}
    for ln in open("/proc/stat"):
        if ln.startswith("cpu "):
            f=[int(x) for x in ln.split()[1:]]
            names=["user","nice","system","idle","iowait","irq","softirq","steal","guest","guest_nice"]
            d=dict(zip(names,f)); break
    return d
a=stealfields(); t0=time.time()
# 双线程打满 30 秒
import multiprocessing as mp
def burn(sec):
    end=time.time()+sec; x=0
    while time.time()<end:
        for i in range(200000): x+=i*i
    return x
ps=[mp.Process(target=burn,args=(30,)) for _ in range(2)]
for k,p in enumerate(ps): p.start()
for p in ps: p.join()
b=stealfields(); dt=time.time()-t0
tot=sum(b.values())-sum(a.values())
out={k:[a[k],b[k],b[k]-a[k]] for k in a}
out["_dt"]=round(dt,2); out["_tot_jiffies"]=tot
print(json.dumps(out,ensure_ascii=False))
json.dump(out,open("steal.json","w"),ensure_ascii=False,indent=1)
