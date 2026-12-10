import numpy as np, time, json, multiprocessing as mp
MIB=1024*1024
def bw_main(S, out, rounds=5):
    a=np.ones(S*MIB//8); total=512*MIB//8; reps=max(1,total//a.size)
    xs=[]
    for _ in range(rounds):
        t=time.perf_counter(); s=0.0
        for _ in range(reps): s+=a.sum()
        xs.append((reps*a.size*8)/(time.perf_counter()-t)/1e9)
    out.put(float(np.median(xs)))
def neighbor(stop, S):
    a=np.ones(S*MIB//8)
    while not stop.is_set(): a.sum()
def run(Smain, Sfrag):
    q=mp.Queue(); stop=mp.Event(); n=None
    if Sfrag:
        n=mp.Process(target=neighbor,args=(stop,Sfrag)); n.start(); time.sleep(1.0)
    p=mp.Process(target=bw_main,args=(Smain,q)); p.start(); p.join()
    if n: stop.set(); n.join()
    return q.get()
res={}
for Smain in (16,24,32):
    for Sfrag in (0,16,24):
        vals=[run(Smain,Sfrag) for _ in range(5)]
        key=f"{Smain}/{Sfrag}"
        res[key]={"median":round(float(np.median(vals)),3),"raw":[round(v,2) for v in vals]}
        print(key,res[key]["median"],flush=True)
json.dump(res,open("neighbor2.json","w"),indent=1)
