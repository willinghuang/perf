import json, matplotlib, numpy as np
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import Patch
fp='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
fm.fontManager.addfont(fp)
plt.rcParams['font.sans-serif']=['Noto Sans CJK JP']; plt.rcParams['axes.unicode_minus']=False
plt.rcParams['font.size']=11
D='/home/user/.sdd/data/checkdb'
r1=json.load(open(f'{D}/r1.json')); r2=json.load(open(f'{D}/r2.json'))
ks=['N300000','N600000','N1200000']
rows=[r1[k]['rows']/1e4 for k in ks]
sz=[r1[k]['size']/1e6 for k in ks]
q=[r1[k]['clean']['quick_s'] for k in ks]; it=[r1[k]['clean']['integ_s'] for k in ks]
qb=[r1[k]['broken']['quick_s'] for k in ks]; ib=[r1[k]['broken']['integ_s'] for k in ks]
n=[r1[k]['broken']['integ_n'] for k in ks]

# 图1
fig,(a1,a2)=plt.subplots(1,2,figsize=(13,5.3),gridspec_kw={'width_ratios':[1.2,1]})
x=np.arange(len(ks)); w=0.34
b1=a1.bar(x-w/2,q,w,label='quick_check',color='#3f8efc')
b2=a1.bar(x+w/2,it,w,label='integrity_check',color='#f0a04b')
for bars,vals in ((b1,q),(b2,it)):
    for bb,v in zip(bars,vals):
        a1.text(bb.get_x()+bb.get_width()/2,v+0.03,f'{v:.3f}',ha='center',fontsize=9.5,fontweight='bold')
a1.set_xticks(x); a1.set_xticklabels([f'{r:.0f} 万行\n（{s:.0f} MB）' for r,s in zip(rows,sz)],fontsize=10)
a1.set_ylabel('检查耗时（秒，取中位）'); a1.set_ylim(0,1.45)
a1.set_title('巡检一次要多久：两档检查、三种库大小',fontsize=12.5)
a1.legend(loc='upper left',fontsize=10)
for i,(qq,ii) in enumerate(zip(q,it)):
    a1.text(i,ii*0.55,f'{ii/qq:.1f} 倍',ha='center',color='#c0392b',fontsize=11,fontweight='bold')
a1.grid(axis='y',ls=':',alpha=.5)

a2.plot(rows,q,'o-',color='#3f8efc',label='quick_check 干净库')
a2.plot(rows,qb,'s--',color='#1a5fb4',mfc='white',label='quick_check 索引已损坏')
a2.plot(rows,it,'o-',color='#f0a04b',label='integrity_check 干净库')
a2.plot(rows,ib,'s--',color='#a5670b',mfc='white',label='integrity_check 已损坏')
a2.fill_between([rows[0],rows[-1]],0,0.004,color='#c0392b',alpha=.25)
a2.set_xlabel('表行数（万行）'); a2.set_ylabel('耗时（秒）'); a2.set_ylim(0,1.45)
a2.set_title('索引坏了，两档检查的耗时都没变',fontsize=12.5)
a2.legend(fontsize=9,loc='upper left'); a2.grid(ls=':',alpha=.5)
a2.text(60,0.035,'红线＝损坏前后差值：最大 0.018 秒',fontsize=9.5,color='#c0392b')
plt.tight_layout(); plt.savefig(f'{D}/p1_cost.png',dpi=130); plt.close()

# 图2
fig,ax=plt.subplots(figsize=(10.5,5.4))
bq=ax.bar(x-w/2,[0.6,0.6,0.6],w,label='quick_check 报出的问题条数',color='#3f8efc')
bi=ax.bar(x+w/2,n,w,label='integrity_check 报出的问题条数',color='#f0a04b')
for bb,v in zip(bi,n):
    ax.text(bb.get_x()+bb.get_width()/2,v+0.8,f'{v} 条',ha='center',fontsize=12,fontweight='bold')
for i in range(len(ks)):
    ax.text(i-w/2,2.0,'ok（0 条）',ha='center',fontsize=11,fontweight='bold',color='#1a5fb4')
ax.set_xticks(x); ax.set_xticklabels([f'{r:.0f} 万行' for r in rows],fontsize=11)
ax.set_ylabel('报出的不一致条数（条）'); ax.set_ylim(0,60)
ax.set_title('只翻转索引里 1 个 rowid 字节：quick_check 三档全报 ok',fontsize=12.5)
ax.legend(fontsize=10,loc='upper right'); ax.grid(axis='y',ls=':',alpha=.5)
ax.text(1,30,'integrity_check 报的是\n"row X missing from index ix_s"',ha='center',fontsize=10,color='#7a4a00')
plt.tight_layout(); plt.savefig(f'{D}/p2_blind.png',dpi=130); plt.close()

# 图3
fig,(a1,a2)=plt.subplots(1,2,figsize=(12.5,5.2))
lab=['quick_check','integrity_check']
a1.bar([0,1],[qb[1],ib[1]],color=['#3f8efc','#f0a04b'],width=0.5)
a1.bar([2,3],[q[1],it[1]],color=['#3f8efc','#f0a04b'],width=0.5,alpha=0.45,hatch='//')
a1.set_xticks([0,1,2,3]); a1.set_xticklabels(['quick\n已损坏','integrity\n已损坏','quick\n干净','integrity\n干净'],fontsize=10)
a1.set_ylabel('耗时（秒）'); a1.set_ylim(0,0.75)
for xx,v in zip([0,1,2,3],[qb[1],ib[1],q[1],it[1]]):
    a1.text(xx,v+0.015,f'{v:.3f}',ha='center',fontsize=10.5,fontweight='bold')
a1.set_title('60 万行库：损坏前后的耗时对比',fontsize=12.5); a1.grid(axis='y',ls=':',alpha=.5)

d=r2['diff']
a2.bar(['待办行数\nclean','待办行数\nbroken'],[d['clean_rows'],d['broken_rows']],color=['#9aa5b1','#9aa5b1'],width=0.45)
a2.set_ylim(12000,12090); a2.set_ylabel('列表返回的行数（行）')
a2.set_title('数量一模一样，内容错了一条',fontsize=12.5)
for xx,v in zip([0,1],[d['clean_rows'],d['broken_rows']]):
    a2.text(xx,v+3,f'{v}',ha='center',fontsize=12,fontweight='bold')
a2.text(0.5,12022,'真实待办 2253 不见了，凭空多出 id=0\n（索引里 1 个 rowid 被翻转成 0）',ha='center',fontsize=10,color='#c0392b',
        bbox=dict(boxstyle='round,pad=0.35',fc='#fdecea',ec='#c0392b'))
a2.grid(axis='y',ls=':',alpha=.5)
plt.tight_layout(); plt.savefig(f'{D}/p3_silent.png',dpi=130); plt.close()
print('ok')