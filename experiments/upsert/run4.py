import sqlite3, os, json, time
def build(p):
    if os.path.exists(p): os.remove(p)
    c=sqlite3.connect(p)
    c.execute('pragma foreign_keys=on')
    c.execute('create table u(id integer primary key autoincrement, uk text unique not null, v text not null)')
    c.execute('create table child(id integer primary key, uk text not null references u(uk) on delete cascade, note text)')
    c.executemany('insert into u(uk,v) values(?,?)',(('k%06d'%i,'v') for i in range(20000)))
    c.executemany('insert into child(uk,note) values(?,?)',
        (('k%06d'%(i//3),'n%d'%i) for i in range(60000)))
    c.commit()
    return c
out={}
for mode in ('replace','upsert'):
    p='/home/user/.sdd/data/upsert/fk_%s.db'%mode
    c=build(p)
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
    out[mode]={'child_before':before,'child_after':after,'s':round(dur,3),'maxid':mx}
    c.close()
# 触发器：统计 update 与 delete 触发次数
p='/home/user/.sdd/data/upsert/trg.db'
if os.path.exists(p): os.remove(p)
c=sqlite3.connect(p)
c.execute('create table u(id integer primary key autoincrement, uk text unique not null, v text not null)')
c.execute('create table log(kind text)')
c.execute('create trigger t_del after delete on u begin insert into log values("delete"); end')
c.execute('create trigger t_upd after update on u begin insert into log values("update"); end')
c.execute('create trigger t_ins after insert on u begin insert into log values("insert"); end')
c.executemany('insert into u(uk,v) values(?,?)',(('k%06d'%i,'v') for i in range(1000)))
c.commit(); c.execute('delete from log'); c.commit()
with c:
    c.executemany('insert or replace into u(uk,v) values(?,?)',[('k%06d'%i,'w') for i in range(1000)])
rows=c.execute('select kind,count(*) from log group by kind').fetchall()
out['triggers_replace']=dict(rows)
c.execute('delete from log'); c.commit()
with c:
    c.executemany('insert into u(uk,v) values(?,?) on conflict(uk) do update set v=excluded.v',[('k%06d'%i,'x') for i in range(1000)])
out['triggers_upsert']=dict(c.execute('select kind,count(*) from log group by kind').fetchall())
c.close()
json.dump(out,open('fk.json','w'),indent=1)
print(json.dumps(out,indent=1))
