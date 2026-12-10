import json, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
fp="/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
fm.fontManager.addfont(fp)
plt.rcParams["font.family"]="Noto Sans CJK JP"
plt.rcParams["axes.unicode_minus"]=False
bw=json.load(open("bw2.json")); lat=json.load(open("cache.json"))["lat"]; nb=json.load(open("neighbor2.json"))
x=[d["mib"] for d in bw]; y=[d["gbps"] for d in bw]
fig,ax=plt.subplots(figsize=(7.6,4.6))
ax.plot(x,y,"o-",color="#1f5fa8",lw=2,ms=5,label="实测顺序读带宽")
for xi,yi in zip(x,y): ax.annotate(f"{yi:.1f}",(xi,yi),textcoords="offset points",xytext=(0,7),ha="center",fontsize=8,color="#1f5fa8")
ax.axvline(2,ls="--",color="#c0392b",lw=1); ax.text(2.1,36,"lscpu 报 L2 = 2 MiB/核",color="#c0392b",fontsize=9)
ax.axvline(97.5,ls="--",color="#8e44ad",lw=1); ax.text(40,34.5,"报称 L3 = 97.5 MiB",color="#8e44ad",fontsize=9)
ax.axvspan(32,48,color="#f1c40f",alpha=0.15)
ax.annotate("实测膝点 32~48 MiB",(39,9.2),fontsize=9,ha="center",color="#7f6000")
ax.set_xscale("log",base=2); ax.set_xticks(x); ax.set_xticklabels([str(v) for v in x],fontsize=8)
ax.set_xlabel("工作集大小（MiB，对数轴）"); ax.set_ylabel("顺序读带宽（GB/s）")
ax.set_title("图1 云端 2 vCPU 的顺序读带宽随工作集变化：32 MiB 之后掉一半")
ax.grid(alpha=.3); ax.set_ylim(0,42); ax.legend(loc="upper right",fontsize=9)
fig.tight_layout(); fig.savefig("fig1_bw.png",dpi=150)

xs=[d["mib"] for d in lat]; ys=[d["ns"] for d in lat]
fig,ax=plt.subplots(figsize=(7.6,4.6))
ax.plot(xs,ys,"s-",color="#d35400",lw=2,ms=5)
for xi,yi in zip(xs,ys): ax.annotate(f"{yi:.0f}",(xi,yi),textcoords="offset points",xytext=(0,7),ha="center",fontsize=8,color="#a04000")
ax.axhline(197.1,ls=":",color="#7f8c8d"); ax.text(60,203,"平台 197 ns（DRAM）",fontsize=9,color="#566573")
ax.set_xscale("log",base=2); ax.set_xticks(xs); ax.set_xticklabels([str(v) for v in xs],fontsize=8)
ax.set_xlabel("工作集大小（MiB，对数轴）"); ax.set_ylabel("随机访问延迟（ns/次）")
ax.set_title("图2 指针追逐延迟：16 MiB 起跨过 140 ns，48 MiB 后停在 197 ns")
ax.grid(alpha=.3); ax.legend().set_visible(False)
fig.tight_layout(); fig.savefig("fig2_lat.png",dpi=150)

mains=[16,24,32]; frags=[0,16,24]; colors=["#2e86c1","#e67e22","#c0392b"]
fig,ax=plt.subplots(figsize=(7.6,4.6))
w=0.25
for i,(f,c) in enumerate(zip(frags,colors)):
    vals=[nb[f"{m}/{f}"]["median"] for m in mains]
    pos=[j+(i-1)*w for j in range(len(mains))]
    b=ax.bar(pos,vals,w,label=("无邻居线程" if f==0 else f"邻居扫 {f} MiB"),color=c)
    for r,v in zip(pos,vals): ax.text(r,v+0.3,f"{v:.1f}",ha="center",fontsize=8)
ax.set_xticks(range(len(mains))); ax.set_xticklabels([f"主线程工作集 {m} MiB" for m in mains])
ax.set_ylabel("主线程顺序读带宽（GB/s）"); ax.set_ylim(0,30)
ax.set_title("图3 一个邻居线程的缓存干扰：32 MiB 主线程被拖慢 39%")
ax.legend(fontsize=9); ax.grid(axis="y",alpha=.3)
fig.tight_layout(); fig.savefig("fig3_neighbor.png",dpi=150)
print("ok")
