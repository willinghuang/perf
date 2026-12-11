import json, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

fp = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
fm.fontManager.addfont(fp)
plt.rcParams["font.family"] = "Noto Sans CJK JP"
plt.rcParams["axes.unicode_minus"] = False

d = json.load(open("r2.json"))
rows = d["rows"]
names = [r["name"] for r in rows]
vals = [r["ns"] for r in rows]
base = dict((r["name"], r["ns"]) for r in rows)

# 图1：12 种写法单次开销
fig, ax = plt.subplots(figsize=(9.6, 6.0))
colors = ["#9aa0a6"] + ["#4c78a8"] * 3 + ["#7f7f7f"] * 2 + ["#e45756"] * 5 + ["#54a24b"] * 2
order = list(range(len(names)))[::-1]
ax.barh([names[i] for i in order], [vals[i] for i in order], color=[colors[i] for i in order], height=0.66)
for y, i in enumerate(order):
    ax.text(vals[i] + 0.7, y, f"{vals[i]:.2f}", va="center", fontsize=9)
ax.axvline(base["空循环基线"], color="#333333", ls="--", lw=1.2)
ax.text(base["空循环基线"] - 0.8, 9.2, f"空循环基线 {base['空循环基线']:.2f} ns", fontsize=9, color="#333333", ha="right")
ax.set_xlabel("每次迭代耗时（纳秒 / 次，2 vCPU 绑核 0 号核，5 次取中位数）")
ax.set_title("同一台机器、同一个循环体：12 种取名字写法的单次开销", fontsize=12)
ax.set_xlim(0, 66)
ax.grid(axis="x", ls=":", color="#cccccc")
ax.set_axisbelow(True)
plt.tight_layout(); plt.savefig("p1_all.png", dpi=140)

# 图2：换成"每 100 万次能省多少毫秒"，对数轴
items = [
    ("一次 Python 函数调用本身", base["全局函数调用"] - base["空循环基线"]),
    ("字典 d[k] → 局部变量", base["字典 d[k]"] - base["局部变量"]),
    ("全局函数 → 局部别名", base["全局函数调用"] - base["局部别名调用"]),
    ("实例方法 → 先取方法", base["实例方法调用"] - base["先取方法再调用"]),
    ("全局变量 → 局部变量", base["全局变量"] - base["局部变量"]),
    ("内建 len → 局部别名", base["内建 len 直读"] - base["内建 len 别名"]),
]
items.sort(key=lambda x: x[1])
labels = [f"{n}（{v:.2f} ns）" for n, v in items]
left = [v * 1e6 / 1e6 for _, v in items]  # 每次省 v ns → 100 万次省 v 毫秒
fig, ax = plt.subplots(figsize=(9.6, 4.6))
cols = ["#54a24b" if v < 3 else "#e45756" for _, v in items]
for y, ((n, v), c) in enumerate(zip(items, cols)):
    ax.hlines(y, 0.1, v, color=c, lw=1.4, ls="-")
    ax.plot([v], [y], marker="o", ms=9, color=c)
    ax.text(v * 1.15, y, f"{v:.2f} ms", va="center", fontsize=9, color=c)
ax.set_yticks(range(len(items)))
ax.set_yticklabels(labels, fontsize=9)
ax.set_xscale("log")
ax.set_xlabel("每执行 100 万次可省下的时间（毫秒，对数轴）")
ax.set_title("省在哪儿才划算：名字解析最多省 4.9 毫秒，省一次函数调用省 27 毫秒", fontsize=12)
ax.set_xlim(0.1, 90)
ax.grid(axis="x", ls=":", color="#cccccc")
ax.set_axisbelow(True)
plt.tight_layout(); plt.savefig("p2_payoff.png", dpi=140)

# 图3：观测窗口稳定性
sc = d["scale"]
fig, ax = plt.subplots(figsize=(9.6, 4.8))
mk = {"空循环基线": ("o", "#9aa0a6"), "全局函数调用": ("s", "#e45756"),
      "局部别名调用": ("^", "#4c78a8"), "实例方法调用": ("D", "#54a24b")}
for k, v in sc.items():
    xs = [int(x) for x in v.keys()]
    ys = [v[str(x)] for x in xs]
    m, c = mk[k]
    ax.plot(xs, ys, marker=m, color=c, label=k, lw=1.6, ms=6)
    for x, y in zip(xs, ys):
        if x in (100000, 4000000) or y > 65:
            ax.annotate(f"{y:.1f}", (x, y), textcoords="offset points",
                        xytext=(0, 9) if y > 65 else (-6, 8), fontsize=8, ha="center", color=c)
ax.annotate("500k 处 70.35：100 万次以下\n单次跑的噪声可达 +25%", xy=(500000, 70.35), xytext=(700000, 78),
            fontsize=9, color="#b8860b", arrowprops=dict(arrowstyle="->", color="#b8860b"))
ax.set_xscale("log")
ax.set_xlabel("单次运行的迭代次数（次，对数轴）")
ax.set_ylabel("每次迭代耗时（纳秒 / 次）")
ax.set_title("同一个函数换个观测窗口：4 万次和 400 万次差 4%，50 万次却跳到 70 纳秒", fontsize=12)
ax.set_ylim(15, 85)
ax.grid(ls=":", color="#cccccc")
ax.legend(fontsize=9)
ax.set_axisbelow(True)
plt.tight_layout(); plt.savefig("p3_window.png", dpi=140)
print("ok")
