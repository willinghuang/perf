import sqlite3,time,os,statistics,json,fcntl
SLOW='/home/user/.sdd/data/dbfs/h.db'; FAST='/tmp/h.db'
out={}
# 1) 同一事务内批量查询
def txn(path,n=1000):
    c=sqlite3.connect(path); c.execute("select d from t where a=?",(1,)).fetchall()
    t0=time.perf_counter(); c.execute("begin")
    for i in range(n): c.execute("select d from t where a=?",(i%5000,)).fetchall()
    c.execute("commit"); el=(time.perf_counter()-t0)/n*1e6; c.close(); return round(el,1)
# 2) 写入：单行提交 vs 单事务批量
def w_single(path,n=300):
    for f in (path,path+'-wal',path+'-shm',path+'-journal'):
        if os.path.exists(f): os.remove(f)
    c=sqlite3.connect(path); c.execute("create table w(id integer primary key,a int)")
    c.commit()
    t0=time.perf_counter()
    for i in range(n):
        c.execute("insert into w(a) values(?)",(i,)); c.commit()
    el=(time.perf_counter()-t0)/n*1e6; c.close(); return round(el,1)
def w_batch(path,n=3000):
    for f in (path,path+'-wal',path+'-shm',path+'-journal'):
        if os.path.exists(f): os.remove(f)
    c=sqlite3.connect(path); c.execute("create table w(id integer primary key,a int)")
    t0=time.perf_counter(); c.execute("begin")
    for i in range(n): c.execute("insert into w(a) values(?)",(i,))
    c.execute("commit"); el=(time.perf_counter()-t0)/n*1e6; c.close(); return round(el,1)
# 3) 裸 fcntl 加解锁一次往返
def lockcost(path,reps=200):
    fd=os.open(path,os.O_RDWR)
    ts=[]
    for _ in range(reps):
        t0=time.perf_counter()
        fcntl.lockf(fd,fcntl.LOCK_SH); fcntl.lockf(fd,fcntl.LOCK_UN)
        ts.append(time.perf_counter()-t0)
    os.close(fd); ts.sort(); return round(ts[len(ts)//2]*1e6,1)
for name,path in (("fast",FAST),("slow",SLOW)):
    out[name]={"txn_us":txn(path),"w_single_us":w_single(path+".w"),"w_batch_us":w_batch(path+".b"),"lock_us":lockcost(path)}
print(json.dumps(out,indent=1)); json.dump(out,open('r2.json','w'),indent=1)
