import json,statistics as st
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
fp='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
fm.fontManager.addfont(fp)
plt.rcParams['font.family']='Noto Sans CJK JP'; plt.rcParams['axes.unicode_minus']=False
D='/home/user/.sdd/data/proxycache'
main=json.load(open(D+'/results.json')); shm=json.load(open(D+'/results_shm.json'))
def med(rows,v,k): return st.median([x[k] for x in rows if x['variant']==v])
labels=['直连回源','缓存命中\n(hpvs 本地盘)','缓存命中\n(/dev/shm)','缓存 BYPASS\n(强制回源)']
keys=['直连','缓存HIT','缓存HIT-shm','缓存BYPASS']
src=[main,main,shm,main]
rps=[med(s,k,'rps') for s,k in zip(src,keys)]
p50=[med(s,k,'p50') for s,k in zip(src,keys)]
p99=[med(s,k,'p99') for s,k in zip(src,keys)]
mbs=[med(s,k,'mbs') for s,k in zip(src,keys)]
us=[med(s,k,'us_per_req') for s,k in zip(src,keys)]
# 图1
fig,ax=plt.subplots(1,2,figsize=(12,4.6))
x=range(4); b=ax[0].bar(x,rps,color=['#4C78A8','#E45756','#54A24B','#B279A2'])
ax[0].set_xticks(list(x)); ax[0].set_xticklabels(labels,fontsize=9)
ax[0].set_ylabel('吞吐 (次/秒)'); ax[0].set_title('四态吞吐：命中本地盘只有直连的 38%')
for i,v in enumerate(rps): ax[0].text(i,v+80,f'{v:.0f}',ha='center',fontsize=10)
ax[0].set_ylim(0,max(rps)*1.18)
ax2=ax[1]
ax2.bar([i-0.2 for i in x],p50,width=0.38,label='p50 延迟 (ms)',color='#4C78A8')
ax2.bar([i+0.2 for i in x],p99,width=0.38,label='p99 延迟 (ms)',color='#F58518')
ax2.set_xticks(list(x)); ax2.set_xticklabels(labels,fontsize=9); ax2.set_ylabel('延迟 (毫秒)')
ax2.set_title('延迟：命中本地盘 p50 6.98 ms，是直连的 2.8 倍'); ax2.legend(fontsize=9)
for i,v in enumerate(p50): ax2.text(i-0.2,v+0.2,f'{v:.2f}',ha='center',fontsize=9)
for i,v in enumerate(p99): ax2.text(i+0.2,v+0.2,f'{v:.2f}',ha='center',fontsize=9)
ax2.set_ylim(0,max(p99)*1.2)
plt.tight_layout(); plt.savefig(D+'/f1_rps_latency.png',dpi=120); plt.close()
# 图2 每请求 CPU vs 墙钟
wall=p50; 
fig,ax=plt.subplots(figsize=(9.6,4.8))
import numpy as np
w=0.36; xi=np.arange(4)
ax.bar(xi-w/2,wall,width=w,label='每请求墙钟 p50 (微秒)',color='#72B7B2')
ax.bar(xi+w/2,us,width=w,label='每请求 nginx CPU (微秒)',color='#E45756')
ax.set_yscale('log'); ax.set_xticks(xi); ax.set_xticklabels(labels,fontsize=9)
ax.set_ylabel('每请求耗时 (微秒，对数轴)'); ax.set_title('命中本地盘：6980 微秒里只有 139 微秒是 CPU，2% 在干活')
for i,(a,b_) in enumerate(zip(wall,us)):
    ax.text(i-w/2,a*1.12,f'{a:.0f}',ha='center',fontsize=9)
    ax.text(i+w/2,b_*1.12,f'{b_:.0f}',ha='center',fontsize=9)
ax.legend(fontsize=9); ax.grid(axis='y',alpha=.25)
plt.tight_layout(); plt.savefig(D+'/f2_cpu_vs_wall.png',dpi=120); plt.close()
# 图3 open 并发扩展
oc=json.load(open(D+'/openconc.json'))
ths=['1线程','2线程','4线程','8线程']; xj=np.arange(4)
fig,ax=plt.subplots(figsize=(9.6,4.6))
hv=[oc['hpvs'][t]['p50'] for t in ths]; sm=[oc['shm'][t]['p50'] for t in ths]
ax.plot(xj,hv,'o-',color='#E45756',label='缓存目录在 hpvs_fs')
ax.plot(xj,sm,'s-',color='#54A24B',label='缓存目录在 /dev/shm')
ax.set_yscale('log'); ax.set_xticks(xj); ax.set_xticklabels(ths)
ax.set_xlabel('并发线程数'); ax.set_ylabel('一次 open+read+close 的 p50 (微秒，对数轴)')
ax.set_title('同为 256 KB 缓存文件：hpvs 8 并发要 5687 微秒，shm 只要 12 微秒')
for i,v in enumerate(hv): ax.annotate(f'{v:.0f}',(xj[i],v),textcoords='offset points',xytext=(0,8),ha='center',fontsize=9)
for i,v in enumerate(sm): ax.annotate(f'{v:.0f}',(xj[i],v),textcoords='offset points',xytext=(0,-14),ha='center',fontsize=9)
ax.legend(fontsize=9); ax.grid(axis='y',alpha=0.25)
plt.tight_layout(); plt.savefig(D+'/f3_open_scale.png',dpi=120); plt.close()
json.dump({'rps':rps,'p50':p50,'p99':p99,'mbs':mbs,'us':us},open(D+'/summary.json','w'),indent=1)
print('plots ok', [round(v) for v in rps])
