import socket,time,sys,resource,json,threading
NOFILE=int(sys.argv[1]); USERS=int(sys.argv[2]); DUR=float(sys.argv[3]); RETRY=int(sys.argv[4])
resource.setrlimit(resource.RLIMIT_NOFILE,(NOFILE,NOFILE))
lock=threading.Lock(); lat=[]; errs={}; conn_ok=[0]; conn_fail=[0]; reqs=[0]
bar=threading.Barrier(USERS); t_end=[0]
def worker(_):
    bar.wait()
    s=None
    for k in range(RETRY+1):
        try:
            s=socket.create_connection(('127.0.0.1',18461),timeout=5); break
        except OSError as e:
            if k<RETRY: time.sleep(0.01)
    with lock:
        if s is None: conn_fail[0]+=1
        else: conn_ok[0]+=1
    if s is None: return
    local=[]
    while time.perf_counter()<t_end[0]:
        t0=time.perf_counter()
        try:
            s.sendall(b'GET / HTTP/1.1\r\nHost: x\r\n\r\n')
            buf=b''
            while b'\r\n\r\n' not in buf: buf+=s.recv(4096)
            hdr,rest=buf.split(b'\r\n\r\n',1)
            n=int([l.split(b': ')[1] for l in hdr.split(b'\r\n') if l.lower().startswith(b'content-length')][0])
            while len(rest)<n: rest+=s.recv(4096)
            local.append((time.perf_counter()-t0)*1000)
        except Exception as e:
            with lock: errs[type(e).__name__]=errs.get(type(e).__name__,0)+1
            break
    s.close()
    with lock:
        lat.extend(local); reqs[0]+=len(local)
t0=time.perf_counter(); t_end[0]=t0+DUR
ths=[threading.Thread(target=worker,args=(i,)) for i in range(USERS)]
[t.start() for t in ths]; [t.join() for t in ths]
el=time.perf_counter()-t0
lat.sort(); q=lambda p: lat[min(len(lat)-1,int(len(lat)*p))] if lat else None
print(json.dumps({"nofile":NOFILE,"users":USERS,"retry":RETRY,"conn_ok":conn_ok[0],"conn_fail":conn_fail[0],
 "reqs":reqs[0],"rps":round(reqs[0]/el,0),"err":errs,"p50":round(q(.5),2),"p95":round(q(.95),2),
 "p99":round(q(.99),2),"max":round(lat[-1],1)},ensure_ascii=False))
