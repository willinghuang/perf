# hist

同一批 34904 条延迟，中位数真值 0.718 毫秒，10 毫秒的桶读出来是 10 毫秒，差 13.9 倍。桶宽不是统计细节，它直接决定你看到的是 0.7 还是 10。

**文章**：[同一批 34904 条实测延迟：中位数真值 0.718 毫秒，10 毫秒桶读成 10 毫秒，差 13.9 倍](https://chinasvip.com/article/loadtest-histogram-bucket-quantization)  
**环境**：2 vCPU / 4 GiB 云主机，nginx + k6  
**许可**：CC BY 4.0

## 脚本

- `client.js` — k6 压测，产出原始逐请求延迟
- `clk.js` — 量客户端时钟精度，排除计数误差
- `cfg.py` — 桶宽与并发档位
- `ovl.py` / `ovl2.py` / `ovl3.py` — 把直方图桶反推回真实分布，三种重叠加法
- `fix1.py` / `fix2.py` — 改用对数桶 / 百分位直报的对照
- `an2.py` / `analyze.py` / `sum.py` — 统计与汇总
- `nginx.conf` — 被测 nginx 配置
- `plot2.py` / `plot3.py` — 画图

## 数据与图

- `run_c1.csv` `run_c8.csv` `run_c64.csv` 等 5 个` — 各并发档的逐请求延迟
- `lat1.txt` / `lat_test.txt` — 单次原始延迟序列
- `result.json` / `result2.json` — 汇总结果
- `h1_p50_bucket.png` `h2_width_sweep.png` `h3_ms_clock.png` — 文章里三张图

## 复现说明

脚本里出现的 `/home/user/.sdd/data/...` 是当时的工作目录，跑之前改成自己的路径，其余不用动。

所有数字都是单机、一次会话内测出来的，换机器、换内核、换并发档位都会变。引用时请连环境一起引——离开条件，这些数没有意义。
