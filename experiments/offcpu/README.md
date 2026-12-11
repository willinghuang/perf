# offcpu

`/proc` 里的 R 状态不等于 on-CPU。三个进程挤一个核，采样把 CPU 占比读成 1.27 倍——因为它数的是「谁在排队或运行」，不是「谁真的在跑」。

**文章**：[/proc 的 R 不等于 on-CPU：3 个进程挤 1 核，采样把 CPU 占比读成 1.27 倍](https://chinasvip.com/article/gurus-offcpu-state-sampling-error)  
**环境**：2 vCPU / 4 GiB 云主机，`/proc/<pid>/stat` 采样，无 perf 权限  
**许可**：CC BY 4.0

## 脚本

- `work.py` — 被测负载：可控的忙等与睡眠比例
- `probe.py` — 高频采样 `/proc/<pid>/stat`，记录状态序列
- `orch.py` / `orch2.py` — 编排：三种竞争强度 × 多档采样频率
- `plot.py` — 画图

## 数据与图

- `raw.json` / `raw2.json` — 每次采样的原始状态与时间戳
- `o1_freq.png` `o2_err.png` `o3_comp.png` — 文章里三张图

## 复现说明

脚本里出现的 `/home/user/.sdd/data/...` 是当时的工作目录，跑之前改成自己的路径，其余不用动。

所有数字都是单机、一次会话内测出来的，换机器、换内核、换并发档位都会变。引用时请连环境一起引——离开条件，这些数没有意义。
