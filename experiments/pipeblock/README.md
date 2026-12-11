# pipeblock：管道写满 64 KB 之后

`os.pipe()` 默认容量 65536 字节（`F_GETPIPE_SZ`）。写满后 `write` 阻塞在 `pipe_write`，进程 state=S、utime/stime 全 0。

- `exp3.py`：读端每 10 ms 读 1 KB，写端连续写 200 × 1 KB → 第 65 KB 起阻塞 1031 ms，全程 2362 ms（84.7 KB/s）；同量写文件 63 ms
- `exp4.py`：无读端写 1 MB，0.5 s 后读 `/proc/<pid>/stat` 与 `wchan` → state=S、wchan=pipe_write、ctxt_voluntary=1
- `timeline.json`：逐次写入的累计时刻

每次写 1 KB 的成本：管道 1.0 µs，文件 316 µs（仅这台机器的文件系统）。
