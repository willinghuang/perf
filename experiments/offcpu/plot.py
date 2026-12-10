import json, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams['font.sans-serif'] = ['Noto Sans CJK JP']
plt.rcParams['axes.unicode_minus'] = False
D = '/home/user/.sdd/data/offcpu'
r1 = json.load(open(f'{D}/raw.json'))
r2 = json.load(open(f'{D}/raw2.json'))

# 图1：两种睡眠长度下，R/S 采样占比随频率 vs 真实
fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), dpi=140)
for ax, case, title in zip(axes, ['plain_6_4', 'short_6_0.5'],
                          ['长睡眠 6 ms 算 + 4 ms 睡', '短睡眠 6 ms 算 + 0.5 ms 睡']):
    rows = [r for r in r1 if r['case'] == case]
    f = [r['freq'] for r in rows]
    R = [r['share']['R'] * 100 for r in rows]
    S = [r['share']['S'] * 100 for r in rows]
    x = np.arange(len(f)); w = 0.36
    ax.bar(x - w / 2, R, w, label='采样得 R 占比（on-CPU 代理）', color='#c0392b')
    ax.bar(x + w / 2, S, w, label='采样得 S 占比（off-CPU 代理）', color='#2980b9')
    tr = rows[0]['cpu'] / rows[0]['wall'] * 100
    ts = rows[0]['sleep'] / rows[0]['wall'] * 100
    ax.axhline(tr, ls='--', color='#7f1d1d', lw=1.2)
    ax.axhline(ts, ls=':', color='#1e3a8a', lw=1.2)
    bx = dict(facecolor='white', alpha=0.85, edgecolor='none', pad=1.2)
    ax.text(-0.48, tr + 1.0, f'真实 on-CPU {tr:.1f}%', ha='left', fontsize=8,
            color='#7f1d1d', bbox=bx)
    ax.text(-0.48, ts + 1.0, f'真实 off-CPU {ts:.1f}%', ha='left', fontsize=8,
            color='#1e3a8a', bbox=bx)
    for i, (a, b) in enumerate(zip(R, S)):
        ax.text(i - w / 2, a + 1, f'{a:.1f}', ha='center', fontsize=7)
        ax.text(i + w / 2, b + 1, f'{b:.1f}', ha='center', fontsize=7)
    ax.set_xticks(x); ax.set_xticklabels([f'{int(v)} Hz' for v in f], fontsize=8)
    ax.set_ylim(0, 105); ax.set_ylabel('时间占比（%）')
    ax.set_title(title, fontsize=10)
    ax.legend(fontsize=7, loc='upper center', ncol=2, frameon=False)
    ax.grid(axis='y', alpha=0.25)
fig.suptitle('/proc/<pid>/stat 状态采样：同一负载、四档频率，R/S 占比与真实值对照', fontsize=11)
fig.tight_layout(rect=[0, 0, 1, 0.94])
fig.savefig(f'{D}/o1_freq.png')

# 图2：off-CPU 估计的相对误差（真实/估计）
fig, ax = plt.subplots(figsize=(8.2, 4.0), dpi=140)
labels = ['长睡眠\n100 Hz', '长睡眠\n500 Hz', '长睡眠\n2000 Hz', '长睡眠\n8000 Hz',
          '短睡眠\n100 Hz', '短睡眠\n500 Hz', '短睡眠\n2000 Hz', '短睡眠\n8000 Hz']
rows = [r for r in r1 if r['case'] == 'plain_6_4'] + [r for r in r1 if r['case'] == 'short_6_0.5']
err = [r['offcpu_err_ratio'] for r in rows]
cols = ['#c0392b' if e < 0.95 else ('#e67e22' if e > 1.05 else '#2e7d32') for e in err]
bars = ax.bar(range(len(err)), err, color=cols, width=0.62)
for i, e in enumerate(err):
    ax.text(i, e + 0.03, f'{e:.2f}', ha='center', fontsize=8)
ax.axhline(1.0, color='k', lw=1)
ax.text(len(err) - 0.4, 1.02, '比值 1.0 = 估计与真实一致', ha='right', fontsize=8)
ax.set_xticks(range(len(err))); ax.set_xticklabels(labels, fontsize=7.5)
ax.set_ylabel('真实 off-CPU ÷ 采样估计（倍）')
ax.set_ylim(0, 1.5)
ax.set_title('把 S+D 占比当时长估计：短睡眠档高估 88%（0.53），长睡眠低频档低估 21%（1.27）', fontsize=9.5)
ax.grid(axis='y', alpha=0.25)
fig.tight_layout()
fig.savefig(f'{D}/o2_err.png')

# 图3：竞争组
fig, ax = plt.subplots(figsize=(8.4, 4.2), dpi=140)
rows = [r for r in r2 if r['freq'] == 2000]
lbl = [f"{r['peers']} 进程\n抢 1 核" for r in rows]
x = np.arange(len(rows)); w = 0.26
true = [r['cpu_share_true'] * 100 for r in rows]
Rs = [r['R'] * 100 for r in rows]
Rminus = [r['R_minus_rd_share'] * 100 for r in rows]
ax.bar(x - w, true, w, label='真实 on-CPU（进程自报 CPU/墙钟）', color='#2e7d32')
ax.bar(x, Rs, w, label='state 采样得 R 占比', color='#c0392b')
ax.bar(x + w, Rminus, w, label='R 减 run_delay 占比', color='#8e44ad')
for i in range(len(rows)):
    ax.text(i - w, true[i] + 1.2, f'{true[i]:.1f}', ha='center', fontsize=8)
    ax.text(i, Rs[i] + 1.2, f'{Rs[i]:.1f}', ha='center', fontsize=8)
    ax.text(i + w, Rminus[i] + 1.2, f'{Rminus[i]:.1f}', ha='center', fontsize=8)
    ax.text(i, 96, f"R / 真实 = {Rs[i]/true[i]:.2f}×", ha='center', fontsize=8, color='#7f1d1d')
ax.set_xticks(x); ax.set_xticklabels(lbl, fontsize=8.5)
ax.set_ylabel('时间占比（%）'); ax.set_ylim(0, 105)
ax.set_title('有竞争时 R 包含了排队时间：2 进程高估 1.29 倍，直接减 run_delay 又扣过头', fontsize=9.5)
ax.legend(fontsize=7.5, frameon=False, loc='lower left')
ax.grid(axis='y', alpha=0.25)
fig.tight_layout()
fig.savefig(f'{D}/o3_comp.png')
print('done')