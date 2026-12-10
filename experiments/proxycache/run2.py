import json,os,subprocess,time,signal,glob
D='/home/user/.sdd/data/proxycache'
def sh(c): return subprocess.run(c,shell=True,capture_output=True,text=True).stdout
def stop():
    for f in glob.glob(D+'/nginx_c*.pid'):
        try:
            pid=int(open(f).read().strip()); os.kill(pid,signal.SIGTERM); time.sleep(0.6)
        except Exception: pass
def start(v):
    subprocess.run(['nginx','-c',f'{D}/nginx_{v}.conf'],capture_output=True); time.sleep(0.8)
    return int(open(f'{D}/nginx_{v}.pid').read().strip())
def worker(master):
    for c in open(f'/proc/{master}/task/{master}/children').read().split():
        try:
            if 'nginx' in open(f'/proc/{c}/comm').read(): return int(c)
        except Exception: pass
    raise SystemExit('no worker')
def cpu(p):
    f=open(f'/proc/{p}/stat').read().split(); return (int(f[13])+int(f[14]))/os.sysconf('SC_CLK_TCK')
while not os.path.exists(D+'/results.json'): time.sleep(3)
stop()
res=[]
for rep in range(1,6):
    stop(); os.system('rm -rf /dev/shm/pc4/*')
    m=start('c4'); w=worker(m)
    for i in range(20): sh("curl -s -o /dev/null 'http://127.0.0.1:18099/data?id=1'")
    c0=cpu(w)
    o=json.loads(sh(f"taskset -c 1 node {D}/client.js '/data?id=1' 8 5000 1500").strip().splitlines()[-1])
    c1=cpu(w)
    o.update(variant='缓存HIT-shm',rep=rep,cpu_pct=round((c1-c0)/6.5*100,1),us_per_req=round((c1-c0)/max(o['n'],1)*1e6,1))
    res.append(o); print(json.dumps(o,ensure_ascii=False))
json.dump(res,open(D+'/results_shm.json','w'),indent=1)
# 错键验证：key=$uri vs key=$request_uri
wk={}
for v in ['c2','c3']:
    stop(); os.system(f'rm -rf {D}/cache/{v}/*')
    if v=='c4': pass
    m=start(v); time.sleep(0.5)
    sh("curl -s -o /dev/null 'http://127.0.0.1:18099/data?id=1'")
    rows=[]
    for i in [2,3,5,8,9]:
        body=sh(f"curl -s 'http://127.0.0.1:18099/data?id={i}' | head -c 200")
        hdr=sh(f"curl -s -D- -o /dev/null 'http://127.0.0.1:18099/data?id={i}' | grep -i x-cache-status")
        rows.append({'id':i,'body_head':body[:80],'x_cache':hdr.strip()})
    wk[v]=rows; print(v,json.dumps(rows,ensure_ascii=False)[:400])
stop()
json.dump(wk,open(D+'/wrongkey.json','w'),indent=1)
