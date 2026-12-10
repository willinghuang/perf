import sqlite3, os, time, json, statistics as st, shutil
BASE2='/home/user/.sdd/data/upsert/base2.db'
def build():
    if os.path.exists(BASE2): os.remove(BASE2)
    c=sqlite3.connect(BASE2); c.execute('pragma journal_mode=WAL')
    c.execute('create table u(id integer primary key autoincrement, uk text unique not null, v text not null, ts integer not null)')
    c.executemany('insert into u(uk,v,ts) values(?,?,?)',
        (('k%06d'%i, ('v%06d'%i).ljust(80,'x'), 1700000000+i) for i in range(100000)))
    c.commit(); c.close()
build()
OPS=[('k%06d'%i, ('w%06d'%i).ljust(80,'y'), 1800000000+i) for i in range(100000)]
def run(mode,rep):
    p='/home/user/.sdd/data/upsert/%s_rep_%d.db'%(mode,rep)
    for suf in ('','-wal','-shm'):
        if os.path.exists(p+suf): os.remove(p+suf)
    shutil.copy(BASE2,p)
    c=sqlite3.connect(p); c.execute('pragma journal_mode=WAL'); c.execute('pragma synchronous=NORMAL')
    t0=time.perf_counter()
    if mode=='replace':
        c.executemany('insert or replace into u(uk,v,ts) values(?,?,?)',OPS)
    else:
        c.executemany('insert into u(uk,v,ts) values(?,?,?) on conflict(uk) do update set v=excluded.v,ts=excluded.ts',OPS)
    c.commit(); dur=time.perf_counter()-t0
    t1=time.perf_counter()
    for i in range(0,100000,10):
        c.execute('select v from u where uk=?',('k%06d'%i,)).fetchone()
    q=(time.perf_counter()-t1)/10000*1e3
    pc=c.execute('pragma page_count').fetchone()[0]; fl=c.execute('pragma freelist_count').fetchone()[0]
    mx=c.execute('select max(id),count(*) from u').fetchone()
    c.close()
    for suf in ('-wal','-shm'):
        try: os.remove(p+suf)
        except OSError: pass
    return {'mode':mode,'rep':rep,'s':dur,'per_op_us':dur/100000*1e6,'q_ms':q,
            'size_mb':os.path.getsize(p)/1048576,'pages':pc,'freelist':fl,'maxid':mx[0],'cnt':mx[1]}
rows=[]
for rep in range(3):
    for mode in ('replace','upsert'):
        rows.append(run(mode,rep))
json.dump(rows,open('raw2.json','w'),indent=1)
for mode in ('replace','upsert'):
    sub=[r for r in rows if r['mode']==mode]
    print(mode,'s',round(st.median([r['s'] for r in sub]),3),'per_op_us',round(st.median([r['per_op_us'] for r in sub]),2),
          'q_ms',round(st.median([r['q_ms'] for r in sub]),4),'size',round(st.median([r['size_mb'] for r in sub]),2),
          'pages',sub[0]['pages'],'freelist',sub[0]['freelist'],'maxid',sub[0]['maxid'],'cnt',sub[0]['cnt'])
print('base2',round(os.path.getsize(BASE2)/1048576,2))
