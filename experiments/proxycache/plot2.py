import json
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
fm.fontManager.addfont('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
plt.rcParams['font.family']='Noto Sans CJK JP'; plt.rcParams['axes.unicode_minus']=False
D='/home/user/.sdd/data/proxycache'
kt=json.load(open(D+'/keytest.json'))
ok={'c2':sum(1 for i,q in zip(kt['c2']['ids'],kt['c2']['qid']) if i==q),
    'c3':sum(1 for i,q in zip(kt['c3']['ids'],kt['c3']['qid']) if i==q)}
fig,ax=plt.subplots(figsize=(9.2,4.4))
import numpy as np
x=np.arange(2); w=0.34
a=[kt['c2']['cache_files'],kt['c3']['cache_files']]
b=[ok['c2'],ok['c3']]
ax.bar(x-w/2,a,width=w,label='缓存条目数（24 个不同 id）',color='#4C78A8')
ax.bar(x+w/2,b,width=w,label='返回内容与请求 id 一致的数量',color='#54A24B')
ax.set_xticks(x); ax.set_xticklabels(['proxy_cache_key $uri','proxy_cache_key $request_uri'],fontsize=10)
ax.set_ylabel('个数'); ax.set_ylim(0,28)
ax.set_title('缓存键漏掉 query：24 个 id 共用 1 份缓存，23 个请求拿到错数据')
for i,v in enumerate(a): ax.text(i-w/2,v+0.5,str(v),ha='center',fontsize=10)
for i,v in enumerate(b): ax.text(i+w/2,v+0.5,str(v),ha='center',fontsize=10)
ax.legend(fontsize=9); ax.grid(axis='y',alpha=.25)
plt.tight_layout(); plt.savefig(D+'/f4_cache_key.png',dpi=120)
print('ok',a,b)
