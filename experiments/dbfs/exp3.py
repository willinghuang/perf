import os,time,statistics,json,fcntl
SLOW='/home/user/.sdd/data/dbfs/h.db'; FAST='/tmp/h.db'
def med(f,reps=200):
    ts=[]
    for _ in range(reps):
        t0=time.perf_counter(); f(); ts.append(time.perf_counter()-t0)
    ts.sort(); return round(ts[len(ts)//2]*1e6,1)
def bench(path):
    d={"open_close":med(lambda: os.close(os.open(path,os.O_RDONLY))),
       "stat":med(lambda: os.stat(path)),
       "pread4k":med(lambda: os.pread(os.open(path,os.O_RDONLY),4096,0)),
       "lock_unlock":None}
    fd=os.open(path,os.O_RDWR|os.O_CREAT)
    d["lock_unlock"]=med(lambda:(fcntl.lockf(fd,fcntl.LOCK_SH),fcntl.lockf(fd,fcntl.LOCK_UN)))
    # flock (BSD) 对照
    d["flock_unlock"]=med(lambda:(fcntl.flock(fd,fcntl.LOCK_SH),fcntl.flock(fd,fcntl.LOCK_UN)))
    os.close(fd); return d
out={"fast":bench(FAST),"slow":bench(SLOW)}
print(json.dumps(out,indent=1)); json.dump(out,open('r3.json','w'),indent=1)
