import json, math, statistics as st
raw=[float(x) for x in open('lat1.txt')]
raw.sort(); N=len(raw)
def q_exact(p):
    i=min(N-1, max(0, math.ceil(p*N)-1)); return raw[i]
QS=[0.5,0.9,0.99,0.999]
exact={p:q_exact(p) for p in QS}
def hist_q(vals,w,q):
    # 等宽桶，桶上界作为代表值
    cnt={}
    for v in vals: cnt[math.floor(v/w)]=cnt.get(math.floor(v/w),0)+1
    tgt=q*len(vals); acc=0
    for k in sorted(cnt):
        acc+=cnt[k]
        if acc>=tgt: return (k+1)*w
    return (max(cnt)+1)*w
def log_q(vals,ratio,q):
    cnt={}
    for v in vals:
        b=math.floor(math.log(max(v,1e-3))/math.log(ratio)); cnt[b]=cnt.get(b,0)+1
    tgt=q*len(vals); acc=0
    for b in sorted(cnt):
        acc+=cnt[b]
        if acc>=tgt: return ratio**(b+1)
    return ratio**(max(cnt)+1)
def thr_q(vals,thr,fine,q):
    # <thr 全归一个桶（代表值 thr），>=thr 用 fine 细化
    lo=[v for v in vals if v<thr]; hi=[v for v in vals if v>=thr]
    tgt=q*len(vals); acc=len(lo)
    if acc>=tgt: return thr
    return hist_q(hi,fine,q*len(vals)/len(hi)) if hi else thr
V={
 '精确全样本':{p:exact[p] for p in QS},
 '1 ms 等宽':{p:hist_q(raw,1000.,p) for p in QS},
 '10 ms 等宽':{p:hist_q(raw,10000.,p) for p in QS},
 '对数桶 1.05':{p:log_q(raw,1.05,p) for p in QS},
 '对数桶 1.25':{p:log_q(raw,1.25,p) for p in QS},
 '阈值 10ms 以下合并':{p:thr_q(raw,10000.,100.,p) for p in QS},
}
sweep=[]
for w in [100,250,500,1000,2000,5000,10000,25000,50000]:
    sweep.append({'w_us':w,'p999_us':hist_q(raw,float(w),0.999)})
# 平移量子化测试：真实值 + 偏移，10ms 桶下 p999 是否跳变
shift=[]
for off in [0,1000,2000,3000,4000,5000,6000,7000,8000,9000]:
    v=[x+off for x in raw]; shift.append({'off_us':off,'p999_us':hist_q(v,10000.,0.999)})
out={'n':N,'min':raw[0],'max':raw[-1],'mean':st.mean(raw),'exact':exact,'variants':V,'sweep':sweep,'shift':shift}
json.dump(out,open('result.json','w'),indent=1)
print('N',N,'mean %.1f'%st.mean(raw),'min %.1f'%raw[0],'max %.1f'%raw[-1])
for k,v in V.items():
    print(k, {p:round(x,1) for p,x in v.items()})
print('sweep',[(s['w_us'],round(s['p999_us'],1)) for s in sweep])
print('shift',[(s['off_us'],round(s['p999_us'],1)) for s in shift])
p=exact[0.999]
print('p999 exact %.2f'%p, 'ratio 10ms/精确 %.2f'%(V['10 ms 等宽'][0.999]/p))
