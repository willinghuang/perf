import json,os,subprocess,time,signal,glob
D='/home/user/.sdd/data/proxycache'
def sh(c): return subprocess.run(c,shell=True,capture_output=True,text=True).stdout
def stop():
    for f in glob.glob(D+'/nginx_c*.pid'):
        try:
            pid=int(open(f).read().strip()); os.kill(pid,signal.SIGTERM); time.sleep(0.6)
        except Exception: pass
def start(v):
    subprocess.run(['nginx','-c',f'{D}/nginx_{v}.conf'],capture_output=True)
    time.sleep(0.8)
    return int(open(f'{D}/nginx_{v}.pid').read().strip())
def worker_pid(master):
    ch=open(f'/proc/{master}/task/{master}/children').read().split()
    for c in ch:
        try:
            if 'nginx' in open(f'/proc/{c}/comm').read(): return int(c)
        except Exception: pass
    raise SystemExit('no worker')
def cpu(pid):
    f=open(f'/proc/{pid}/stat').read().split()
    return (int(f[13])+int(f[14]))/os.sysconf('SC_CLK_TCK')
def client(path,conc=8,dur=5000,warm=1500):
    o=sh(f"taskset -c 1 node {D}/client.js '{path}' {conc} {dur} {warm}")
    return json.loads(o.strip().splitlines()[-1])
res=[]
cases=[('c1','直连','/data?id=1'),('c3','缓存HIT','/data?id=1'),('c3','缓存BYPASS','/data?id=1&nocache=1')]
stop()
for rep in range(1,6):
    for v,name,path in cases:
        stop()
        for d in glob.glob(f'{D}/cache/{v}/*'): shutil_rm=os.system(f'rm -rf {D}/cache/{v}/*')
        m=start(v); w=worker_pid(m)
        # 预热缓存
        for i in range(20): sh("curl -s -o /dev/null 'http://127.0.0.1:18099/data?id=1'")
        c0=cpu(w)
        r=client(path,8,5000,1500)
        c2_=cpu(w)
        r.update(variant=name,rep=rep,cpu_pct=round((c2_-c0)/6.5*100,1),
                 us_per_req=round((c2_-c0)/max(r["n"],1)*1e6,1))
        res.append(r); print(json.dumps(r,ensure_ascii=False))
stop()
json.dump(res,open(D+'/results.json','w'),indent=1)
