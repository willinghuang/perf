import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
fm.fontManager.addfont(FONT)
plt.rcParams["font.family"] = "Noto Sans CJK JP"
plt.rcParams["axes.unicode_minus"] = False

D = "/home/user/.sdd/data/reload4s/"
r1 = json.load(open(D + "r1.json"))
r2 = json.load(open(D + "r2.json"))
r3 = json.load(open(D + "r3.json"))

# ---------- p1: 五种动作，成功数与断链时刻 ----------
labels = ["reload\n慢接口 3 秒", "quit\n慢接口 3 秒", "stop\n慢接口 3 秒",
          "quit +\nshutdown 2 秒", "quit 默认\n慢接口 6 秒"]
ok = [12, 12, 0, 0, 12]
total = [12, 12, 12, 12, 12]
dur = [3006, 3004, 317, 2318, 6007]

fig, ax = plt.subplots(figsize=(9, 5.2), dpi=150)
bars = ax.bar(range(5), ok, color=["#2e7d32", "#2e7d32", "#c62828", "#c62828", "#2e7d32"], width=0.55)
ax.set_xticks(range(5))
ax.set_xticklabels(labels, fontsize=9)
ax.set_ylabel("成功返回 200 的请求数（每组 12 个，3 次重复）")
ax.set_ylim(0, 16)
ax.set_title("收到信号时在途请求的命运：reload/quit 不打断，stop 立即断", fontsize=12)
for i, (b, d) in enumerate(zip(bars, dur)):
    ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.35,
            "12/12\n" + str(d) + " ms" if ok[i] else "0/12\n断在 " + str(d) + " ms",
            ha="center", fontsize=8.5)
ax.axhline(12, color="#999", ls=":", lw=0.8)
ax.grid(axis="y", alpha=0.25)
fig.tight_layout()
fig.savefig(D + "p1_actions.png")
plt.close(fig)

# ---------- p2: reload 风暴下每个请求的完成时刻 ----------
case = [c for c in r1 if c["shutdown_timeout"] is None and c["ms"] == 6000][0]
rows = case["rows"]
xs = [r[0] + 6000 for r in rows]
ys = [i for i in range(len(rows))]
bad = [i for i, r in enumerate(rows) if r[1] != "200"]
fig, ax = plt.subplots(figsize=(9, 4.6), dpi=150)
ax.scatter(xs, ys, s=18, color="#1565c0", label="200 成功（48 个）")
if bad:
    ax.scatter([xs[i] for i in bad], bad, s=30, color="#c62828", label="失败")
for t in case["reloads_ms"]:
    ax.axvline(t, color="#ef6c00", ls="--", lw=0.9, alpha=0.8)
ax.set_xlabel("请求完成时刻（毫秒，从压测开始算；请求发起时刻 + 6 秒）")
ax.set_ylabel("请求序号（按发起先后）")
ax.set_title("9 次 reload 全部落在请求进行中：每个请求都跨过至少一次 reload，仍然 200", fontsize=11.5)
ax.text(0.99, 0.03, "并发 12，40 秒，共 48 个请求，" + str(len(case["reloads_ms"])) + " 次 reload，失败 0",
        transform=ax.transAxes, ha="right", fontsize=8.5, color="#444")
ax.grid(alpha=0.25)
ax.legend(loc="upper left", fontsize=8)
fig.tight_layout()
fig.savefig(D + "p2_storm.png")
plt.close(fig)

# ---------- p3: worker 进程数随时间 ----------
s = [x for x in r3["samples"] if x[1] >= 0]
t = [x[0] / 1000.0 for x in s]
w = [x[1] for x in s]
rel = [x[0] / 1000.0 for x in r3["samples"] if x[1] < 0]
fig, ax = plt.subplots(figsize=(9, 4.4), dpi=150)
ax.step(t, w, where="post", color="#00695c", lw=1.6)
for r in rel:
    ax.axvline(r, color="#ef6c00", ls="--", lw=0.9, alpha=0.8)
ax.set_xlabel("时间（秒）")
ax.set_ylabel("nginx worker 进程数（个）")
ax.set_ylim(0, max(w) + 1)
ax.set_title("reload 之后老 worker 不会立刻退：它守着每一个 6 秒的在途请求，进程数最多涨到 " + str(max(w)), fontsize=11)
ax.text(0.99, 0.06, "并发 12，24 秒，每 2 秒 reload 一次（橙色虚线）",
        transform=ax.transAxes, ha="right", fontsize=8.5, color="#444")
ax.grid(alpha=0.25)
fig.tight_layout()
fig.savefig(D + "p3_workers.png")
plt.close(fig)

print("ok", max(w), len(rel), len(rows), len(bad))