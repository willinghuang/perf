import json, statistics as st
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
fm.fontManager.addfont('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
plt.rcParams['font.family']='Noto Sans CJK JP'
plt.rcParams['axes.unicode_minus']=False
D=json.load(open('step.json')); S=D['samples']; R=json.load(open('result.json'))

def series(win):
    out=[]
    for i in range(len(S)):
        t=S[i][0]; j=i
        while j>0 and S[j][0]>t-win: j-=1
        dt=S[i][1]-S[j][1]; di=S[i][2]-S[j][2]
        if dt>0: out.append((t,100*(1-di/dt)))
    return out
cum=[(t,100*(1-idl/tot)) for t,tot,idl in S]

fig,ax=plt.subplots(figsize=(9.4,5.2))
ax.axvspan(8,48,color='#cbd5e0',alpha=.5)
ax.text(28,95,'两核满载 40 秒（真实利用率 100%）',ha='center',fontsize=10,color='#4a5568')
for s,lab,c,lw in ((cum,'自开机以来累计平均','#c53030',2.0),(series(10),'10 秒窗口','#d69e2e',1.6),
                   (series(5),'5 秒窗口','#2f855a',1.6),(series(1),'1 秒窗口','#2b6cb0',1.6)):
    ax.plot([x for x,_ in s],[y for _,y in s],label=lab,color=c,lw=lw)
ax.set_xlim(0,56); ax.set_ylim(0,105)
ax.set_xlabel('时间（秒）'); ax.set_ylabel('CPU 利用率读数（百分比）')
ax.set_title('同一台机器同一段时间：换窗口，读数从 8% 到 100%',fontsize=12)
ax.annotate('累计平均只从 8.29% 爬到 13.55%',xy=(47,13.6),xytext=(33,33),fontsize=9,color='#c53030',
            arrowprops=dict(arrowstyle='->',color='#c53030'))
ax.annotate('1 秒窗口：12 秒就到 100%',xy=(12,100),xytext=(2,72),fontsize=9,color='#2b6cb0',
            arrowprops=dict(arrowstyle='->',color='#2b6cb0'))
ax.grid(alpha=.3,ls=':'); ax.legend(fontsize=9,loc='center right')
plt.tight_layout(); plt.savefig('c1_windows.png',dpi=130); plt.close()

fig,ax=plt.subplots(figsize=(9.4,5.0))
ws=[0.05,0.1,0.2,0.5,1.0,2.0]
obs=[R['spikes_real'][str(w)]['T1.0']*100 for w in ws]
theo=[min(1,w/1.0)*100 for w in ws]
x=range(len(ws))
ax.bar([i-0.18 for i in x],obs,0.36,label='实测：1 秒窗口的峰值读数',color='#2b6cb0')
ax.bar([i+0.18 for i in x],theo,0.36,label='纯忙循环理论值（宽度除以 1 秒）',color='#a0aec0')
for i,(a,b) in enumerate(zip(obs,theo)):
    ax.text(i-0.18,a+1.5,f'{a:.1f}',ha='center',fontsize=8)
    ax.text(i+0.18,b+1.5,f'{b:.0f}',ha='center',fontsize=8)
ax.set_xticks(list(x)); ax.set_xticklabels([f'{int(w*1000)} 毫秒' for w in ws])
ax.set_ylim(0,118)
ax.set_xlabel('尖峰持续宽度（两核满载）'); ax.set_ylabel('1 秒窗口读到的峰值利用率（百分比）')
ax.set_title('1 秒粒度看 50 毫秒尖峰：只剩 13%，还混进了解释器启动',fontsize=12)
ax.grid(axis='y',alpha=.3,ls=':'); ax.legend(fontsize=9)
plt.tight_layout(); plt.savefig('c2_spike_loss.png',dpi=130); plt.close()

fig,ax=plt.subplots(figsize=(9.4,5.0))
cum0=0.0829; up=735.0
xs=[i for i in range(0,761,5)]
ys=[100*(cum0+(1-cum0)*t/up) for t in xs]
ax.plot(xs,ys,color='#2b6cb0',lw=2,label='公式：累计平均 = 起始值 +（1−起始值）× 时长 ÷ 开机时长')
for t,lab in ((39,'实测 8.29% → 13.55%（39 秒满载）'),(46,'再跑到 46 秒：18.52%')):
    v=100*(cum0+(1-cum0)*t/up)
    ax.scatter([t],[v],s=45,color='#c53030',zorder=5)
ax.annotate('实测点落在曲线上（13.55% 对预测 13.2%）',xy=(39,13.2),xytext=(240,22),fontsize=9,color='#c53030',
            arrowprops=dict(arrowstyle='->',color='#c53030'))
ax.set_xlabel('满载持续时长（秒）'); ax.set_ylabel('自开机累计平均利用率（百分比）')
ax.set_title('要让累计读数到 50%，得连续满载 5 分半：开机 735 秒的代价',fontsize=12)
ax.axhline(50,color='gray',ls=':',lw=1)
ax.annotate('50% 需要约 336 秒',xy=(336,50),xytext=(600,42),fontsize=9,color='#4a5568',
            arrowprops=dict(arrowstyle='->',color='#4a5568'))
ax.grid(alpha=.3,ls=':'); ax.legend(fontsize=9,loc='lower right')
plt.tight_layout(); plt.savefig('c3_cum_curve.png',dpi=130); plt.close()
print('ok')
