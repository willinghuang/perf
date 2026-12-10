import re,sys
from collections import Counter
def grams(t):
    t=re.sub(r'!\[.*?\]\(.*?\)','',t); t=re.sub(r'https?://\S+','',t)
    t=re.sub(r'[^\w\u4e00-\u9fa5]','',t)
    return Counter(t[i:i+3] for i in range(len(t)-2))
A=open('body.md').read(); B=open('ref_p99.md').read()
ga=grams(A); 
paras=[p for p in A.split('\n') if len(p.strip())>40]
gb=grams(B)
for p in paras:
    g=grams(p); tot=sum(g.values())
    if tot==0: continue
    inter=sum(min(c,gb[k]) for k,c in g.items())
    r=inter/tot
    if r>0.10: print(round(r,3),'|',p[:70])
