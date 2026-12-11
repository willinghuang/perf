import sqlite3,time,os,statistics,json
SLOW='/home/user/.sdd/data/dbfs/h.db'; FAST='/tmp/h.db'
def build(p):
    for f in (p,p+'-wal',p+'-shm',p+'-journal'):
        if os.path.exists(f): os.remove(f)
    c=sqlite3.connect(p)
    c.execute("create table t(id integer primary key,a int,b int,d text)")
    c.executemany("insert into t(a,b,d) values(?,?,?)",((i,i%97,'x'*100) for i in range(50000)))
    c.execute("create index ia on t(a)"); c.commit(); c.close()
    return round(os.path.getsize(p)/1048576,2)
sz=[build(FAST),build(SLOW)]
print("db size MB",sz)
def q(path,mode,n=200,uri=False):
    if uri:
        c=sqlite3.connect("file:"+path+"?immutable=1",uri=True)
    else:
        c=sqlite3.connect(path)
        if mode=='wal': c.execute("pragma journal_mode=wal")
        if mode=='mem': c.execute("pragma journal_mode=memory")
        if mode=='excl': c.execute("pragma locking_mode=exclusive")
        if mode=='exclt': c.execute("pragma locking_mode=exclusive"); c.execute("begin"); c.execute("commit")
    if mode=='txn':
        c.execute("begin")
        for i in range(n): c.execute("select d from t where a=?",(i%5000,)).fetchall()
        c.execute("commit")
        el=None
    else:
        c.execute("select d from t where a=?",(1,)).fetchall()
        t0=time.perf_counter()
        for i in range(n): c.execute("select d from t where a=?",(i%5000,)).fetchall()
        el=(time.perf_counter()-t0)/n
    c.close(); return el
res={}
for name,path in (("fast",FAST),("slow",SLOW)):
    reps={}
    for mode in ("auto","txn","excl","wal","mem"):
        vals=[q(path,mode) for _ in range(3)]
        reps[mode]={} if vals[0] is None else round(statistics.median(vals)*1e6,1)
    c=sqlite3.connect("file:"+path+"?immutable=1",uri=True) if path==FAST else None
    if path==SLOW:
        vals=[q(path,'immutable',uri=True) for _ in range(3)]
        reps['immutable']=round(statistics.median(vals)*1e6,1)
    if path==FAST:
        vals=[q(path,'immutable',uri=True) for _ in range(3)]
        reps['immutable']=round(statistics.median(vals)*1e6,1)
    res[name]=reps
print(json.dumps(res,indent=1))
json.dump({"size_mb":sz,"res":res},open('r1.json','w'),indent=1)
