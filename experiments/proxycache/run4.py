import os,json,threading,time,statistics as st
def bench(path,nthr,per=40):
    out={}; lock=threading.Lock()
    def w():
        ts=[]
        for _ in range(per):
            t=time.perf_counter(); fd=os.open(path,os.O_RDONLY); os.read(fd,262144); os.close(fd)
            ts.append((time.perf_counter()-t)*1e6)
        ts.sort()
        with lock: out.setdefault('t',[]).extend(ts)
    th=[threading.Thread(target=w) for _ in range(nthr)]
    [t.start() for t in th]; [t.join() for t in th]
    s=sorted(out['t']); return {'p50':round(s[len(s)//2],1),'p90':round(s[int(len(s)*.9)],1),'n':len(s)}
res={}
for tag,p in [('hpvs','/home/user/.sdd/data/proxycache/cache/probe.bin'),('shm','/dev/shm/probe.bin')]:
    res[tag]={f'{k}线程':bench(p,k) for k in (1,2,4,8)}
json.dump(res,open('/home/user/.sdd/data/proxycache/openconc.json','w'),indent=1)
print(json.dumps(res,ensure_ascii=False))
