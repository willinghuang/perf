import os,socket,time,json,ssl,statistics
HOST="chinasvip.com"; PORT=443; ip=os.environ.get("TARGET_IP") or socket.gethostbyname(HOST)
out={}
# 缓存命中单价：100 万次字典命中
cache={HOST:(ip,PORT)}
t0=time.perf_counter()
for _ in range(1000000): cache[HOST]
out["cache_hit_us"]=round((time.perf_counter()-t0)/1000000*1e6,4)
# 累计曲线 A：每次重新解析+连接+发一个小请求（纯 TCP，无 TLS）
def short_conn_reqs(n=20):
    ts=[]
    for _ in range(n):
        t0=time.perf_counter()
        s=socket.create_connection((socket.getaddrinfo(HOST,PORT,type=socket.SOCK_STREAM)[0][4][0],PORT),timeout=5)
        s.sendall(b"GET /health HTTP/1.0\r\nHost: %s\r\n\r\n"%HOST.encode())
        while s.recv(4096): pass
        s.close(); ts.append((time.perf_counter()-t0)*1e3)
    return ts
def keepalive_reqs(n=20):
    ctx=ssl.create_default_context()
    s=ctx.wrap_socket(socket.create_connection((ip,PORT),timeout=5),server_hostname=HOST)
    ts=[]
    for _ in range(n):
        t0=time.perf_counter()
        s.sendall(b"GET / HTTP/1.1\r\nHost: %s\r\nConnection: keep-alive\r\n\r\n"%HOST.encode())
        buf=b""
        while b"\r\n\r\n" not in buf: buf+=s.recv(4096)
        ts.append((time.perf_counter()-t0)*1e3)
        # 读完 body 简化：直接断
        s.close(); return ts
    return ts
a=[short_conn_reqs() for _ in range(3)][0]
out["short_req_ms"]=[round(x,2) for x in a]
out["short_total_ms"]=round(sum(a),1)
# TLS 首连 vs 复用（单请求）
def tls_fresh(n=5):
    ctx=ssl.create_default_context(); ts=[]
    for _ in range(n):
        t0=time.perf_counter()
        s=ctx.wrap_socket(socket.create_connection((ip,PORT),timeout=5),server_hostname=HOST)
        s.sendall(b"HEAD / HTTP/1.1\r\nHost: %s\r\nConnection: close\r\n\r\n"%HOST.encode())
        s.recv(4096); s.close(); ts.append((time.perf_counter()-t0)*1e3)
    ts.sort(); return round(ts[len(ts)//2],2)
out["tls_fresh_ms"]=tls_fresh()
json.dump(out,open("r3.json","w"),indent=1); print(json.dumps(out,indent=1)[:1200])
