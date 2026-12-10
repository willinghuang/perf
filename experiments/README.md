# 实验原始文件

这里的每个目录对应 chinasvip.com 上的一篇文章，装的是那篇文章实际跑过的东西：
测量脚本、原始结果、出图脚本。文章正文里的结论都能在这里翻到对应的数字。

公开的标准是"能复跑"和"能核对"，不是"齐全"：实验过程里产生的数据库文件、
磁盘镜像、几百 MB 的原始日志没有放进来，那些换台机器也复现不出同样的字节。

| 目录 | 对应文章 | 内容 |
| --- | --- | --- |
| `asyncdep/` | [FastAPI 里一个同步 def 拖慢 15 倍](https://chinasvip.com/article/fastapi-async-def-blocking-15x) | 三种写法的应用、压测脚本、原始 JSON 与四张图 |
| `cachehier/` | [云主机的 L3 与标称值差多少](https://chinasvip.com/article/cloud-l3-reported-vs-usable) | 带宽/延迟/邻居干扰三组测量与出图 |
| `cpusample/` | [/proc/stat 的累积计数为什么会滞后](https://chinasvip.com/article/diag-cpu-cumulative-window-lag) | 2385 个采样的三元组、尖峰事件、统计与出图 |
| `exception-cost/` | [Python 异常在热路径上的实际开销](https://chinasvip.com/article/py-exception-cost-hot-path) | 三个基准脚本：抛异常、分支、内存占用 |
| `hist/` | [直方图分桶把 P99 抬高了 13.9 倍](https://chinasvip.com/article/loadtest-histogram-bucket-quantization) | 逐次采样 CSV、分析脚本、复跑批次 |
| `offcpu/` | [off-CPU 采样的系统性误差](https://chinasvip.com/article/gurus-offcpu-state-sampling-error) | 采集探针、编排脚本、原始 JSON 与三张对比图 |
| `proxycache/` | [Nginx 代理缓存命中比回源还慢](https://chinasvip.com/article/nginx-proxy-cache-hit-slower-than-origin) | 四组 nginx 配置、上游与应用、压测客户端、原始结果 |
| `ratelimit/` | [固定窗口限流的边界突发](https://chinasvip.com/article/gateway-rate-limiter-window-burst) | 三类限流实现的模拟器、固定轨迹与出图 |
| `upsert/` | [SQLite 的 REPLACE 触发级联删除，慢 1560 倍](https://chinasvip.com/article/sqlite-replace-delete-insert-cascade-1560x) | 两种写法的对照脚本、5 轮原始记录、外键实验 |
| `wal/` | [SQLite journal 模式的下限](https://chinasvip.com/article/database-sqlite-journal-mode-floor) | 基准脚本、四档延迟数组、出图 |

规格库不在实验目录里：`data/gpu-specs.json` 是全站 GPU 数字的唯一来源，
21 张卡的显存、带宽、FP16 稠密算力与 TDP，逐字段带厂商来源 URL、来源分级
（official / official-system / third-party）和抓取日期。

## 怎么跑

脚本是当时直接跑的，没有做参数化改造，路径、端口、并发度都写死在里面。
换个环境跑需要改的通常是三处：数据文件路径、被测服务地址、绑核或限额设置。
每篇文章正文的「测量条件」一节写了当时的机器规格与命令，先对一下再跑。

Python 脚本只依赖标准库，绘图用 matplotlib。前端压测脚本是 Node.js。
