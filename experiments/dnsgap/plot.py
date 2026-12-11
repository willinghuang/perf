import json, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
fm.fontManager.addfont("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
plt.rcParams["font.family"]="Noto Sans CJK JP"; plt.rcParams["axes.unicode_minus"]=False
import numpy as np
r1=json.load(open("r1.json")); r2=json.load(open("r2.json")); r3=json.load(open("r3.json")); r5=json.load(open("r5.json"))
BLUE="#4C78A8"; RED="#D65F5F"; GREEN="#54A24B"

# 图1 组件单价（对数）
labels=["DNS 解析\n(getaddrinfo)","DNS 原始查询\n(UDP A 记录)","TCP 建连\n(connect)","TLS 握手\n(仅握手)","应用内缓存命中\n(字典)"]
vals=[r1["getaddrinfo"][0]*1000, r1["udp_A"][0]*1000, r2["connect_only"]["median"]*1000, r5["tls_handshake_ms"]*1000, 0.0511]
fig,ax=plt.subplots(figsize=(11,6),dpi=150)
bars=ax.bar(labels,vals,color=[BLUE,BLUE,RED,RED,GREEN],width=.6)
ax.set_yscale("log"); ax.set_ylim(0.01,60000)
ax.set_ylabel("单次耗时（微秒，对数轴）")
ax.set_title("建立一个短连接要付的三笔往返：4,690 + 10,150 + 22,340 微秒",fontsize=13)
for b,v in zip(bars,vals):
    ax.text(b.get_x()+b.get_width()/2, v*1.15, f"{v:,.1f} µs" if v>=1 else f"{v:.3f} µs", ha="center", va="bottom", fontsize=9)
ax.tick_params(axis="x",labelsize=9.5); ax.grid(axis="y",ls=":",alpha=.45)
ax.annotate("缓存命中比再解析快 9.2 万倍",xy=(4,0.0511),xytext=(2.1,0.15),fontsize=10,color="#2E7D32",
            arrowprops=dict(arrowstyle="->",color="#2E7D32"))
plt.tight_layout(); plt.savefig("p1_cost.png"); plt.close()

# 图2 并发扩展
ths=[1,8,16]; thr=[r2["lookups_per_s_1thread"],r2["lookups_per_s_8thread"],r2["lookups_per_s_16thread"]]
fig,ax=plt.subplots(figsize=(9.5,5.6),dpi=150)
x=np.arange(len(ths)); w=.36
b1=ax.bar(x-w/2,thr,w,label="实测解析吞吐（次/秒）",color=BLUE)
ideal=[thr[0]*t for t in ths]
b2=ax.bar(x+w/2,ideal,w,label="按 1 线程线性外推（次/秒）",color="#B0B0B0")
ax.set_xticks(x); ax.set_xticklabels([f"{t} 线程" for t in ths],fontsize=10)
ax.set_ylabel("每秒完成的解析次数（次/秒）"); ax.set_ylim(0,4200)
ax.set_title("并发能摊薄解析器，摊不掉每个线程的 4.69 ms 等待",fontsize=13)
for bars,vals in ((b1,thr),(b2,ideal)):
    for bb,v in zip(bars,vals):
        ax.text(bb.get_x()+bb.get_width()/2, v+60, f"{v:,.0f}", ha="center", va="bottom", fontsize=9)
ax.legend(fontsize=9); ax.grid(axis="y",ls=":",alpha=.45)
plt.tight_layout(); plt.savefig("p2_scale.png"); plt.close()

# 图3 请求量-建立成本（换算）
n=[100,1000,10000]
setup=r1["getaddrinfo"][0]+r2["connect_only"]["median"]+r5["tls_handshake_ms"]
per=r5["fresh_req_ms"]; work=per-setup
fig,ax=plt.subplots(figsize=(9.8,5.6),dpi=150)
s=[setup*i/1000 for i in n]; wk=[work*i/1000 for i in n]
ax.bar([f"{v:,} 个请求" for v in n], s, color=RED, width=.5, label=f"连接建立（每个 {setup:.2f} ms）")
ax.bar([f"{v:,} 个请求" for v in n], wk, bottom=s, color=BLUE, width=.5, label=f"请求本身（每个 {work:.2f} ms）")
for i,v in enumerate(n):
    ax.text(i, s[i]/2, f"{s[i]:.1f} s", ha="center", va="center", color="white", fontsize=10)
    ax.text(i, s[i]+wk[i]+12, f"合计 {s[i]+wk[i]:.0f} s", ha="center", fontsize=10)
ax.set_ylabel("累计耗时（秒）"); ax.set_ylim(0,800)
ax.set_title("短连接客户端：1 万个请求里 372 秒花在建连，只有 265 秒在真正的请求上",fontsize=12.5)
ax.legend(fontsize=9,loc="upper left"); ax.grid(axis="y",ls=":",alpha=.45)
plt.tight_layout(); plt.savefig("p3_total.png"); plt.close()
print("setup",setup,"work",work,"per",per)
