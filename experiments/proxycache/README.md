# proxycache

开缓存本该更快，实测命中比回源慢 2.6 倍：256 KB 响应每请求 7 毫秒，其中 6.8 毫秒花在打开和读取缓存文件上。省下的是上游 CPU，付出的是本地磁盘。

**文章**：[proxy_cache 命中比回源慢 2.6 倍：256 KB 响应每请求 7 毫秒，其中 6.8 毫秒在开缓存文件](https://chinasvip.com/article/nginx-proxy-cache-hit-slower-than-origin)  
**环境**：2 vCPU / 4 GiB 云主机，nginx + 本地源站  
**许可**：CC BY 4.0

## 脚本

- `upstream.py` — 本地源站，固定大小响应
- `client.js` — k6 压测
- `nginx_c1.conf` ~ `nginx_c4.conf` — 四种缓存配置：关闭、开缓存、换缓存键、放到 tmpfs
- `run.py` ~ `run4.py` — 逐一跑四种配置并收集
- `wrongkey.json` — 缓存键写错时的命中率实验
- `openstat.json` — 单请求里的 open/read 耗时拆分
- `plot.py` / `plot2.py` — 画图

## 数据与图

- `results.json` / `results_shm.json` — 磁盘缓存与 tmpfs 缓存的结果
- `summary.json` — 四组对比汇总
- `keytest.json` `openconc.json` — 缓存键与 open 并发实验
- `f1_rps_latency.png` `f2_cpu_vs_wall.png` `f3_open_scale.png` `f4_cache_key.png` — 文章里四张图

## 复现说明

脚本里出现的 `/home/user/.sdd/data/...` 是当时的工作目录，跑之前改成自己的路径，其余不用动。

所有数字都是单机、一次会话内测出来的，换机器、换内核、换并发档位都会变。引用时请连环境一起引——离开条件，这些数没有意义。
