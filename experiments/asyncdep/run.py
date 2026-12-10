import json,subprocess,time,os
import glob
cands=[]
for p in glob.glob('/proc/[0-9]*'):
    try: cl=open(p+'/cmdline','rb').read().decode(errors='ignore').replace('\x00',' ')
    except Exception: continue
    try: comm=open(p+'/comm').read().strip()
    except Exception: continue
    if comm=='python3' and '-m uvicorn' in cl and 'app:app' in cl: cands.append(int(p.split('/')[-1]))
pid=min(cands)
print("server pid",pid)
def cpu():
    f=open(f"/proc/{pid}/stat").read().rsplit(")",1)[1].split()
    return (int(f[11])+int(f[12]))/os.sysconf("SC_CLK_TCK")
cases=[("ab20","async def + time.sleep",8,20),("ab20","async def + time.sleep",16,20),
       ("sb20","def + time.sleep",8,20),("sb20","def + time.sleep",16,20),
       ("aa20","async def + await sleep",8,20),("aa20","async def + await sleep",16,20),
       ("at20","async def + 线程池",8,20),("at20","async def + 线程池",16,20),
       ("sb50","def + 50ms 阻塞",64,50),("at50","async + 50ms 线程池",64,50)]
out=[]
for path,name,conc,ms in cases:
    reps=[]
    for i in range(5):
        c0=cpu();t0=time.time()
        r=json.loads(subprocess.check_output(["taskset","-c","1","node","client.js","/"+path,str(conc),"6000","1500"]))
        wall=time.time()-t0;c1=cpu()
        r["cpu_pct"]=round((c1-c0)/wall*100,1);reps.append(r)
    med=lambda k:sorted(x[k] for x in reps)[2]
    row={"path":path,"name":name,"conc":conc,"delay_ms":ms,
         "rps":med("rps"),"p50":med("p50"),"p99":med("p99"),"max":med("max"),
         "cpu_pct":med("cpu_pct"),"rps_all":[x["rps"] for x in reps]}
    out.append(row);print(json.dumps(row,ensure_ascii=False),flush=True)
json.dump(out,open("results.json","w"),ensure_ascii=False,indent=1)
