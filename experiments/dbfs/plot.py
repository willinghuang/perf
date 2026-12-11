import json, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
plt.rcParams["font.family"]="Noto Sans CJK JP"
fm.fontManager.addfont("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
plt.rcParams["axes.unicode_minus"]=False
r1=json.load(open("r1.json"))["res"]; r2=json.load(open("r2.json")); r3=json.load(open("r3.json")); r4=json.load(open("r4.json"))
C_FAST="#4C78A8"; C_SLOW="#D65F5F"

# 图1 五种访问方式
labels=["单语句查询\n(autocommit)","同一事务内\n1000 条查询","locking_mode\n=EXCLUSIVE","journal_mode\n=WAL","immutable=1\n只读打开"]
fast=[r1["fast"]["auto"],r2["fast"]["txn_us"],r1["fast"]["excl"],r1["fast"]["wal"],r1["fast"]["immutable"]]
slow=[r1["slow"]["auto"],r2["slow"]["txn_us"],r1["slow"]["excl"],r1["slow"]["wal"],r1["slow"]["immutable"]]
fig,ax=plt.subplots(figsize=(11,6.2),dpi=150)
import numpy as np
x=np.arange(len(labels)); w=0.37
b1=ax.bar(x-w/2,fast,w,label="本地盘 /tmp（overlay）",color=C_FAST)
b2=ax.bar(x+w/2,slow,w,label="网络盘 /home/user（hpvs_fs）",color=C_SLOW)
ax.set_yscale("log"); ax.set_ylim(0.5,60000)
ax.set_ylabel("单条查询延迟（微秒，对数轴）")
ax.set_title("同一份 6.12 MB / 5 万行库，换目录后单条查询的代价（中位数）",fontsize=13)
ax.set_xticks(x); ax.set_xticklabels(labels,fontsize=9)
for bars,vals in ((b1,fast),(b2,slow)):
    for bb,v in zip(bars,vals):
        ax.text(bb.get_x()+bb.get_width()/2,v*1.12,f"{v:,.1f}" if v>=100 else f"{v:.1f}",ha="center",va="bottom",fontsize=8.5)
ax.legend(fontsize=9,loc="upper right"); ax.grid(axis="y",ls=":",alpha=.45)
ax.text(0.01,0.02,"单位：µs／条；每组 3 次取中位数",transform=ax.transAxes,fontsize=8.5,color="#555")
plt.tight_layout(); plt.savefig("p1_access.png"); plt.close()

# 图2 底层调用单价
labels2=["fcntl 加锁+解锁\n一次往返","open+读 4KB+close","同一 fd 内重复读 4KB"]
fs=[r3["fast"]["lock_unlock"],r4["fast"]["open_read_close"],r4["fast"]["pread_warm"]]
ss=[r3["slow"]["lock_unlock"],r4["slow"]["open_read_close"],r4["slow"]["pread_warm"]]
fig,ax=plt.subplots(figsize=(10.5,5.8),dpi=150)
x=np.arange(len(labels2)); b1=ax.bar(x-w/2,fs,w,label="本地盘 /tmp",color=C_FAST); b2=ax.bar(x+w/2,ss,w,label="网络盘 /home/user",color=C_SLOW)
ax.set_yscale("log"); ax.set_ylim(0.3,20000)
ax.set_ylabel("单次调用耗时（微秒，对数轴）")
ax.set_title("钱花在哪：一次文件锁往返 5,319 µs，而同 fd 读一页只要 1.1 µs",fontsize=13)
ax.set_xticks(x); ax.set_xticklabels(labels2,fontsize=9.5)
for bars,vals in ((b1,fs),(b2,ss)):
    for bb,v in zip(bars,vals):
        ax.text(bb.get_x()+bb.get_width()/2,v*1.12,f"{v:,.1f}",ha="center",va="bottom",fontsize=9)
ax.legend(fontsize=9); ax.grid(axis="y",ls=":",alpha=.45)
ax.annotate("相差 6,648 倍",xy=(0+w/2,ss[0]),xytext=(0.45,12000),fontsize=10,color="#B22222",
            arrowprops=dict(arrowstyle="->",color="#B22222"))
plt.tight_layout(); plt.savefig("p2_unit.png"); plt.close()

# 图3 写入
labels3=["单行插入并提交\n(每行一个事务)","单事务批量插入\n(3000 行一次提交)"]
fs=[r2["fast"]["w_single_us"],r2["fast"]["w_batch_us"]]; ss=[r2["slow"]["w_single_us"],r2["slow"]["w_batch_us"]]
fig,ax=plt.subplots(figsize=(9.5,5.6),dpi=150)
x=np.arange(len(labels3)); b1=ax.bar(x-w/2,fs,w,label="本地盘 /tmp",color=C_FAST); b2=ax.bar(x+w/2,ss,w,label="网络盘 /home/user",color=C_SLOW)
ax.set_yscale("log"); ax.set_ylim(1,200000)
ax.set_ylabel("每行写入耗时（微秒，对数轴）")
ax.set_title("写入被放大的更狠：一次提交从 653 µs 变成 52,111 µs（79.8 倍）",fontsize=13)
ax.set_xticks(x); ax.set_xticklabels(labels3,fontsize=10)
for bars,vals in ((b1,fs),(b2,ss)):
    for bb,v in zip(bars,vals):
        ax.text(bb.get_x()+bb.get_width()/2,v*1.12,f"{v:,.1f} µs",ha="center",va="bottom",fontsize=9.5)
ax.legend(fontsize=9); ax.grid(axis="y",ls=":",alpha=.45)
plt.tight_layout(); plt.savefig("p3_write.png"); plt.close()
print("ok")
