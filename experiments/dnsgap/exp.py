import socket,struct,time,json,statistics,random,threading
NS=("100.96.0.2",53); HOST="chinasvip.com"
def qname(h):
    return b"".join(bytes([len(p)])+p.encode() for p in h.split("."))+b"\x00"
def dns_query(qtype,host=HOST,timeout=2):
    qid=random.randrange(65536)
    pkt=struct.pack(">HHHHHH",qid,0x0100,1,0,0,0)+qname(host)+struct.pack(">HH",qtype,1)
    s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM); s.settimeout(timeout)
    t0=time.perf_counter(); s.sendto(pkt,NS)
    while True:
        data,_=s.recvfrom(2048)
        if struct.unpack(">H",data[:2])[0]==qid: break
    el=(time.perf_counter()-t0)*1e3; s.close(); return el
def med(fn,n=30):
    ts=[fn() for _ in range(n)]; ts.sort(); return round(ts[len(ts)//2],3), round(ts[int(n*0.9)],3)
out={}
out["udp_A"]=med(lambda: dns_query(1))
out["udp_AAAA"]=med(lambda: dns_query(28))
def gai():
    t0=time.perf_counter(); socket.getaddrinfo(HOST,443,type=socket.SOCK_STREAM); return (time.perf_counter()-t0)*1e3
out["getaddrinfo"]=med(gai)
cache={HOST:socket.getaddrinfo(HOST,443,type=socket.SOCK_STREAM)}
out["cached_lookup"]=med(lambda: (cache[HOST], (time.perf_counter()))[1] and (time.perf_counter()-time.perf_counter())*1e3 + 0.0)
# 严格计缓存命中成本
def chit():
    t0=time.perf_counter(); cache[HOST]; return (time.perf_counter()-t0)*1e3
out["cached_lookup"]=med(chit)
json.dump(out,open("r1.json","w"),indent=1); print(out)
