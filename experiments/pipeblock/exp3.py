import os,time,json,fcntl,threading
r,w=os.pipe()
cap=fcntl.fcntl(w,1032)
# 慢消费者：每 10ms 读 1KB
pid=os.fork()
if pid==0:
    os.close(w); time.sleep(1.0)
    while True:
        d=os.read(r,1024)
        if not d: break
        time.sleep(0.01)
    os._exit(0)
os.close(r)
marks=[]; t0=time.perf_counter()
for i in range(200):
    b=time.perf_counter(); os.write(w,b'z'*1024); marks.append((i+1,(time.perf_counter()-b)*1000,(time.perf_counter()-t0)*1000))
os.close(w); os.waitpid(pid,0)
el=marks[-1][2]
slow=[m for m in marks if m[1]>20]
# 文件基线
tn=time.perf_counter()
with open('/home/user/.sdd/data/pipeblock/sink.log','wb') as f:
    for i in range(200):
        f.write(b'z'*1024)
file_el=(time.perf_counter()-tn)*1000
res={"pipe_sz":cap,"total_kb":200,"elapsed_ms":round(el,1),
 "writer_rps":round(200/(el/1000),1),"file_total_ms":round(file_el,2),
 "slow_writes":len(slow),"worst_stall_ms":round(max(m[1] for m in marks),1),
 "first_slow_kb":slow[0][0] if slow else None,
 "median_write_us_pipe":round(sorted(m[1] for m in marks)[100]*1000,1),
 "median_write_us_file":round(file_el/200*1000,1)}
json.dump(res,open('r1.json','w'),indent=1); print(json.dumps(res))
