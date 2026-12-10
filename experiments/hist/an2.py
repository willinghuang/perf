import json,math,statistics as st
QS=[0.5,0.9,0.99,0.999]
def load(f):
    us=[];ms=[]
    for l in open(f):
        a,b=l.strip().split(','); us.append(float(a)); ms.append(float(b))
    return us,ms
def q(s,p):
    i=min(len(s)-1,max(0,math.ceil(p*len(s))-1)); return s[i]
def hist_q(s,w,p):
    c={}
    for v in s: k=math.floor(v/w); c[k]=c.get(k,0)+1
    t=p*len(s); acc=0
    for k in sorted(c):
        acc+=c[k]
        if acc>=t: return (k+1)*w
    return (max(c)+1)*w
res={}
for c in (1,8,64):
    us,ms=load('run_c%d.csv'%c)
    us.sort(); ms.sort()
    rps=len(us)/((max(us)+min(us))/1000.0)
    ex={p:q(us,p) for p in QS}
    h={}
    for w in (1,10,100,1000,10000,50000):
        h[w]={p:hist_q(us,float(w),p) for p in QS}
    ex_ms={p:q(ms,p) for p in QS}
    res[c]={'n':len(us),'exact':ex,'hist':h,'exact_ms_clock':ex_ms,
            'min':us[0],'p25':q(us,0.25),'max':us[-1],'mean':st.mean(us)}
json.dump(res,open('result2.json','w'),indent=1)
for c,v in res.items():
    print('c=%d n=%d mean=%.0f min=%.1f max=%.1f'%(c,v['n'],v['mean'],v['min'],v['max']))
    print('  exact',{p:round(x) for p,x in v['exact'].items()})
    for w,h in v['hist'].items():
        print('  w=%6d'%w,{p:int(x) for p,x in h.items()},'err_p50=%.2fx err_p999=%.2fx'%(h[0.5]/v['exact'][0.5],h[0.999]/v['exact'][0.999]))
    print('  ms时钟',{p:int(x) for p,x in v['exact_ms_clock'].items()})
