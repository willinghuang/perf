import sqlite3,time,json,statistics
FAST='/tmp/h.db'; SLOW='/home/user/.sdd/data/dbfs/h.db'
def run(path):
    c=sqlite3.connect(path); c.execute("select d from t where a=?",(7,)).fetchall()
    def t(fn,n=50):
        ts=[]
        for _ in range(n):
            t0=time.perf_counter(); fn(); ts.append(time.perf_counter()-t0)
        ts.sort(); return round(ts[len(ts)//2]*1e6,1)
    same=t(lambda: c.execute("select d from t where a=?",(7,)).fetchall())
    rnd=t(lambda: c.execute("select d from t where a=?",(None,)) if False else None)
    ts=[]
    for i in range(50):
        t0=time.perf_counter(); c.execute("select d from t where a=?",(i*37%5000,)).fetchall(); ts.append(time.perf_counter()-t0)
    ts.sort(); rnd=round(ts[len(ts)//2]*1e6,1)
    c.close(); return {"same_key_us":same,"random_key_us":rnd}
out={"fast":run(FAST),"slow":run(SLOW)}
print(json.dumps(out)); json.dump(out,open('r5.json','w'),indent=1)
