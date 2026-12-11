import os,time,json,statistics
SLOW='/home/user/.sdd/data/dbfs/h.db'; FAST='/tmp/h.db'
def first_read(path,reps=20):
    ts=[]
    for _ in range(reps):
        t0=time.perf_counter()
        fd=os.open(path,os.O_RDONLY); os.pread(fd,4096,0); os.close(fd)
        ts.append(time.perf_counter()-t0)
    ts.sort(); return round(ts[len(ts)//2]*1e6,1)
def warm_reads(path,reps=50):
    fd=os.open(path,os.O_RDONLY)
    os.pread(fd,4096,0)
    t0=time.perf_counter()
    for i in range(reps): os.pread(fd,4096,(i%100)*4096)
    el=(time.perf_counter()-t0)/reps*1e6; os.close(fd); return round(el,1)
out={"fast":{"open_read_close":first_read(FAST),"pread_warm":warm_reads(FAST)},
     "slow":{"open_read_close":first_read(SLOW),"pread_warm":warm_reads(SLOW)}}
print(json.dumps(out,indent=1)); json.dump(out,open('r4.json','w'),indent=1)
