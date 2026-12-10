import json, sys, time, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs
N=int(sys.argv[1]) if len(sys.argv)>1 else 256*1024
BODY={}
def body(i):
    if i not in BODY:
        recs=[]
        k=0
        while len(json.dumps(recs))<N:
            k+=1
            recs.append({"id":i*1000+k,"name":"item-%d-%d"%(i,k),"v":k*1.7})
        BODY[i]=json.dumps({"qid":i,"items":recs}).encode()
    return BODY[i]
LOG=open('/home/user/.sdd/data/proxycache/upstream.log','w',buffering=1)
cnt={'n':0}; lock=threading.Lock()
class H(BaseHTTPRequestHandler):
    protocol_version='HTTP/1.1'
    def log_message(self,*a): pass
    def do_GET(self):
        u=urlparse(self.path); q=parse_qs(u.query); i=int(q.get('id',['0'])[0])
        b=body(i)
        with lock:
            cnt['n']+=1; n=cnt['n']
        t=time.time()
        self.send_response(200)
        self.send_header('Content-Type','application/json')
        self.send_header('Content-Length',str(len(b)))
        self.end_headers()
        self.wfile.write(b)
        LOG.write(json.dumps({"n":n,"t":round(t,4),"id":i,"bytes":len(b)})+"\n")
srv=ThreadingHTTPServer(('127.0.0.1',19001),H); srv.daemon_threads=True
print("upstream ready",file=sys.stderr); srv.serve_forever()
