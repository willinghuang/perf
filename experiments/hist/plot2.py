import json, collections
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager as fm

fm.fontManager.addfont('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
plt.rcParams['font.family'] = 'Noto Sans CJK JP'
plt.rcParams['axes.unicode_minus'] = False

R = json.load(open('result2.json'))
cs = ['1', '8', '64']
labels_x = ['并发 1', '并发 8', '并发 64']

fig, ax = plt.subplots(figsize=(9.4, 5.2))
x = np.arange(len(cs))
bw = 0.2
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
        ax.text(px, v * 1.13, f'{v/1000:.2f}', ha='center', fontsize=8)
ex = series[0][1]
b10 = series[2][1]
for i in range(len(cs)):
    ax.text(x[i], ex[i] * 0.40, f'10 毫秒桶偏差 {b10[i]/ex[i]:.1f} 倍', ha='center', fontsize=9, color='#c53030')
ax.set_yscale('log')
ax.set_xticks(x)
ax.set_xticklabels(labels_x)
ax.set_ylabel('p50 请求耗时（毫秒，对数轴）')
ax.set_xlabel('压测客户端并发连接数（服务端绑 0 核，客户端绑 1 核）')
ax.set_title('同一个 p50，四种记法：桶越粗，低分位错得越离谱', fontsize=12)
ax.grid(axis='y', alpha=.3, ls=':')
ax.legend(fontsize=9, loc='upper left')
plt.tight_layout()
plt.savefig('h1_p50_bucket.png', dpi=130)
plt.close()

fig, ax = plt.subplots(figsize=(9.4, 5.2))
ws = [1, 10, 100, 1000, 10000, 50000]
qs = [('0.5', 'p50', '#2b6cb0'), ('0.9', 'p90', '#2f855a'), ('0.99', 'p99', '#d69e2e'), ('0.999', 'p99.9', '#c53030')]
for qkey, qname, col in qs:
    for k, c in enumerate(['1', '64']):
        ys = [R[c]['hist'][str(w)][qkey] / R[c]['exact'][qkey] for w in ws]
        ax.plot(ws, ys, marker='o' if k == 0 else 's', ms=4, ls='-' if k == 0 else '--',
                color=col, label=f'{qname} · 并发 {c}')
ax.axhline(1.05, color='gray', ls=':', lw=1)
ax.axhline(0.95, color='gray', ls=':', lw=1)
ax.text(1.2, 1.12, '上下 5% 容差带', fontsize=9, color='gray')
ax.set_xscale('log')
ax.set_yscale('log')
ax.set_xlabel('直方图桶宽（微秒，对数轴）')
ax.set_ylabel('桶化读数 除以 全样本精确值（对数轴，1.0 为无偏）')
ax.set_title('桶宽多大才够：同一组桶宽，在并发 1 和并发 64 上结论相反', fontsize=12)
ax.grid(alpha=.3, ls=':')
ax.legend(fontsize=8, ncol=2)
plt.tight_layout()
plt.savefig('h2_width_sweep.png', dpi=130)
plt.close()

us = sorted(float(l.split(',')[0]) for l in open('run_c1.csv'))
ms = [float(l.split(',')[1]) for l in open('run_c1.csv')]
cap = 2500
sub = [v for v in us if v <= cap]
fig, ax = plt.subplots(figsize=(9.4, 5.0))
ax.hist(sub, bins=125, color='#2b6cb0', alpha=.75,
        label=f'hrtime 微秒时间戳（真实分布，绘制前 {len(sub)} 条）')
cnt = collections.Counter(int(v) for v in ms)
tot = len(ms)
for k in (0, 1, 2, 3):
    h = cnt.get(k, 0) / tot * len(ms) / 125.0
    ax.bar(k * 1000 + 500, h, width=880, color='#c53030', alpha=.5,
           label='Date.now 毫秒差值（每 1 毫秒一个台阶）' if k == 0 else None)
ax.set_xlim(0, cap)
ax.set_xlabel('单次请求耗时（微秒）')
ax.set_ylabel('样本数（微秒直方图与折算后的毫秒桶）')
ax.set_title('毫秒时间戳把 p50 从 0.72 毫秒抬到 1 毫秒：39% 偏差来自记录精度', fontsize=12)
ax.annotate('精确 p50 = 718 微秒', xy=(730, 26), xytext=(1120, 185), fontsize=10,
            arrowprops=dict(arrowstyle='->', color='#2b6cb0'))
ax.annotate('毫秒读数 p50 = 1000 微秒', xy=(520, 95), xytext=(1320, 300), fontsize=10, color='#c53030',
            arrowprops=dict(arrowstyle='->', color='#c53030'))
ax.grid(axis='y', alpha=.3, ls=':')
ax.legend(fontsize=8, loc='upper right')
plt.tight_layout()
plt.savefig('h3_ms_clock.png', dpi=130)
plt.close()
print('ok')