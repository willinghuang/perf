# asyncdep

同一段 20 毫秒的阻塞调用：写在 `async def` 里把事件循环钉死，吞吐 49 次/秒；改成 `def` 丢进线程池，同一份逻辑 761 次/秒。差别不在代码写得对不对，在它被谁执行。

**文章**：[async def 里一个 20 毫秒阻塞调用：吞吐锁死在 49 次/秒，同一端点改 def 到 761](https://chinasvip.com/article/fastapi-async-def-blocking-15x)  
**环境**：2 vCPU / 4 GiB 云主机，FastAPI 0.116.0 + uvicorn 0.40.0，单 worker  
**许可**：CC BY 4.0

## 脚本

- `app.py` — 被测应用，两条路由：`async def` 里直接阻塞、`def` 走 anyio 线程池
- `client.js` — k6 压测脚本，按并发档位扫
- `probe.js` — 小并发探针，量第一个请求的排队延迟
- `mix.py` / `mix2.py` — 混合负载：阻塞端点与正常端点同跑，看互相拖累
- `run.py` — 编排：起服务、逐档跑、收 rps 与 CPU
- `plot.py` — 把 results.json 画成文章里的图

## 数据与图

- `results.json` — 每档的 rps、p50、CPU 占用
- `mix.json` / `mix2.json` — 混合负载结果
- `run.out` — 完整运行日志
- `f1_rps.png` `f2_p50_cpu.png` `f3_pool40.png` `f4_starvation.png` — 文章里四张图

## 复现说明

脚本里出现的 `/home/user/.sdd/data/...` 是当时的工作目录，跑之前改成自己的路径，其余不用动。

所有数字都是单机、一次会话内测出来的，换机器、换内核、换并发档位都会变。引用时请连环境一起引——离开条件，这些数没有意义。
