import os,socket,time,json,ssl,statistics
HOST="chinasvip.com"; PORT=443; ip=os.environ.get("TARGET_IP") or socket.gethostbyname(HOST)
ctx=ssl.create_default_context()
def get_full(s):
    s.sendall(b"GET / HTTP/1.1\r\nHost: %s\r\nConnection: keep-alive\r\n\r\n"%HOST.encode())
    buf=b""
    while b"\r\n\r\n" not in buf: buf+=s.recv(65536)
    head,_,rest=buf.partition(b"\r\n\r\n")
    n=0
    for line in head.split(b"\r\n"):
        if line.lower().startswith(b"content-length:"): n=int(line.split(b":")[1])
    while len(rest)<n: rest+=s.recv(65536)
    return len(head)+n
def tls_handshake_only(n=10):
    ts=[]
    for _ in range(n):
        t0=time.perf_counter()
        s=ctx.wrap_socket(socket.create_connection((ip,PORT),timeout=5),server_hostname=HOST); s.close()
        ts.append((time.perf_counter()-t0)*1e3)
    ts.sort(); return round(ts[len(ts)//2],2)
def fresh_req(n=6):
    ts=[]
    for _ in range(n):
        t0=time.perf_counter()
        s=ctx.wrap_socket(socket.create_connection((ip,PORT),timeout=5),server_hostname=HOST)
        get_full(s); s.close(); ts.append((time.perf_counter()-t0)*1e3)
    ts.sort(); return round(ts[len(ts)//2],2)
def reuse_req(per=8):
    vals=[]
    for _ in range(3):
        s=ctx.wrap_socket(socket.create_connection((ip,PORT),timeout=5),server_hostname=HOST)
        get_full(s)
        for _ in range(per):
            t0=time.perf_counter(); get_full(s); vals.append((time.perf_counter()-t0)*1e3)
        s.close()
    vals.sort(); return round(vals[len(vals)//2],2)
out={"tls_handshake_ms":tls_handshake_only(),"fresh_req_ms":fresh_req(),"reuse_req_ms":reuse_req()}
out["setup_overhead_ms"]=round(out["fresh_req_ms"]-out["reuse_req_ms"],2)
out["ratio"]=round(out["fresh_req_ms"]/out["reuse_req_ms"],2)
print(json.dumps(out)); json.dump(out,open("r5.json","w"),indent=1)
