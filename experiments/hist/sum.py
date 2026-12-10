import json,math,collections
R=json.load(open('result2.json'))
for c in ('1','8','64'):
    us=[];ms=[]
    for l in open('run_c'+c+'.csv'):
        a,b=l.strip().split(',')
        us.append(float(a)); ms.append(float(b))
    us.sort()
    rps=len(us)/27.0
    cnt=collections.Counter(int(v) for v in ms)
    zero=cnt.get(0,0)/len(ms)
    print('并发 '+c+' n='+str(len(us))+' 吞吐约 '+str(round(rps))+' 次每秒  ms时钟0毫秒占比 '+str(round(zero,3)))
    for w in (1000,10000,50000):
        h=R[c]['hist'][str(w)]
        print('   桶宽'+str(w)+'  p50='+str(h['0.5'])+' p99='+str(h['0.99'])+' p999='+str(h['0.999']))
us2=sorted(float(l.split(',')[0]) for l in open('run_c1_b.csv'))
n=len(us2)
def q(s,p): return s[min(n-1,max(0,math.ceil(p*n)-1))]
def hq(s,w,p):
    cc={}
    for v in s:
        k=math.floor(v/w); cc[k]=cc.get(k,0)+1
    t=p*n; acc=0
    for k in sorted(cc):
        acc+=cc[k]
        if acc>=t: return (k+1)*w
print('c1复跑 n='+str(n)+' p50='+str(round(q(us2,0.5),1))+' p999='+str(round(q(us2,0.999),1))
      +' 1ms桶='+str(hq(us2,1000,0.5))+' 10ms桶='+str(hq(us2,10000,0.5))+' 50ms桶='+str(hq(us2,50000,0.5)))
us3=sorted(float(l.split(',')[0]) for l in open('run_c64_b.csv'))
m=len(us3)
def q3(p): return us3[min(m-1,max(0,math.ceil(p*m)-1))]
print('c64复跑 n='+str(m)+' p50='+str(round(q3(0.5),1))+' p999='+str(round(q3(0.999),1)))
