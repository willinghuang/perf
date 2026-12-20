import os,socket,ssl,time,json
HOST="chinasvip.com"; PORT=443; ip=os.environ.get("TARGET_IP") or socket.gethostbyname(HOST)
def hs(ver,n=9):
    ctx=ssl.create_default_context()
    if ver=="1.2":
        ctx.minimum_version=ssl.TLSVersion.TLSv1_2; ctx.maximum_version=ssl.TLSVersion.TLSv1_2
    elif ver=="1.3":
        ctx.minimum_version=ssl.TLSVersion.TLSv1_3; ctx.maximum_version=ssl.TLSVersion.TLSv1_3
    ts=[]
    for _ in range(n):
        t0=time.perf_counter()
        s=ctx.wrap_socket(socket.create_connection((ip,PORT),timeout=5),server_hostname=HOST)
        ts.append((time.perf_counter()-t0)*1e3); s.close()
    ts.sort(); return round(ts[len(ts)//2],2), ts[0]
out={v:hs(v) for v in ("1.2","1.3")}
print(out); json.dump(out,open("r6.json","w"),indent=1)
