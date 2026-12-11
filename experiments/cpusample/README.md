# cpusample

累计平均是最会骗人的一个指标。40 秒满载只把窗口平均值抬高 5.3 个百分点，而那一刻真实的 CPU 是 100%——因为 40 秒里只有 2 秒是新数据。

**文章**：[累计平均报 13.6%，真实 100%：40 秒满载只把它抬高 5.3 个百分点](https://chinasvip.com/article/diag-cpu-cumulative-window-lag)  
**环境**：2 vCPU / 4 GiB 云主机，纯 `/proc/stat` 采样，无 PMU  
**许可**：CC BY 4.0

## 脚本

- `run.py` / `run2.py` — 采样窗口实验：固定窗口 vs 逐次采样
- `cfg.py` — 窗口宽度、采样频率等参数
- `ov.py` — 覆盖率计算：窗口里有多少是真实观测
- `an.py` / `an2.py` / `an3.py` — 三种口径的对比分析
- `fix.py` / `fix2.py` — 改用短窗口 + 增量采样的对照实现
- `tbl.py` — 生成文章里的对照表
- `plot.py` — 画图

## 数据与图

- `result.json` — 主实验每轮读数
- `spikes.json` `spikes2.json` — 不同尖峰宽度下的丢失情况
- `step.json` — 阶跃负载的响应曲线
- `c1_windows.png` `c2_spike_loss.png` `c3_cum_curve.png` — 文章里三张图

## 复现说明

脚本里出现的 `/home/user/.sdd/data/...` 是当时的工作目录，跑之前改成自己的路径，其余不用动。

所有数字都是单机、一次会话内测出来的，换机器、换内核、换并发档位都会变。引用时请连环境一起引——离开条件，这些数没有意义。
