import json, statistics as st
D=json.load(open('step.json')); S=D['samples']
def util(win):
    out=[]
    for i in range(len(S)):
        t=S[i][0]; j=i
        while j>0 and S[j][0]>t-win: j-=1
        dtot=S[i][1]-S[j][1]; didl=S[i][2]-S[j][2]
        if dtot>0: out.append((t,1-didl/dtot))
    return out
res={}
# 采样间隔统计
ivs=[S[i][0]-S[i-1][0] for i in range(1,len(S))]
idle_ivs=[ivs[i] for i in range(len(ivs)) if S[i+1][0]<8 or S[i+1][0]>50]
load_ivs=[ivs[i] for i in range(len(ivs)) if 10<S[i+1][0]<46]
res['cadence_idle_ms']=round(st.median(idle_ivs)*1000,1)
res['cadence_load_ms']=round(st.median(load_ivs)*1000,1)
res['cadence_load_max_ms']=round(max(load_ivs)*1000,1)
def at(t):
    return min(S,key=lambda r:abs(r[0]-t))
cum=lambda tot,idl:1-idl/tot
res['cum_t5']=round(cum(at(5)[1],at(5)[2]),4)
res['cum_t47']=round(cum(at(47)[1],at(47)[2]),4)
res['cum_t54']=round(cum(at(54)[1],at(54)[2]),4)
res['cum_delta_pp']=round((res['cum_t47']-res['cum_t5'])*100,2)
for w in (0.1,1.0,5.0,10.0):
    u=util(w); seg=[v for t,v in u if 12<t<44]
    res['win'+str(w)]={'load_mean':round(st.mean(seg),4),'max':round(max(seg),4) if seg else None}
    res['win'+str(w)]['at12']=round([v for t,v in u if t>=12][0],4) if any(t>=12 for t,v in u) else None
# 尖峰（时间加权窗口）
sp=[]
for item in json.load(open('spikes.json')):
    rec=item['rec']; pts=[(item['pre'][0],item['pre'][1])]+[(r[1],r[2]) for r in rec]
    ts=[0.0]+[r[0] for r in rec]
    row={'width':item['width'],'rep':item['rep']}
    seg=[]
    for T in (0.1,0.5,1.0):
        best=0
        for i in range(1,len(pts)):
            j=i
            while j>0 and ts[i]-ts[j]<T: j-=1
            dtot=pts[i][0]-pts[j][0]; didl=pts[i][1]-pts[j][1]
            if dtot>0: best=max(best,1-didl/dtot)
        row['T'+str(T)]=round(best,4)
    sp.append(row)
for w in (0.05,0.1,0.2,0.5,1.0,2.0):
    sub=[r for r in sp if r['width']==w]
    res['spike_'+str(w)]={k:round(st.median([r[k] for r in sub]),4) for k in ('T0.1','T0.5','T1.0')}
json.dump(res,open('result.json','w'),indent=1)
print(json.dumps(res,indent=1))
