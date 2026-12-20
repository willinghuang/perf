import os,socket,time,json,ssl,statistics
HOST="chinasvip.com"; PORT=443; ip=os.environ.get("TARGET_IP") or socket.gethostbyname(HOST)
ctx=ssl.create_default_context()
def req(s,path="/"):
    s.sendall(b"GET %s HTTP/1.1\r\nHost: %s\r\nConnection: keep-alive\r\n\r\n"%(path.encode(),HOST.encode()))
    buf=b""
    while b"\r\n\r\n" not in buf: buf+=s.recv(8192)
    return buf
def fresh(n=6):
    ts=[]
    for _ in range(n):
        t0=time.perf_counter()
        s=ctx.wrap_socket(socket.create_connection((ip,PORT),timeout=5),server_hostname=HOST)
        req(s); s.close(); ts.append((time.perf_counter()-t0)*1e3)
    ts.sort(); return round(ts[len(ts)//2],2)
def reuse(n=6,per=8):
    vals=[]
    for _ in range(3):
        s=ctx.wrap_socket(socket.create_connection((ip,PORT),timeout=5),server_hostname=HOST)
        req(s)
        ts=[]
        for _ in range(per):
            t0=time.perf_counter(); req(s); ts.append((time.perf_counter()-t0)*1e3)
        vals+=ts; s.close()
    vals.sort(); return round(vals[len(vals)//2],2)
out={"fresh_total_ms":fresh(),"reuse_per_req_ms":reuse()}
out["setup_cost_ms"]=round(out["fresh_total_ms"]-out["reuse_per_req_ms"],2)
out["ratio"]=round(out["fresh_total_ms"]/out["reuse_per_req_ms"],2)
print(json.dumps(out)); json.dump(out,open("r4.json","w"),indent=1)
