import sqlite3, os, time, json, statistics as st, shutil
BASE2='/home/user/.sdd/data/upsert/base2.db'
def one(mode,rep):
    p='/home/user/.sdd/data/upsert/round_%s_%d.db'%(mode,rep)
    for suf in ('','-wal','-shm'):
        if os.path.exists(p+suf): os.remove(p+suf)
    shutil.copy(BASE2,p)
    c=sqlite3.connect(p); c.execute('pragma journal_mode=WAL'); c.execute('pragma synchronous=NORMAL')
    hist=[]
    for rnd in range(1,6):
        ops=[('k%06d'%i, ('w%d%06d'%(rnd,i)).ljust(80,'y'), 1800000000+i) for i in range(100000)]
        t0=time.perf_counter()
        if mode=='replace':
            c.executemany('insert or replace into u(uk,v,ts) values(?,?,?)',ops)
        else:
            c.executemany('insert into u(uk,v,ts) values(?,?,?) on conflict(uk) do update set v=excluded.v,ts=excluded.ts',ops)
        c.commit(); dur=time.perf_counter()-t0
        t1=time.perf_counter()
        for i in range(0,100000,10):
            c.execute('select v from u where uk=?',('k%06d'%i,)).fetchone()
        q=(time.perf_counter()-t1)/10000*1e3
        size=os.path.getsize(p)/1048576
        pc=c.execute('pragma page_count').fetchone()[0]
        fl=c.execute('pragma freelist_count').fetchone()[0]
        mx=c.execute('select max(id) from u').fetchone()[0]
        hist.append({'round':rnd,'s':dur,'per_op_us':dur/100000*1e6,'q_ms':q,'size_mb':size,
                     'pages':pc,'freelist':fl,'maxid':mx})
    c.close()
    for suf in ('-wal','-shm'):
        try: os.remove(p+suf)
        except OSError: pass
    return {'mode':mode,'rep':rep,'hist':hist}
rows=[]
for rep in range(3):
    for mode in ('replace','upsert'):
        rows.append(one(mode,rep))
json.dump(rows,open('raw3.json','w'),indent=1)
for mode in ('replace','upsert'):
    sub=[r for r in rows if r['mode']==mode]
    for rnd in range(1,6):
        hs=[r['hist'][rnd-1] for r in sub]
        print(mode,'round',rnd,'per_op_us',round(st.median([h['per_op_us'] for h in hs]),2),
              'q_ms',round(st.median([h['q_ms'] for h in hs]),4),
              'size',round(st.median([h['size_mb'] for h in hs]),2),
              'pages',hs[0]['pages'],'fl',hs[0]['freelist'],'maxid',hs[0]['maxid'])
