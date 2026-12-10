import sqlite3, os, json, time, statistics as st
def build(p):
    for suf in ('','-wal','-shm'):
        if os.path.exists(p+suf): os.remove(p+suf)
    c=sqlite3.connect(p); c.execute('pragma journal_mode=WAL'); c.execute('pragma foreign_keys=on')
    c.execute('create table u(id integer primary key autoincrement, uk text unique not null, v text not null)')
    c.execute('create table child(id integer primary key, uk text not null references u(uk) on delete cascade, note text)')
    c.executemany('insert into u(uk,v) values(?,?)',(('k%06d'%i,'v') for i in range(20000)))
    c.executemany('insert into child(uk,note) values(?,?)',(('k%06d'%(i//3),'n%d'%i) for i in range(60000)))
    c.commit(); c.close()
res=[]
for mode in ('replace','upsert'):
    for rep in range(3):
        p='/home/user/.sdd/data/upsert/fk2_%s_%d.db'%(mode,rep)
        build(p); c=sqlite3.connect(p); c.execute('pragma journal_mode=WAL'); c.execute('pragma foreign_keys=on')
        before=c.execute('select count(*) from child').fetchone()[0]
        ops=[('k%06d'%i,'w') for i in range(10000)]
        t0=time.perf_counter()
        with c:
            if mode=='replace':
                c.executemany('insert or replace into u(uk,v) values(?,?)',ops)
            else:
                c.executemany('insert into u(uk,v) values(?,?) on conflict(uk) do update set v=excluded.v',ops)
        dur=time.perf_counter()-t0
        after=c.execute('select count(*) from child').fetchone()[0]
        mx=c.execute('select max(id) from u').fetchone()[0]
        res.append({'mode':mode,'rep':rep,'s':dur,'before':before,'after':after,'maxid':mx})
        c.close()
        for suf in ('-wal','-shm',''):
            try: os.remove(p+suf)
            except OSError: pass
json.dump(res,open('fk_reps.json','w'),indent=1)
for mode in ('replace','upsert'):
    sub=[r for r in res if r['mode']==mode]
    print(mode,'median_s',round(st.median([r['s'] for r in sub]),3),
          'runs',[round(r['s'],3) for r in sub],
          'after',[r['after'] for r in sub],'maxid',[r['maxid'] for r in sub])
