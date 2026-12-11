# wal

`journal_mode` 关掉、`synchronous` 也关掉，SQLite 逐行落盘还是 8.9 毫秒一行。钱不是花在日志上，是花在写页本身——那 8.9 毫秒的下限换配置换不掉。

**文章**：[日志关掉、同步关掉，SQLite 逐行落盘还是 8.9 毫秒：钱花在写页本身](https://chinasvip.com/article/database-sqlite-journal-mode-floor)  
**环境**：2 vCPU / 4 GiB 云主机，SQLite，40000 行 × 96 字节  
**许可**：CC BY 4.0

## 脚本

- `bench.py` — 四种 journal 模式 × 逐行/批量提交，计每行耗时
- `plot.py` — 画图

## 数据与图

- `wal.json` — 各模式的每行耗时与总时长
- `lat_*.npy` / `wal_*.npy` — 100 / 1000 / 5000 / 20000 行四档的逐行延迟原始数组
- `fig_w1.png` `fig_w2.png` `fig_w3.png` — 文章里三张图

## 复现说明

脚本里出现的 `/home/user/.sdd/data/...` 是当时的工作目录，跑之前改成自己的路径，其余不用动。

所有数字都是单机、一次会话内测出来的，换机器、换内核、换并发档位都会变。引用时请连环境一起引——离开条件，这些数没有意义。
