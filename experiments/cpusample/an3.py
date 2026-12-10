import json, statistics as st
res=json.load(open('result.json'))
sp=[]
for it in json.load(open('spikes2.json')):
    pts=[(it['pre'][0],it['pre'][1])]+[(r[1],r[2]) for r in it['rec']]
    ts=[0.0]+[r[0] for r in it['rec']]
    row={'width':it['width']}
    for T in (0.1,1.0,5.0):
        best=0
        for i in range(1,len(pts)):
            j=i
            while j>0 and ts[i]-ts[j]<T: j-=1
            if ts[i]-ts[j]<T-0.15:   # 窗口未填满则跳过
                continue
            dtot=pts[i][0]-pts[j][0]; didl=pts[i][1]-pts[j][1]
            if dtot>0: best=max(best,1-didl/dtot)
        row['T'+str(T)]=round(best,4)
    sp.append(row)
out={}
for w in (0.05,0.1,0.2,0.5,1.0,2.0):
    sub=[r for r in sp if r['width']==w]
    out[str(w)]={k:round(st.median([r[k] for r in sub]),4) for k in ('T0.1','T1.0','T5.0')}
res['spikes_real']=out
json.dump(res,open('result.json','w'),indent=1)
print(json.dumps(out,indent=1))
