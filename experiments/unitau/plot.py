import json, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager as fm
fm.fontManager.addfont("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
plt.rcParams["font.family"]="Noto Sans CJK JP"; plt.rcParams["axes.unicode_minus"]=False
d=json.load(open("/home/user/.sdd/gpu_specs.json"))
cards=d["cards"]
short={"NVIDIA H100 SXM":"H100 SXM","NVIDIA H200 SXM":"H200 SXM","NVIDIA A100 80GB SXM":"A100 80GB",
"NVIDIA L40S":"L40S","NVIDIA L4":"L4","NVIDIA B200 (DGX B200 整机折算)":"B200 整机",
"NVIDIA Tesla P40":"P40","华为昇腾 Ascend 910B (Atlas 800T A2 整机口径)":"昇腾 910B 整机",
"寒武纪 MLU370-X8":"MLU370-X8","摩尔线程 MTT S4000":"MTT S4000",
"壁仞科技 BR104 (壁砺 106 系列)":"BR104","天数智芯 天垓 150":"天垓 150","AMD Instinct MI355X":"MI355X"}
names=[short.get(c["model"], c["model"].split("(")[0].strip()) for c in cards]
fields=[("FP16","fp16_dense_tflops","TFLOPS"),("INT8","int8_tops","TOPS"),
        ("FP8","fp8_dense_tflops","TFLOPS"),("FP4 稀疏","fp4_sparse_pflops","PFLOPS"),("INT4","int4_tops","TOPS")]

# P1 覆盖矩阵
fig,ax=plt.subplots(figsize=(10,6.6))
M=np.zeros((len(cards),len(fields))); txt=[]
for i,c in enumerate(cards):
    row=[]
    for j,(_,k,_u) in enumerate(fields):
        v=c.get(k); M[i,j]=1 if v else 0
        row.append(f"{v:g}" if v else "未公开")
    txt.append(row)
ax.imshow(M,cmap="Greens",vmin=0,vmax=1.4,aspect="auto")
lvl={"official":"official","official-system":"official-system","third-party":"third-party"}
for i in range(len(cards)):
    for j in range(len(fields)):
        ax.text(j,i,txt[i][j],ha="center",va="center",fontsize=8,
                color="black" if M[i,j] else "#777777")
ax.set_xticks(range(len(fields))); ax.set_xticklabels([f[0] for f in fields],fontsize=10)
ax.set_yticks(range(len(cards)))
ax.set_yticklabels([f"{n}  [{lvl[cards[i]['source_type']]}]" for i,n in enumerate(names)],fontsize=7.5)
ax.set_title("13 张卡 × 5 个精度字段：9 张有 FP16 与 INT8，只有 2 张写出 FP4，2 张全空",fontsize=10)
ax.set_xticks(np.arange(-.5,len(fields),1),minor=True); ax.set_yticks(np.arange(-.5,len(cards),1),minor=True)
ax.grid(which="minor",color="white",lw=1); ax.tick_params(which="minor",length=0)
fig.tight_layout(); fig.savefig("p1_matrix.png",dpi=150)

# P2 算力-带宽散点
fig,ax=plt.subplots(figsize=(9,5.6))
cols={"official":"#2f6db3","official-system":"#e6811f","third-party":"#999999"}
for c,n in zip(cards,names):
    f=c.get("fp16_dense_tflops"); b=c.get("bandwidth_gbps"); m=c.get("memory_gb")
    if not f or not b: continue
    ax.scatter(b,f,s=(m or 16)*3.2,color=cols[c["source_type"]],alpha=0.75,edgecolor="white",lw=1)
    off={"H100 SXM":(-62,-16),"H200 SXM":(12,-20),"Instinct MI355X":(-38,-44),
         "MLU370-X8":(8,12),"MTT S4000":(12,12),"L40S":(12,8),"A100 80GB SXM":(12,10),
         "Ascend 910B":(12,8),"L4":(12,8)}.get(n,(10,8))
    ax.annotate(n,(b,f),textcoords="offset points",xytext=off,fontsize=8)
ax.set_xscale("log"); ax.set_yscale("log")
ax.set_xlabel("显存带宽（GB/s，对数轴）"); ax.set_ylabel("FP16 稠密算力（TFLOPS，对数轴）")
ax.set_title("算力与带宽不是同一批卡：10 张有值的卡里，点面积=显存容量",fontsize=11)
ax.grid(alpha=0.3,which="both")
from matplotlib.lines import Line2D
ax.legend(handles=[Line2D([0],[0],marker="o",ls="",color=v,label=k) for k,v in cols.items()],fontsize=8)
fig.tight_layout(); fig.savefig("p2_scatter.png",dpi=150)

# P3 比值条形
fig,ax=plt.subplots(figsize=(9,5))
data=[(n,c["int8_tops"]/c["fp16_dense_tflops"]) for n,c in zip(names,cards)
      if c.get("int8_tops") and c.get("fp16_dense_tflops")]
data.sort(key=lambda x:x[1])
ns=[x[0] for x in data]; vs=[x[1] for x in data]
cs=["#c0392b" if v>2.05 else "#2f6db3" for v in vs]
bars=ax.barh(ns,vs,color=cs,height=0.6)
for b,v in zip(bars,vs):
    ax.text(v-0.10 if v>2.05 else v+0.03,b.get_y()+b.get_height()/2,f"{v:.3f}",va="center",fontsize=9,color="white" if v>2.05 else "black")
ax.axvline(2.0,color="black",ls="--",lw=1.2,label="硬件双泵参考线 2.00")
ax.set_xlim(0,2.9); ax.set_xlabel("INT8 稠密（TOPS）÷ FP16 稠密（TFLOPS）")
ax.set_title("8 张落在 2.000～2.003，MLU370-X8 是 2.667（按 2.00 折算应为 192 TOPS）",fontsize=10)
ax.text(2.10,2.6,"256÷96=2.667，\n较 2.00 高 33.3%",fontsize=8,va="center",ha="left")
ax.legend(loc="lower right",fontsize=9); ax.grid(axis="x",alpha=0.3)
fig.tight_layout(); fig.savefig("p3_ratio.png",dpi=150)
print("ok",len(data))
