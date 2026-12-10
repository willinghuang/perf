import json, statistics as st
D=json.load(open('step.json')); S=D['samples']
uptime0=None
import os
# 自开机以来累计利用率（每个采样点）
tot0,idle0=S[0][1],S[0][2]
u0=1-(idle0/tot0)
rows=[]
for i in range(1,len(S)):
    t,tot,idl=S[i]
    cum=1-idl/tot                       # 自开机以来平均
    dtot=tot-S[i-1][1]; didl=idl-S[i-1][2]
    inst=1-didl/dtot if dtot>0 else None
    rows.append((t,cum,inst))
# 定义区间负载真值：8..48 秒满打2核
def interval_avg(T):
    out=[]
    for i,(t,cum,inst) in enumerate(rows):
        j=i
        while j>0 and rows[j][0]>t-T: j-=1
        dtot=rows[i][1] and (S[i+1][1]-S[j][1]); didl=S[i+1][2]-S[j][2]
        out.append((t, 1-didl/dtot if dtot>0 else None))
    return out
iv=interval_avg(1.0)
res={}
res['uptime_at_start']=None
# 关键点
def at(t):
    best=min(rows,key=lambda r:abs(r[0]-t))
    return best
pts=[5,10,15,25,40,47,52]
for p in pts:
    t,cum,inst=at(p)
    res[str(p)]={'cum':round(cum,4),'inst':round(inst,4) if inst else None}
# 满载期间的平均瞬时
load=[inst for t,cum,inst in rows if 10<t<46 and inst is not None]
res['load_inst_mean']=round(st.mean(load),4)
cum_start=at(7)[1]; cum_end=at(47)[1]
res['cum_before']=round(cum_start,4); res['cum_after']=round(cum_end,4)
res['cum_delta_pp']=round((cum_end-cum_start)*100,2)
# 尖峰捕获
sp=[]
for item in json.load(open('spikes.json')):
    rec=item['rec']; pre=item['pre']
    # 5 毫秒分辨率 → 每 5ms 的瞬时
    inst=[]
    prev=pre
    for t,tot,idl in rec:
        dtot=tot-prev[0]; didl=idl-prev[1]
        inst.append((t, 1-didl/dtot if dtot>0 else 0.0))
        prev=[tot,idl]
    peak_true=max(v for _,v in inst)
    row={'width':item['width'],'peak_true':round(peak_true,4)}
    for T in (0.1,0.5,1.0,5.0):
        # 用 T 窗口聚合（滑动），取最大
        best=0
        for i in range(len(inst)):
            acc=0; k=i
            while k>=0 and inst[k][0]>inst[i][0]-T:
                acc+=inst[k][1]; k-=1
                if k<0: break
            n=i-k
            if n>0: best=max(best,acc/n)
        row['T'+str(T)]=round(best,4)
    sp.append(row)
res['spikes']=sp
json.dump(res,open('result.json','w'),indent=1)
print(json.dumps(res,indent=1)[:2000])
