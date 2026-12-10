import numpy as np, json, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
fm.fontManager.addfont('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
plt.rcParams['font.family']='Noto Sans CJK JP'
plt.rcParams['axes.unicode_minus']=False
R=json.load(open('wal.json'))
def frame(fig): fig.subplots_adjust(left=.1,right=.97,top=.9,bottom=.14)

# 图1 四个阈值各一张小图（同一 y 轴对数）
fig,axs=plt.subplots(2,2,figsize=(9.5,5.6),sharex=True,sharey=True)
fig.subplots_adjust(left=.09,right=.98,top=.9,bottom=.12,hspace=.25,wspace=.12)
cols={100:'#c53030',1000:'#2b6cb0',5000:'#2f855a',20000:'#805ad5'}
for ax,r in zip(axs.ravel(),R):
    a=np.load('lat_%d.npy'%r['autock'])
    ax.plot(np.arange(len(a)),a,color=cols[r['autock']],lw=.35)
    ax.set_yscale('log'); ax.set_ylim(0.8,110)
    ax.axhline(10,color='#4a5568',ls=':',lw=.8)
    ax.set_title('%s   尖峰 %d 次'%(r['label'],r['spike10ms']),fontsize=9.5)
    ax.grid(alpha=.25,which='both')
for ax in axs[1]: ax.set_xlabel('提交序号')
for ax in axs[:,0]: ax.set_ylabel('提交耗时（ms）')
fig.suptitle('四个阈值下 4 万次提交的耗时（对数轴，虚线为 10 ms）：阈值越小，越容易被检查点打断',fontsize=10.5)
plt.savefig('fig_w1.png',dpi=150); plt.close()

# 图2 分位数对照
fig,ax=plt.subplots(figsize=(8,5)); frame(fig)
labs=[r['label'].split('（')[0] for r in R]
qs=['p50','p90','p99','p999','max']
w=0.16
for i,r in enumerate(R):
    xs=np.arange(len(qs))+(i-(len(R)-1)/2)*w
    vals=[r[q] for q in qs]
    ax.bar(xs,vals,w,label=r['label'],color=cols.get(r['autock'],'gray'))
    for x,v in zip(xs,vals):
        ax.text(x,v*1.06,'%.1f'%v,ha='center',fontsize=7.2,rotation=0)
ax.set_yscale('log'); ax.set_ylim(0.8,200)
ax.set_xticks(np.arange(len(qs))); ax.set_xticklabels(['p50','p90','p99','p999','max'])
ax.set_ylabel('单次提交耗时（ms，对数轴）')
ax.set_title('p50 四个档纹丝不动；p99 从 11.1 降到 3.7 ms，而 p999 在默认档反而最高')
ax.grid(axis='y',alpha=.3,which='both'); ax.legend(fontsize=8.5)
plt.savefig('fig_w2.png',dpi=150); plt.close()

# 图3 WAL 体积 + 尖峰次数双轴
fig,ax=plt.subplots(figsize=(8,5)); frame(fig)
x=np.arange(len(R))
ax.bar(x-0.2,[r['wal_max_kb']/1024 for r in R],0.4,color='#2b6cb0',label='WAL 文件峰值（MB）')
ax.set_ylabel('WAL 文件峰值（MB）',color='#2b6cb0')
ax.set_xticks(x); ax.set_xticklabels(labs)
ax2=ax.twinx()
ax2.plot(x,[r['spike10ms'] for r in R],'o-',color='#c53030',lw=1.8,label='>10 ms 的尖峰次数')
for i,r in enumerate(R):
    ax2.annotate(str(r['spike10ms']),(i,r['spike10ms']),textcoords='offset points',xytext=(0,7),ha='center',color='#c53030',fontsize=9)
ax2.set_ylabel('>10 ms 的提交次数（共 4 万次）',color='#c53030')
ax2.set_ylim(0,max(r['spike10ms'] for r in R)*1.15)
ax.set_title('阈值从 400 KB 调到 20 MB：尖峰从 447 次降到 31 次，WAL 峰值从 0.4 MB 涨到 20 MB')
plt.savefig('fig_w3.png',dpi=150); plt.close()
print('ok')
