import subprocess,json,time
def probe(path_heavy,conc=4,tag=""):
    bg=subprocess.Popen(["taskset","-c","1","node","client.js","/"+path_heavy,str(conc),"9000","1000"],stdout=subprocess.DEVNULL)
    time.sleep(1.5)
    lat=[]
    for _ in range(120):
        t=time.time()
        subprocess.run(["curl","-s","-o","/dev/null","http://127.0.0.1:8000/fast"],check=True)
        lat.append((time.time()-t)*1000)
    bg.wait()
    lat.sort(); q=lambda p: round(lat[int(p*len(lat))],2)
    print(tag or path_heavy, {"p50":q(.5),"p90":q(.9),"p99":q(.99),"max":round(lat[-1],2)})
    return {"case":path_heavy,"p50":q(.5),"p90":q(.9),"p99":q(.99),"max":round(lat[-1],2)}
res=[]
res.append(probe("idle",4,"无负载基线"))
res.append(probe("ab20",4))
res.append(probe("sb20",4))
res.append(probe("aa20",4))
json.dump(res,open("mix.json","w"),ensure_ascii=False)
