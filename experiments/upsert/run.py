import sqlite3, os, time, json, statistics as st, shutil, random

BASE='/home/user/.sdd/data/upsert/base.db'
def build():
    if os.path.exists(BASE): os.remove(BASE)
    c=sqlite3.connect(BASE); c.execute('pragma journal_mode=WAL')
    c.execute('create table t(id integer primary key, k integer not null, v text not null, ts integer not null)')
    c.executemany('insert into t(id,k,v,ts) values(?,?,?,?)',
        ((i, i%1000, ('v%06d'%i).ljust(80,'x'), 1700000000+i) for i in range(100000)))
    c.execute('create index idx_k on t(k)')
    c.commit(); c.close()
build()

OPS=[(i, (i*7)%1000, ('w%06d'%i).ljust(80,'y'), 1800000000+i) for i in range(100000)]

def run(mode, rep):
    p='/home/user/.sdd/data/upsert/%s_%d.db'%(mode,rep)
    for suf in ('','-wal','-shm'):
        if os.path.exists(p+suf): os.remove(p+suf)
    shutil.copy(BASE,p)
    c=sqlite3.connect(p); c.execute('pragma journal_mode=WAL'); c.execute('pragma synchronous=NORMAL')
    t0=time.perf_counter()
    if mode=='replace':
        c.executemany('insert or replace into t(id,k,v,ts) values(?,?,?,?)',OPS)
    elif mode=='upsert':
        c.executemany('insert into t(id,k,v,ts) values(?,?,?,?) on conflict(id) do update set k=excluded.k,v=excluded.v,ts=excluded.ts',OPS)
    else:
        c.executemany('update t set k=?,v=?,ts=? where id=?',[(o[1],o[2],o[3],o[0]) for o in OPS])
    c.commit()
    dur=time.perf_counter()-t0
    # 再跑一次点查延迟
    t1=time.perf_counter()
    for i in range(0,100000,10):
        c.execute('select v from t where id=?',(i,)).fetchone()
    q=time.perf_counter()-t1
    pc=c.execute('pragma page_count').fetchone()[0]
    fl=c.execute('pragma freelist_count').fetchone()[0]
    c.close()
    for suf in ('-wal','-shm'):
        try: os.remove(p+suf)
        except OSError: pass
    return {'mode':mode,'rep':rep,'upsert_s':dur,'per_op_us':dur/100000*1e6,
            'point_q_ms':q/10000*1e3,'size_mb':os.path.getsize(p)/1048576,
            'page_count':pc,'freelist':fl}

rows=[]
for rep in range(3):
    for mode in ('replace','upsert','update'):
        rows.append(run(mode,rep))
json.dump(rows,open('raw.json','w'),indent=1)
for mode in ('replace','upsert','update'):
    sub=[r for r in rows if r['mode']==mode]
    print(mode, 'upsert_s med', round(st.median([r['upsert_s'] for r in sub]),3),
          'per_op_us', round(st.median([r['per_op_us'] for r in sub]),2),
          'q_ms', round(st.median([r['point_q_ms'] for r in sub]),3),
          'size', round(st.median([r['size_mb'] for r in sub]),2),
          'pages', sub[0]['page_count'], 'freelist', sub[0]['freelist'])
print('base size', round(os.path.getsize(BASE)/1048576,2))
