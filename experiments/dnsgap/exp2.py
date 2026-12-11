import socket,time,json,statistics,threading
HOST="chinasvip.com"; PORT=443
def one_dns_connect():
    t0=time.perf_counter()
    infos=socket.getaddrinfo(HOST,PORT,type=socket.SOCK_STREAM)
    ip=infos[0][4][0]
    s=socket.socket(); s.settimeout(5); s.connect((ip,PORT)); s.close()
    return (time.perf_counter()-t0)*1e3, ip
ip=socket.getaddrinfo(HOST,PORT,type=socket.SOCK_STREAM)[0][4][0]
def one_connect():
    t0=time.perf_counter(); s=socket.socket(); s.settimeout(5); s.connect((ip,PORT)); s.close(); return (time.perf_counter()-t0)*1e3
def one_dns_only():
    t0=time.perf_counter(); socket.getaddrinfo(HOST,PORT,type=socket.SOCK_STREAM); return (time.perf_counter()-t0)*1e3
def suite(fn,n=60):
    ts=[fn() for _ in range(n)]; ts.sort()
    return {"median":round(ts[len(ts)//2],2),"p90":round(ts[int(n*0.9)],2),"sum":round(sum(ts),1)}
res={"ip":ip}
res["dns_plus_connect"]=suite(lambda: one_dns_connect()[0])
res["connect_only"]=suite(one_connect)
res["dns_only"]=suite(one_dns_only)
# 并发解析吞吐：16 线程各解析 50 次
def worker(n,out,i):
    t0=time.perf_counter()
    for _ in range(n): socket.getaddrinfo(HOST,PORT,type=socket.SOCK_STREAM)
    out[i]=n/(time.perf_counter()-t0)
for th in (1,8,16):
    out=[0.0]*th; ths=[threading.Thread(target=worker,args=(40,out,i)) for i in range(th)]
    t0=time.perf_counter()
    for t in ths: t.start()
    for t in ths: t.join()
    res[f"lookups_per_s_{th}thread"]=round(sum(out),1)
# keep-alive 复用：一条连接连续 10 个 HEAD 请求（TLS）
import ssl
def keepalive(n=10):
    ctx=ssl.create_default_context()
    t0=time.perf_counter()
    s=ctx.wrap_socket(socket.create_connection((ip,PORT),timeout=5),server_hostname=HOST)
    for _ in range(n):
        s.sendall(b"HEAD / HTTP/1.1\r\nHost: %s\r\nConnection: keep-alive\r\n\r\n"%HOST.encode())
        buf=b""
        while b"\r\n\r\n" not in buf: buf+=s.recv(4096)
    s.close(); return (time.perf_counter()-t0)*1e3/n
res["keepalive_ms_per_req"]=round(statistics.median([keepalive() for _ in range(3)]),2)
json.dump(res,open("r2.json","w"),indent=1); print(json.dumps(res,indent=1))
