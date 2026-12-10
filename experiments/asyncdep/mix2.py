import subprocess,json,time
def probe(heavy,conc=4):
    bg=subprocess.Popen(["taskset","-c","1","node","client.js","/"+heavy,str(conc),"8000","1000"],stdout=subprocess.DEVNULL) if heavy!="idle" else None
    time.sleep(1.2)
    r=json.loads(subprocess.check_output(["taskset","-c","1","node","probe.js"]))
    time.sleep(0.9)
    if bg: bg.wait()
    print(heavy,r,flush=True); return {"case":heavy,**r}
res=[probe("idle"),probe("ab20"),probe("sb20"),probe("aa20"),probe("idle")]
json.dump(res,open("mix2.json","w"),ensure_ascii=False)
