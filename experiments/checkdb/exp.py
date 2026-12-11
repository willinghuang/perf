import sqlite3, os, time, json, shutil, random, statistics
D='/home/user/.sdd/data/checkdb'
PS=4096
def rdvarint(buf,o):
    v=0
    for k in range(9):
        b=buf[o+k]
        if k==8: return (v<<8)|b, o+9
        v=(v<<7)|(b&0x7f)
        if not b&0x80: return v,o+k+1
    return v,o
def build(N,path):
    random.seed(N)
    for suf in ('','-wal','-shm'):
        if os.path.exists(path+suf): os.remove(path+suf)
    c=sqlite3.connect(path); c.execute('pragma journal_mode=wal'); c.execute('pragma synchronous=normal')
    c.execute('create table tasks(id integer primary key,user_id integer,status integer,created_at integer,title text)')
    rows=[]
    for i in range(1,N+1):
        rows.append((i,random.randrange(1,5000),0 if random.random()<0.02 else 1,i,'x'*40))
        if len(rows)==20000: c.executemany('insert into tasks values(?,?,?,?,?)',rows); c.commit(); rows=[]
    if rows: c.executemany('insert into tasks values(?,?,?,?,?)',rows); c.commit()
    c.execute('create index ix_s on tasks(status,created_at)'); c.commit()
    c.execute('pragma wal_checkpoint(truncate)'); c.close()
def timed(c,sql,reps):
    ts=[];res=None
    for _ in range(reps):
        t=time.perf_counter(); res=c.execute(sql).fetchall(); ts.append(time.perf_counter()-t)
    return round(statistics.median(ts),3),res
def corrupt(path):
    con=sqlite3.connect(path)
    leaf=con.execute("select pageno from dbstat where name='ix_s' and pagetype='leaf' order by pageno limit 1").fetchone()[0]
    con.close()
    with open(path,'r+b') as f:
        f.seek((leaf-1)*PS); page=bytearray(f.read(PS))
        cptr=int.from_bytes(page[100:102],'big')
        plen,o=rdvarint(page,cptr); rowid,o2=rdvarint(page,o+plen)
        page[o2]=page[o2]^0x01
        f.seek((leaf-1)*PS); f.write(page)
    return leaf,rowid
out={}
for N in (300_000, 600_000, 1_200_000):
    p=f'{D}/t{N}.db'; build(N,p)
    c=sqlite3.connect(p)
    q_ms,q_res=timed(c,'pragma quick_check',5); i_ms,i_res=timed(c,'pragma integrity_check',5)
    cnt=c.execute('select count(*) from tasks where status=0').fetchone()[0]
    plan=' | '.join(x[3] for x in c.execute('explain query plan select count(*) from tasks where status=0'))
    size=os.path.getsize(p); pages=c.execute('pragma page_count').fetchone()[0]; c.close()
    key=f'N{N}'
    out[key]={'rows':N,'size':size,'pages':pages,'clean':{'quick_s':q_ms,'integ_s':i_ms,'count':cnt,'plan':plan}}
    shutil.copy(p,p+'.clean')
    leaf,rowid=corrupt(p)
    c=sqlite3.connect(p)
    q2_ms,q2_res=timed(c,'pragma quick_check',3); i2_ms,i2_res=timed(c,'pragma integrity_check',3)
    cnt2=c.execute('select count(*) from tasks where status=0').fetchone()[0]
    c.close()
    out[key]['broken']={'leaf_page':leaf,'flipped_rowid':rowid,'quick_s':q2_ms,'quick_res':[r[0] for r in q2_res][:2],
                        'integ_s':i2_ms,'integ_hits':[r[0] for r in i2_res][:5],'integ_n':len(i2_res),'count':cnt2}
json.dump(out,open(f'{D}/r1.json','w'),ensure_ascii=False,indent=1)
print(json.dumps(out,ensure_ascii=False,indent=1))