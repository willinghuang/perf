# cachehier

云主机报给你的缓存规格不等于你能用到的。按 1 MiB 到 256 MiB 逐档扫带宽，32 MiB 之后曲线直接折下去，再往上是内存带宽不是缓存带宽。

**文章**：[lscpu 报 L3 有 97.5 MiB，实测 32 MiB 就掉一半：云主机的缓存规格不能按字面规划](https://chinasvip.com/article/cloud-l3-reported-vs-usable)  
**环境**：2 vCPU / 4 GiB 云主机（`lscpu` 报 L3 97.5 MiB，实测 32 MiB 就到顶）  
**许可**：CC BY 4.0

## 脚本

- `bench.py` — 主扫描：各工作集大小的带宽与延迟
- `bench2.py` / `bench3.py` — 补充场景：块大小、跨核干扰
- `neighbor.py` / `neighbor2.py` — 相邻 vCPU 抢占时的带宽变化
- `steal.py` — 读 `/proc/stat` 的 steal 时间，确认是不是邻居在抢
- `plot.py` — 画图

## 数据与图

- `cache.json` `bw2.json` — 主扫描与补充扫描的原始结果
- `neighbor.json` `neighbor2.json` `steal.json` — 干扰场景结果
- `fig1_bw.png` `fig2_lat.png` `fig3_neighbor.png` — 文章里三张图

## 复现说明

脚本里出现的 `/home/user/.sdd/data/...` 是当时的工作目录，跑之前改成自己的路径，其余不用动。

所有数字都是单机、一次会话内测出来的，换机器、换内核、换并发档位都会变。引用时请连环境一起引——离开条件，这些数没有意义。
