import re,math
from collections import Counter
def norm(t):
    t=re.sub(r'!\[[^\]]*\]\([^)]*\)',' ',t or '')
    t=re.sub(r'```.*?```',' ',t,flags=re.S)
    t=re.sub(r'https?://\S+',' ',t)
    t=re.sub(r'[\s\-—|:：,，。；;、（）()\[\]{}*#>`"\'“”‘’]+','',t)
    return t
A=norm(open('body.md').read()); B=norm(open('ref_p99.md').read())
ga=Counter(A[i:i+3] for i in range(len(A)-2)); gb=Counter(B[i:i+3] for i in range(len(B)-2))
num=sum(ga[k]*gb[k] for k in ga if k in gb)
den=math.sqrt(sum(v*v for v in ga.values()))*math.sqrt(sum(v*v for v in gb.values()))
print('cos',round(num/den,3),'num',num)
items=sorted(((ga[k]*gb[k],k) for k in ga if k in gb),reverse=True)
print('top30',[(w,k) for w,k in items[:30]])
print('前50权重和',sum(w for w,_ in items[:50]))
