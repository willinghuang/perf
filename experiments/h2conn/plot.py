#!/opt/python3.12/bin/python3
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
import numpy as np

FP = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
fm.fontManager.addfont(FP)
plt.rcParams["font.family"] = "Noto Sans CJK JP"
plt.rcParams["axes.unicode_minus"] = False
D = "/home/user/.sdd/data/h2h1/"
r3 = json.load(open(D + "r3.json"))
r4 = json.load(open(D + "r4.json"))
r2 = json.load(open(D + "r2.json"))

# ---------- p1: 每请求服务端 CPU ----------
labels = ["4 KB\nh1 单连接串行", "4 KB\nh2 单连接串行", "4 KB\nh1 100 连接", "4 KB\nh2 1 连接 100 流",
          "256 KB\nh1 单连接串行", "256 KB\nh2 单连接串行", "256 KB\nh1 100 连接", "256 KB\nh2 1 连接 100 流",
          "4 KB\nh1 每请求新连接", "256 KB\nh1 每请求新连接"]
vals = [r3["h1_4k"]["cpu_us_per_req"], r3["h2def_4k"]["cpu_us_per_req"],
        r4["h1par_4k"]["cpu"], r4["h2par_4k"]["cpu"],
        r3["h1_256k"]["cpu_us_per_req"], r3["h2def_256k"]["cpu_us_per_req"],
        r4["h1par_256k"]["cpu"], r4["h2par_256k"]["cpu"],
        r2["h1_freshconn_4k"]["cpu_us_per_req"], r2["h1_freshconn_256k"]["cpu_us_per_req"]]
colors = ["#2f6f9f"] * 4 + ["#b5651d"] * 4 + ["#8b1a1a"] * 2
fig, ax = plt.subplots(figsize=(11, 5.4))
bars = ax.bar(range(len(vals)), vals, color=colors, width=0.62)
ax.set_yscale("log")
ax.set_ylabel("每请求服务端 CPU（微秒，对数轴）")
ax.set_title("同一台机器、同一份文件：连接方式决定每请求 CPU（nginx 1.18.0 + TLS1.2 全握手）")
ax.set_xticks(range(len(vals)))
ax.set_xticklabels(labels, fontsize=9, rotation=12)
for b, v in zip(bars, vals):
    ax.text(b.get_x() + b.get_width() / 2, v * 1.12, "%.1f" % v, ha="center", va="bottom", fontsize=9)
ax.grid(axis="y", alpha=0.3)
ax.set_ylim(8, 2000)
plt.tight_layout()
plt.savefig(D + "p1_cpu.png", dpi=130)
plt.close()

# ---------- p2: 吞吐（rps）对比 ----------
fig, ax = plt.subplots(figsize=(9.5, 4.8))
groups = ["4 KB 单连接串行", "4 KB 100 路并发", "256 KB 单连接串行", "256 KB 100 路并发"]
h1 = [r3["h1_4k"]["rps_med"], r4["h1par_4k"]["rps"], r3["h1_256k"]["rps_med"], r4["h1par_256k"]["rps"]]
h2 = [r3["h2def_4k"]["rps_med"], r4["h2par_4k"]["rps"], r3["h2def_256k"]["rps_med"], r4["h2par_256k"]["rps"]]
x = np.arange(len(groups))
w = 0.36
b1 = ax.bar(x - w / 2, h1, w, label="HTTP/1.1", color="#2f6f9f")
b2 = ax.bar(x + w / 2, h2, w, label="HTTP/2", color="#b5651d")
for bars in (b1, b2):
    for b in bars:
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 250, "%d" % b.get_height(),
                ha="center", va="bottom", fontsize=9)
ax.set_xticks(x)
ax.set_xticklabels(groups)
ax.set_ylabel("实测吞吐（请求/秒）")
ax.set_ylim(0, 23000)
ax.set_title("并发收益：h2 用 1 条连接拿到了 h1 用 100 条连接的吞吐")
ax.legend()
ax.grid(axis="y", alpha=0.3)
plt.tight_layout()
plt.savefig(D + "p2_rps.png", dpi=130)
plt.close()

# ---------- p3: http2_max_requests 默认 1000 的连接轮换 ----------
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 4.4))
lab = ["4 KB\n20000 请求", "256 KB\n3000 请求"]
cc = [r3["h2def_4k"]["connects"], r3["h2def_256k"]["connects"]]
cc2 = [r3["h2big_4k"]["connects"], r3["h2big_256k"]["connects"]]
xx = np.arange(2)
a1.bar(xx - 0.18, cc, 0.34, label="http2_max_requests=1000（默认）", color="#b5651d")
a1.bar(xx + 0.18, cc2, 0.34, label="http2_max_requests=100000", color="#2f6f9f")
for i, (p, q) in enumerate(zip(cc, cc2)):
    a1.text(i - 0.18, p + 0.4, "%d 条" % p, ha="center", fontsize=9)
    a1.text(i + 0.18, q + 0.4, "%d 条" % q, ha="center", fontsize=9)
a1.set_xticks(xx)
a1.set_xticklabels(lab)
a1.set_ylabel("一整批请求用掉的 TCP 连接数")
a1.set_ylim(0, 24)
a1.set_title("默认上限 1000：每满 1000 请求换一条连接")
a1.legend(fontsize=8)
a1.grid(axis="y", alpha=0.3)

wall = [r3["h2def_4k"]["wall_med_ms"], r3["h2def_256k"]["wall_med_ms"]]
wall2 = [r3["h2big_4k"]["wall_med_ms"], r3["h2big_256k"]["wall_med_ms"]]
a2.bar(xx - 0.18, wall, 0.34, color="#b5651d", label="默认 1000")
a2.bar(xx + 0.18, wall2, 0.34, color="#2f6f9f", label="调大 100000")
for i, (p, q) in enumerate(zip(wall, wall2)):
    a2.text(i - 0.18, p + 30, "%.0f ms" % p, ha="center", fontsize=9)
    a2.text(i + 0.18, q + 30, "%.0f ms" % q, ha="center", fontsize=9)
a2.set_xticks(xx)
a2.set_xticklabels(lab)
a2.set_ylabel("整批请求墙钟耗时（毫秒）")
a2.set_ylim(0, 2100)
a2.set_title("连接从 20 条降到 1 条，墙钟只动 0.4%")
a2.legend(fontsize=8)
a2.grid(axis="y", alpha=0.3)
plt.tight_layout()
plt.savefig(D + "p3_conn.png", dpi=130)
plt.close()
print("ok")
