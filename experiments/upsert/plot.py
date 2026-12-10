import json, statistics as st
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
fm.fontManager.addfont('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
plt.rcParams['font.family']='Noto Sans CJK JP'
plt.rcParams['axes.unicode_minus']=False
R=json.load(open('raw3.json')); F=json.load(open('fk.json')); FR=json.load(open('fk_reps.json'))

fig,axes=plt.subplots(1,2,figsize=(11.6,4.8))
ax=axes[0]; rounds=list(range(1,6))
for mode,lab,c in (('replace','INSERT OR REPLACE','#c53030'),('upsert','ON CONFLICT DO UPDATE','#2b6cb0')):
    sub=[r for r in R if r['mode']==mode]
    ys=[st.median([r['hist'][k]['per_op_us'] for r in sub]) for k in range(5)]
    ax.plot(rounds,ys,marker='o',label=lab,color=c,lw=1.8)
    for x,y in zip(rounds,ys): ax.text(x,y+0.06,f'{y:.2f}',ha='center',fontsize=8,color=c)
ax.set_xticks(rounds); ax.set_xlabel('第几轮（每轮整表更新 10 万行）')
ax.set_ylabel('每行更新耗时（微秒）'); ax.set_ylim(3.5,5.3)
ax.set_title('每行都贵两成：REPLACE 的固定开销',fontsize=11)
ax.grid(alpha=.3,ls=':'); ax.legend(fontsize=9)
ax=axes[1]
sub_r=[r for r in R if r['mode']=='replace']; sub_u=[r for r in R if r['mode']=='upsert']
ax.plot(rounds,[sub_r[0]['hist'][k]['maxid']/1000 for k in range(5)],marker='s',color='#c53030',label='INSERT OR REPLACE：max(id)')
ax.plot(rounds,[sub_u[0]['hist'][k]['maxid']/1000 for k in range(5)],marker='o',color='#2b6cb0',label='ON CONFLICT DO UPDATE：max(id)')
ax.axhline(100,color='gray',ls=':',lw=1)
ax.text(1.05,106,'行数始终 10 万',fontsize=9,color='#4a5568')
ax.set_xticks(rounds); ax.set_xlabel('第几轮'); ax.set_ylabel('主键最大值（千）')
ax.set_title('行数不变，主键一路翻到 60 万',fontsize=11)
ax.grid(alpha=.3,ls=':'); ax.legend(fontsize=9,loc='upper left')
plt.tight_layout(); plt.savefig('u1_cost_and_rowid.png',dpi=130); plt.close()

fig,axes=plt.subplots(1,2,figsize=(11.6,4.8))
ax=axes[0]
vals=[st.median([r['s'] for r in FR if r['mode']=='replace']), st.median([r['s'] for r in FR if r['mode']=='upsert'])]
bars=ax.bar(['INSERT OR REPLACE','ON CONFLICT DO UPDATE'],vals,color=['#c53030','#2b6cb0'],width=.55)
ax.set_yscale('log'); ax.set_ylim(0.02,300)
for b,v in zip(bars,vals): ax.text(b.get_x()+b.get_width()/2,v*1.35,f'{v:.3f} 秒',ha='center',fontsize=10)
ax.set_ylabel('更新 1 万行的耗时（秒，对数轴）')
ax.set_title('带外键级联的表：59 秒对 0.038 秒',fontsize=11)
ax.annotate('相差 1560 倍',xy=(0.5,3),fontsize=11,color='#c53030',ha='center')
ax.grid(axis='y',alpha=.3,ls=':')
ax=axes[1]
xs=['INSERT OR REPLACE','ON CONFLICT\nDO UPDATE']
ch=[F['replace']['child_after']/1000, F['upsert']['child_after']/1000]
bars=ax.bar(xs,ch,color=['#c53030','#2b6cb0'],width=.55)
ax.axhline(60,color='gray',ls=':',lw=1)
ax.text(-0.42,64.5,'更新前 6 万行',fontsize=9,color='#4a5568',ha='left')
for b,v in zip(bars,ch): ax.text(b.get_x()+b.get_width()/2,v+1.2,f'{v:.0f} 千行',ha='center',fontsize=10)
ax.set_ylim(0,72); ax.set_ylabel('子表剩余行数（千）')
ax.set_title('同一批更新之后，子表少了一半',fontsize=11)
ax.grid(axis='y',alpha=.3,ls=':')
plt.tight_layout(); plt.savefig('u2_fk_cascade.png',dpi=130); plt.close()

fig,ax=plt.subplots(figsize=(9.0,4.8))
kinds=['insert','update','delete']
tr=F['triggers_replace']; tu=F['triggers_upsert']
import numpy as np
x=np.arange(3); w=0.36
a=[tr.get(k,0) for k in kinds]; b=[tu.get(k,0) for k in kinds]
ax.bar(x-w/2,a,w,label='INSERT OR REPLACE 更新 1000 行',color='#c53030')
ax.bar(x+w/2,b,w,label='ON CONFLICT DO UPDATE 更新 1000 行',color='#2b6cb0')
for i,(p,q) in enumerate(zip(a,b)):
    ax.text(i-w/2,p+18,f'{p}',ha='center',fontsize=9)
    ax.text(i+w/2,q+18,f'{q}',ha='center',fontsize=9)
ax.set_xticks(x); ax.set_xticklabels(['INSERT 触发器','UPDATE 触发器','DELETE 触发器'])
ax.set_ylabel('触发器触发次数'); ax.set_ylim(0,1200)
ax.set_title('隐式删除不触发 DELETE 触发器：审计记不到，级联照样删',fontsize=11)
ax.grid(axis='y',alpha=.3,ls=':'); ax.legend(fontsize=9)
plt.tight_layout(); plt.savefig('u3_triggers.png',dpi=130); plt.close()
print('ok')
