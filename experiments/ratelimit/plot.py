import json, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

fm.fontManager.addfont("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
plt.rcParams["font.family"] = "Noto Sans CJK JP"
plt.rcParams["axes.unicode_minus"] = False

D = json.load(open("sim.json"))
rows = {r["name"]: r for r in D["rows"]}
LABEL = {"fixed": "固定窗口", "token": "令牌桶(桶=10)", "sliding": "滑动日志"}
COLOR = {"fixed": "#c0392b", "token": "#1a6fd6", "sliding": "#00998c"}

# 图1：跨窗口边界每 100ms 的放行数（分组柱，避免折线被 100 压平）
fig, ax = plt.subplots(figsize=(8.4, 4.2), dpi=140)
keys = [0.9, 1.0, 1.1, 1.2]
w = 0.26
for i, nm in enumerate(("fixed", "token", "sliding")):
    buck = dict((round(b, 1), n) for b, n in rows[nm]["buckets"])
    ys = [buck.get(k, 0) for k in keys]
    pos = [j + (i - 1) * w for j in range(len(keys))]
    ax.bar(pos, ys, width=w, color=COLOR[nm], label=LABEL[nm])
    for x, y in zip(pos, ys):
        ax.text(x, y + 2, str(y), ha="center", fontsize=8.5)
ax.axhline(10, color="#bbb", ls=":", lw=1)
ax.text(2.78, 12, "配额 10 个/100ms", fontsize=9, color="#888")
ax.annotate("跨边界 0.2 秒内放行 200 个\n（两个窗口各 100）", xy=(1.0, 100), xytext=(1.15, 74),
            fontsize=9, color="#c0392b",
            arrowprops=dict(arrowstyle="->", color="#c0392b", lw=1))
ax.set_xticks(range(len(keys)))
ax.set_xticklabels(["%.1fs" % k for k in keys])
ax.set_xlabel("按 100ms 分桶的时间（秒）")
ax.set_ylabel("该 100ms 内放行的请求数（个）")
ax.set_title("同一份突发：固定窗口跨边界连放 200 个，另外两种放完 100 就停", fontsize=11)
ax.set_ylim(0, 118)
ax.legend(fontsize=9)
ax.grid(axis="y", alpha=.25)
fig.tight_layout(); fig.savefig("c1_boundary.png"); plt.close(fig)

# 图2：任意 1 秒滑动窗口里的最大放行数
fig, ax = plt.subplots(figsize=(7.2, 4.2), dpi=140)
names = ["fixed", "token", "sliding"]
vals = [rows[n]["worst1s"] for n in names]
bars = ax.bar([LABEL[n] for n in names], vals, color=[COLOR[n] for n in names], width=.5)
ax.axhline(100, color="#444", ls="--", lw=1.2)
ax.text(2.42, 104, "配置的上限 100/s", fontsize=9, color="#444")
for b, v in zip(bars, vals):
    ax.text(b.get_x() + b.get_width()/2, v + 4, str(v), ha="center", fontsize=11)
ax.set_ylim(0, 220)
ax.set_ylabel("任意 1 秒内最大放行数（个）")
ax.set_title("同一份到达轨迹：固定窗口放到 200（2 倍），其余两种不超 100", fontsize=11)
ax.grid(axis="y", alpha=.25)
fig.tight_layout(); fig.savefig("c2_worst1s.png"); plt.close(fig)

# 图3：稳态收敛 + 资源成本
fig, (a1, a2) = plt.subplots(1, 2, figsize=(9.2, 4.0), dpi=140)
st = {r["name"]: r for r in D["steady"]}
a1.bar([LABEL[n] for n in names], [st[n]["admitted"] for n in names],
       color=[COLOR[n] for n in names], width=.5)
a1.axhline(500, color="#444", ls="--", lw=1.2)
a1.text(2.35, 510, "理论 500（100/s × 5s）", fontsize=9)
for i, n in enumerate(names):
    a1.text(i, st[n]["admitted"] + 12, str(st[n]["admitted"]), ha="center", fontsize=10)
a1.set_ylim(0, 640)
a1.set_ylabel("5 秒放行总数（个）")
a1.set_title("稳态 200 到达/秒：三者都收敛到配额", fontsize=11)
a1.grid(axis="y", alpha=.25)

x = range(3)
a2.bar([i - .17 for i in x], [rows[n]["cpu_us"] for n in names], width=.32,
       color="#1a6fd6", label="单次判定（µs）")
a2.bar([i + .17 for i in x], [rows[n]["mem_kb"] for n in names], width=.32,
       color="#f0a020", label="状态内存（KB）")
a2.set_xticks(list(x)); a2.set_xticklabels([LABEL[n] for n in names])
a2.set_ylabel("µs / KB（同一坐标轴，仅示意量级）")
a2.set_title("代价不在 CPU：滑动日志多花 4.1 KB 状态", fontsize=11)
a2.legend(fontsize=8)
a2.grid(axis="y", alpha=.25)
fig.tight_layout(); fig.savefig("c3_steady_cost.png"); plt.close(fig)
print("ok")
