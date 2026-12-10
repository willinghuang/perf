import subprocess, time, json
def read_stat():
    with open('/proc/stat') as f: p=f.readline().split()
    v=[int(x) for x in p[1:]]
    idle=v[3]+(v[4] if len(v)>4 else 0)
    return sum(v),idle
spikes=[]
for width in (0.05,0.1,0.2,0.5,1.0,2.0):
    for rep in range(3):
        pre=read_stat()
        tt0=time.time()
        ps=[subprocess.Popen(['/opt/python3.12/bin/python3','-c',
             'import time\ns=time.time()\nwhile time.time()-s<'+str(round(width,3))+': pass'],
             stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL) for _ in range(2)]
        rec=[]
        while time.time()-tt0 < width+2.6:
            rec.append((time.time()-tt0,)+read_stat())
            time.sleep(0.005)
        for p in ps: p.wait()
        spikes.append({'width':width,'rep':rep,'pre':list(pre),'rec':rec})
json.dump(spikes,open('spikes2.json','w'))
print('ok',len(spikes))
