import json, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
fp="/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
fm.fontManager.addfont(fp)
plt.rcParams["font.family"]="Noto Sans CJK JP"
plt.rcParams["axes.unicode_minus"]=False
d=json.load(open("r1.json"))["runs"]; r2=json.load(open("r2.json"))["runs"]

# P1 占比
A,B=d["A_regex"],d["B_strmethod"]
labels=["A 正则变体","B 手写解析变体"]
segs=[("主体循环 work_A/work_B",[A["frames"]["work_A"],B["frames"]["work_B"]]),
      ("校验段 match/parse_head",[A["frames"]["match"],B["frames"]["parse_head"]]),
      ("正则编译 _compile",[A["frames"].get("_compile",0),0])]
tot=[A["samples"],B["samples"]]
fig,ax=plt.subplots(figsize=(9,5.2))
bottom=[0,0]; colors=["#2f6db3","#d9822b","#8c564b"]
for (name,vals),c in zip(segs,colors):
    pct=[100*v/t for v,t in zip(vals,tot)]
    ax.bar(labels,pct,bottom=bottom,color=c,label=name,width=0.45)
    for i,(p,v) in enumerate(zip(pct,vals)):
        if p>1.5: ax.text(i,bottom[i]+p/2,f"{p:.1f}%\n({v} 样本)",ha="center",va="center",color="white",fontsize=9)
    bottom=[bottom[i]+pct[i] for i in range(2)]
for i,t in enumerate(tot):
    ax.text(i,101.5,f"总样本 {t}，总耗时 {[2072.2,1887.5][i]:.1f} ms",ha="center",fontsize=9)
ax.set_ylim(0,110); ax.set_ylabel("栈采样点数占比（%）")
ax.set_title("同一负载两种校验写法：差分先落在 28.1% 与 24.5% 两个叶帧上")
ax.legend(loc="lower right",fontsize=9); ax.grid(axis="y",alpha=0.3)
fig.tight_layout(); fig.savefig("p1_share.png",dpi=150)

# P2 差分
frames=["work_A","match","_compile"]
rows=[("match 消失（A 独有）",-28.09),("_compile 消失（A 独有）",-1.18),
      ("parse_head 新增（B 独有）",24.47),("主体循环占比变化",100-70.73-(100-75.53))]
rows=sorted(rows,key=lambda r:r[1])
fig,ax=plt.subplots(figsize=(9,4.6))
names=[r[0] for r in rows]; vals=[r[1] for r in rows]
cols=["#c0392b" if v<0 else "#2e8b57" for v in vals]
bars=ax.barh(names,vals,color=cols,height=0.55)
for b,v in zip(bars,vals):
    ax.text(v+(0.7 if v>=0 else -1.0),b.get_y()+b.get_height()/2,f"{v:+.2f} 个百分点",
            va="center",ha="left" if v>=0 else "right",fontsize=9)
ax.axvline(0,color="black",lw=1)
ax.set_xlim(-40,36); ax.set_xlabel("B 相对 A 的栈占比变化（百分点，负数为减少）")
ax.set_title("差分条形：校验段的收益被 4.80 个点的主体占比抬升掩盖了一半")
ax.grid(axis="x",alpha=0.3)
fig.tight_layout(); fig.savefig("p2_diff.png",dpi=150)

# P3 采样周期
import statistics
fig,ax=plt.subplots(figsize=(9,5))
for sw,st in ((5.0,"o-"),(1.0,"s-"),(0.5,"^-")):
    g=[r for r in r2 if r["switch_ms"]==sw]
    xs=sorted(set(r["interval_req_ms"] for r in g))
    ys=[statistics.median(r["gap_median_ms"] for r in gg) for gg in [[r for r in g if r["interval_req_ms"]==x] for x in xs]]
    ax.plot(xs,ys,st,label=f"GIL 切换间隔 {sw:.1f} ms")
xs=sorted(set(r["interval_req_ms"] for r in r2))
ax.plot(xs,xs,"k--",lw=1,label="请求间隔=实际间隔（理想）")
ax.set_xscale("log"); ax.set_yscale("log")
ax.set_xlabel("采样器请求的间隔（ms，对数轴）"); ax.set_ylabel("实测采样间隔中位数（ms，对数轴）")
ax.set_title("请求 0.1 ms 采样，默认设置下只能做到 5.22 ms：采样器自己被 GIL 挡住")
ax.annotate("5.22 ms",xy=(0.1,5.22),xytext=(0.16,8.5),fontsize=9,
            arrowprops=dict(arrowstyle="->",lw=0.8))
ax.annotate("0.72 ms",xy=(0.1,0.72),xytext=(0.16,0.37),fontsize=9,
            arrowprops=dict(arrowstyle="->",lw=0.8))
ax.legend(fontsize=9); ax.grid(alpha=0.3,which="both")
fig.tight_layout(); fig.savefig("p3_gil.png",dpi=150)
print("ok")
