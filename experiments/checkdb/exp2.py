import sqlite3,json,os,time
D='/home/user/.sdd/data/checkdb'
out={}
c1=sqlite3.connect(f'{D}/t600000.db.clean'); clean=[r[0] for r in c1.execute('select id from tasks where status=0 order by created_at')]; c1.close()
c2=sqlite3.connect(f'{D}/t600000.db'); brk=[r[0] for r in c2.execute('select id from tasks where status=0 order by created_at')]; c2.close()
sc=set(clean); sb=set(brk)
out['diff']={'clean_rows':len(clean),'broken_rows':len(brk),'missing':sorted(sc-sb)[:10],'extra':sorted(sb-sc)[:10],
             'missing_n':len(sc-sb),'extra_n':len(sb-sc)}
ro=sqlite3.connect(f'file:{D}/t600000.db?mode=ro',uri=True)
t=time.perf_counter(); r=ro.execute('pragma integrity_check').fetchall(); out['ro_integ']={'n':len(r),'s':round(time.perf_counter()-t,3),'first':r[0][0] if r else None}
t=time.perf_counter(); r=ro.execute('pragma quick_check').fetchall(); out['ro_quick']={'res':r,'s':round(time.perf_counter()-t,3)}
ro.close()
json.dump(out,open(f'{D}/r2.json','w'),ensure_ascii=False,indent=1); print(json.dumps(out,ensure_ascii=False,indent=1))
