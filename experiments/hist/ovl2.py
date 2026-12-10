import re
from collections import Counter
def norm(t):
    t=re.sub(r'!\[[^\]]*\]\([^)]*\)',' ',t or '')
    t=re.sub(r'```.*?```',' ',t,flags=re.S)
    t=re.sub(r'https?://\S+',' ',t)
    t=re.sub(r'[\s\-—|:：,，。；;、（）()\[\]{}*#>`"\'“”‘’]+','',t)
    return t
A=norm(open('body.md').read()); B=norm(open('ref_p99.md').read())
ga=Counter(A[i:i+3] for i in range(len(A)-2)); gb=Counter(B[i:i+3] for i in range(len(B)-2))
import math
dot=sum(min(ga[k],gb[k]) for k in ga)
na=math.sqrt(sum(v*v for v in ga.values())); nb=math.sqrt(sum(v*v for v in gb.values()))
print('lenA',len(A),'lenB',len(B),'cos',round(dot/(na*nb),3))
sh=[(min(ga[k],gb[k]),k) for k in ga if k in gb]
sh.sort(reverse=True)
print('共享 trigram 总权重',sum(s for s,_ in sh),'种数',len(sh))
print([k for _,k in sh[:60]])
