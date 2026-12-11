import json, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
fm.fontManager.addfont('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
plt.rcParams['font.family']='Noto Sans CJK JP'; plt.rcParams['axes.unicode_minus']=False
D={ (d['nofile'],d['users'],d['retry']):d for d in json.load(open('r1.json'))}
C1='#2f6fb3'; C2='#d1495b'; C3='#7a7a7a'

# P1 设定并发 vs 实际连接
fig,ax=plt.subplots(figsize=(8,4.6),dpi=160)
users=[200,400,800,1600]; real=[D[(256,u,0)]['conn_ok'] for u in users]
ax.plot([0,1700],[0,1700],'--',color=C3,lw=1.2,label='理想：设定=实际')
ax.plot([0,400],[0,400],'--',color=C1,lw=1.2,alpha=.7,label='fd 4096/1024 时实际（设定=实际）')
ax.plot(users,real,'o-',color=C2,lw=2.2,ms=7,label='fd 上限 256 时实际连接数')
offs={200:(12,-26),400:(8,-34),800:(8,-34),1600:(-72,-34)}
for u,r in zip(users,real):
    ax.annotate(f"{r}\n({(1-r/u)*100:.1f}% 未上线)",(u,r),textcoords='offset points',xytext=offs[u],
                fontsize=8.5,color=C2)
ax.set_xlabel('压测脚本设定的并发用户数'); ax.set_ylabel('真正建立连接的用户数')
ax.set_title('fd 上限 256：并发设 1600，实际只有 252 条连接上线',fontsize=11)
ax.set_xlim(0,1700); ax.set_ylim(0,1700); ax.grid(alpha=.25); ax.legend(fontsize=8.5,loc='upper left')
fig.tight_layout(); fig.savefig('p1_conn.png')

# P2 同一份报告的两种读法
fig,axs=plt.subplots(1,3,figsize=(9.6,4.0),dpi=160)
b=D[(4096,400,0)]; c=D[(256,400,0)]
x=[0,1]; names=['fd 4096\n400 并发全部上线','fd 256\n只有 252 上线']
m=[('吞吐 req/s',[b['rps'],c['rps']],'{:.0f}'),('p99 延迟 ms',[b['p99'],c['p99']],'{:.2f}'),
   ('未上线用户占比 %',[0.0,(1-c['conn_ok']/400)*100],'{:.1f}')]
for ax,(t,v,f) in zip(axs,m):
    bars=ax.bar(x,v,color=[C1,C2],width=.55)
    for xi,vi in zip(x,v):
        ax.annotate(f.format(vi),(xi,vi),textcoords='offset points',xytext=(0,4),ha='center',fontsize=10)
    ax.set_xticks(x); ax.set_xticklabels(names,fontsize=8); ax.set_title(t,fontsize=10); ax.grid(axis='y',alpha=.25)
    ax.set_ylim(0,max(v)*1.25)
fig.suptitle('fd 被限到 256 后：37% 用户没上线，吞吐几乎不变、p99 反而降 39%',fontsize=10.5)
fig.tight_layout(); fig.savefig('p2_report.png')

# P3 重试与过度订阅的代价
fig,ax=plt.subplots(figsize=(8,4.4),dpi=160)
lbl=['400 并发\nfd 4096\n（基准）','400 并发\nfd 256\n不重试','400 并发\nfd 256\n失败重试 3 次','800 并发\nfd 256','1600 并发\nfd 256']
key=[(4096,400,0),(256,400,0),(256,400,3),(256,800,0),(256,1600,0)]
rps=[D[k]['rps'] for k in key]; p99=[D[k]['p99'] for k in key]; fail=[D[k]['conn_fail'] for k in key]
bars=ax.bar(range(5),rps,color=[C1,C2,C2,C2,C2],width=.6)
for i,(r,p,f) in enumerate(zip(rps,p99,fail)):
    ax.annotate(f"{r:.0f}",(i,r),textcoords='offset points',xytext=(0,4),ha='center',fontsize=9)
    ax.annotate(f"p99 {p:.1f}ms",(i,r*0.62),ha='center',fontsize=8.5,color='white')
    ax.annotate(f"未上线 {f}",(i,r*0.42),ha='center',fontsize=8.5,color='white')
ax.set_xticks(range(5)); ax.set_xticklabels(lbl,fontsize=8); ax.set_ylabel('吞吐 req/s')
ax.set_title('重试救不回硬上限：多烧 29% 吞吐，未上线的 148 个用户一个没少',fontsize=10.5)
ax.grid(axis='y',alpha=.25); ax.set_ylim(0,max(rps)*1.15)
fig.tight_layout(); fig.savefig('p3_retry.png')
print('done')
