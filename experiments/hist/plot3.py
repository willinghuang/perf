import json, math
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager as fm

fm.fontManager.addfont('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
plt.rcParams['font.family'] = 'Noto Sans CJK JP'
plt.rcParams['axes.unicode_minus'] = False
R = json.load(open('result2.json'))

# ---------- 图1 重画 ----------
cs = ['1', '8', '64']
labels_x = ['并发 1', '并发 8', '并发 64']
fig, ax = plt.subplots(figsize=(9.4, 5.2))
x = np.arange(len(cs)); bw = 0.2
series = [
    ('全样本精确值', [R[c]['exact']['0.5'] for c in cs], '#2b6cb0'),
    ('1 毫秒桶', [R[c]['hist']['1000']['0.5'] for c in cs], '#c53030'),
    ('10 毫秒桶', [R[c]['hist']['10000']['0.5'] for c in cs], '#d69e2e'),
    ('50 毫秒桶', [R[c]['hist']['50000']['0.5'] for c in cs], '#805ad5'),
]
for i, (lab, vals, col) in enumerate(series):
    pos = x + (i - 1.5) * bw
    ax.bar(pos, vals, bw, label=lab, color=col)
    for px, v in zip(pos, vals):
        ax.text(px, v * 1.10, f'{v/1000:.2f}', ha='center', fontsize=8)
ax.set_yscale('log'); ax.set_ylim(0.45, 260000)
ax.set_xticks(x); ax.set_xticklabels(labels_x)
ax.set_ylabel('p50 请求耗时（毫秒，对数轴）')
ax.set_xlabel('压测客户端并发连接数（服务端绑 0 核，客户端绑 1 核）')
ax.set_title('同一个 p50，四种记法：桶越粗，低分位错得越离谱', fontsize=12)
ex = series[0][1]; b10 = series[2][1]
for i in range(len(cs)):
    ax.annotate(f'{b10[i]/ex[i]:.1f} 倍', xy=(x[i] - 0.2, b10[i] * 1.35), ha='center', fontsize=9, color='#c53030')
ax.grid(axis='y', alpha=.3, ls=':')
ax.legend(fontsize=9, loc='upper left')
plt.tight_layout(); plt.savefig('h1_p50_bucket.png', dpi=130); plt.close()

# ---------- 图3 重画：累积分布 + 分位对比 ----------
us = sorted(float(l.split(',')[0]) for l in open('run_c1.csv'))

ms = sorted(float(l.split(',')[1]) for l in open('run_c1.csv'))
def cdf(arr):
    n = len(arr)
    return [i / n for i in range(1, n + 1)]
fig, axes = plt.subplots(1, 2, figsize=(11.6, 4.8))
ax = axes[0]
ax.plot(us, cdf(us), color='#2b6cb0', lw=1.6, label='hrtime 微秒时间戳')
ax.step(np.array(ms) * 1000.0, cdf(ms), color='#c53030', lw=1.6, where='post', label='Date.now 毫秒差值')
ax.set_xlim(0, 2600); ax.set_ylim(0, 1.0)
ax.axhline(0.5, color='gray', ls=':', lw=1)
ax.axvline(718, color='#2b6cb0', ls=':', lw=1)
ax.axvline(1000, color='#c53030', ls=':', lw=1)
ax.set_xlabel('单次请求耗时（微秒）'); ax.set_ylabel('累积占比（0 到 1）')
ax.set_title('并发 1：累积分布，毫秒时钟把曲线走成台阶', fontsize=11)
ax.annotate('精确 p50 718 微秒', xy=(718, 0.5), xytext=(1150, 0.25), fontsize=9,
            arrowprops=dict(arrowstyle='->', color='#2b6cb0'))
ax.annotate('毫秒读数 p50 1000 微秒', xy=(1000, 0.55), xytext=(1300, 0.78), fontsize=9, color='#c53030',
            arrowprops=dict(arrowstyle='->', color='#c53030'))
ax.grid(alpha=.3, ls=':'); ax.legend(fontsize=8, loc='lower right')

ax = axes[1]
qs = [('0.5', 'p50'), ('0.9', 'p90'), ('0.99', 'p99'), ('0.999', 'p99.9')]
xx = np.arange(len(qs)); w = 0.36
a = [R['1']['exact'][k] for k, _ in qs]
b = [R['1']['exact_ms_clock'][k] * 1000 for k, _ in qs]
ax.bar(xx - w / 2, a, w, label='hrtime 微秒时间戳', color='#2b6cb0')
ax.bar(xx + w / 2, b, w, label='Date.now 毫秒差值', color='#c53030')
for i in range(len(qs)):
    ax.text(xx[i] - w / 2, a[i] * 1.12, f'{a[i]:.0f}', ha='center', fontsize=8)
    ax.text(xx[i] + w / 2, b[i] * 1.12, f'{b[i]:.0f}', ha='center', fontsize=8)
    ax.text(xx[i], max(a[i], b[i]) * 2.2, f'{(b[i]/a[i]-1)*100:+.0f}%', ha='center', fontsize=9, color='#c53030')
ax.set_yscale('log'); ax.set_ylim(400, 30000)
ax.set_xticks(xx); ax.set_xticklabels([n for _, n in qs])
ax.set_ylabel('分位读数（微秒，对数轴）'); ax.set_xlabel('分位数（并发 1，34904 条样本）')
ax.set_title('毫秒时钟的偏差随分位升高而消失', fontsize=11)
ax.grid(axis='y', alpha=.3, ls=':'); ax.legend(fontsize=8, loc='upper left')
plt.tight_layout(); plt.savefig('h3_ms_clock.png', dpi=130); plt.close()
print('ok')
