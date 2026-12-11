import os,time,json
r,w=os.pipe()
pid=os.fork()
if pid==0:
    os.close(r)
    try:
        os.write(w,b'q'*(1<<20))   # 无读端，1MB
        os._exit(0)
    except Exception:
        os._exit(1)
os.close(w); time.sleep(0.5)
st=open(f'/proc/{pid}/stat').read().split()
d={"pid":pid,"state":st[2],"wchan":open(f'/proc/{pid}/wchan').read().strip(),
   "utime_ticks":st[13],"stime_ticks":st[14],
   "ctxt_voluntary":None,"pipe_sz":65536}
for l in open(f'/proc/{pid}/status'):
    if l.startswith('voluntary_ctxt_switches'): d["ctxt_voluntary"]=l.split(':')[1].strip()
print(json.dumps(d))
os.kill(pid,9); os.waitpid(pid,0)
json.dump(d,open('r2.json','w'),indent=1)
