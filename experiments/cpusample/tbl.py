import json
D=json.load(open('step.json')); S=D['samples']
def series(win):
    out=[]
    for i in range(len(S)):
        t=S[i][0]; j=i
        while j>0 and S[j][0]>t-win: j-=1
        dt=S[i][1]-S[j][1]; di=S[i][2]-S[j][2]
        if dt>0: out.append((t,100*(1-di/dt)))
    return out
cum=[(t,100*(1-idl/tot)) for t,tot,idl in S]
def val(ser,t0):
    return round(min(ser,key=lambda r:abs(r[0]-t0))[1],2)
for t0 in (5,12,40,47,54):
    print(t0, 'cum',val(cum,t0),'10s',val(series(10),t0),'5s',val(series(5),t0),'1s',val(series(1),t0))
