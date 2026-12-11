# reload4s：nginx reload 会不会切断在途请求

nginx 1.18.0 单 worker，上游是 asyncio 慢接口（/slow?ms=N），客户端绑 1 号核。

- `run.py` 风暴实验：并发 12、每 4 秒 reload、40 秒，接口耗时 500/3000/4500/6000 ms → r1.json（84 个 6 秒请求零失败）
- `t2.py` 信号实验：12 个在途请求，300 ms 时发 reload / quit / stop → r2.json（stop 断在 317 ms；quit + worker_shutdown_timeout 2s 断在 2318 ms）
- `t3.py` 进程实验：6 秒请求 + 每 2 秒 reload，采样 worker 数与 RSS → r3.json（进程数 1→4→1）

结论：reload 与 quit 不打断在途请求，老 worker 干完才退；真正切断的是 stop，以及 worker_shutdown_timeout 到点。
