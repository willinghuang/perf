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
# 1) open+read+close 成本对比
openstat={}
for tag,path in [('hpvs',D+'/cache/probe.bin'),('shm','/dev/shm/probe.bin')]:
    data=os.urandom(262144); fd=os.open(path,os.O_CREAT|os.O_WRONLY,0o644); os.write(fd,data); os.close(fd)
    ts=[]
    for _ in range(300):
        t=time.perf_counter()
        fd=os.open(path,os.O_RDONLY); os.read(fd,262144); os.close(fd)
        ts.append((time.perf_counter()-t)*1e6)
    ts.sort(); openstat[tag]={'p50_us':round(ts[len(ts)//2],1),'p99_us':round(ts[int(len(ts)*0.99)],1)}
print(json.dumps(openstat))
json.dump(openstat,open(D+'/openstat.json','w'),indent=1)
# 2) 缓存键：不同 id 的条目数与内容正确性
ids=list(range(1,25)); out={}
for v in ['c2','c3']:
    stop(); sh(f'rm -rf {D}/cache/{v}/*'); start(v)
    qids=[]
    for i in ids:
        b=sh(f"curl -s 'http://127.0.0.1:18099/data?id={i}'")
        try: qids.append(json.loads(b)['qid'])
        except Exception: qids.append(-1)
    files=sh(f'find {D}/cache/{v} -type f | wc -l').strip()
    out[v]={'ids':ids,'qid':qids,'distinct_qid':len(set(qids)),'cache_files':int(files)}
    print(v,out[v]['distinct_qid'],out[v]['cache_files'])
json.dump(out,open(D+'/keytest.json','w'),indent=1)
stop()
