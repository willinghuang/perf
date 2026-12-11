import subprocess, json, statistics
CFG=[(4096,400,0),(256,400,0),(256,400,3),(256,200,0),(256,800,0),(256,1600,0),(1024,400,0)]
out=[]
for nf,u,r in CFG:
    rs=[]
    for i in range(3):
        p=subprocess.run(["taskset","-c","1","/opt/python3.12/bin/python3","cli3.py",str(nf),str(u),"6",str(r)],
                         capture_output=True,text=True,cwd="/home/user/.sdd/data/fdlimit")
        rs.append(json.loads(p.stdout.strip().splitlines()[-1]))
    med=lambda k: statistics.median([x[k] for x in rs])
    out.append({"nofile":nf,"users":u,"retry":r,"conn_ok":med("conn_ok"),"conn_fail":med("conn_fail"),
        "rps":round(med("rps"),0),"p50":round(med("p50"),2),"p95":round(med("p95"),2),
        "p99":round(med("p99"),2),"max":round(med("max"),1),
        "rps_per_conn":round(med("rps")/med("conn_ok"),1),"runs":rs})
    print(json.dumps(out[-1],ensure_ascii=False),flush=True)
json.dump(out,open("r1.json","w"),ensure_ascii=False,indent=1)
