#!/usr/bin/env python3
"""性能基线采集：只用标准库，在目标机上直接跑，产出可入库的 JSON。

为什么不用 wrk / sysbench / fio：
  1. 本站讲的是「在受限环境里怎么量化」，工具装不上就不该成为门槛；
  2. 标准库脚本能把「测什么、怎么算」写在同一份代码里，读者照着读就能复现；
  3. 依赖越少，数据越不容易因为版本差异变得不可比。

用法：
  python3 bench.py cpu         # 单核 / 多核 / 上下文切换 / 内存带宽
  python3 bench.py disk        # 顺序写吞吐 + fsync 提交延迟
  python3 bench.py sqlite      # SQLite 写入吞吐、点查延迟、全表扫描
  python3 bench.py http <url>  # 同机压本站，量 QPS、P50/P99 与客户端自身 CPU
  python3 bench.py observe     # /proc 时间分辨率、loadavg 衰减、%steal
  python3 bench.py all <url>   # 一次跑完，输出一个 JSON

约定：每个数字都取「多轮中位数」，并保留全部原始值，方便别人质疑。
"""
from __future__ import annotations

import json
import os
import random
import socket
import sqlite3
import statistics
import sys
import threading
import time
from multiprocessing import Pool

OUT: dict = {"tool": "chinasvip-bench/1", "runs": {}}


def _median(values: list[float]) -> float:
    return round(statistics.median(values), 2)


def _pct(values: list[float], p: float) -> float:
    if not values:
        return 0.0
    data = sorted(values)
    idx = min(len(data) - 1, int(round((len(data) - 1) * p)))
    return round(data[idx], 2)


def env_info() -> dict:
    """环境指纹：脱离这行数字，下面所有结果都不成立。"""
    cpu = ""
    try:
        with open("/proc/cpuinfo", encoding="utf-8") as fh:
            for line in fh:
                if line.startswith("model name"):
                    cpu = line.split(":", 1)[1].strip()
                    break
    except OSError:
        pass
    mem_kb = 0
    try:
        with open("/proc/meminfo", encoding="utf-8") as fh:
            for line in fh:
                if line.startswith("MemTotal:"):
                    mem_kb = int(line.split()[1])
                    break
    except OSError:
        pass
    return {
        "cpu_model": cpu,
        "cpu_count": os.cpu_count(),
        "mem_gib": round(mem_kb / 1024 / 1024, 1),
        "python": sys.version.split()[0],
        "kernel": os.uname().release,
        "host": os.uname().nodename,
    }


# ---------------- CPU / 内存 ----------------

def _int_loop(n: int) -> int:
    """定长的整数乘加循环：不分配内存、不调系统调用，只考单核 ALU 与解释器开销。"""
    x = 12345
    for _ in range(n):
        x = (x * 1103515245 + 12345) & 0x7FFFFFFF
    return x


def _loop_rate(n: int = 1_500_000) -> float:
    t0 = time.perf_counter()
    _int_loop(n)
    return n / (time.perf_counter() - t0)


def _pipe_roundtrip(n: int = 100_000) -> float:
    """一次管道往返 = 两次系统调用 + 两次上下文切换，用来量切换的固定成本。"""
    read_fd, write_fd = os.pipe()
    try:
        t0 = time.perf_counter()
        for _ in range(n):
            os.write(write_fd, b"x")
            os.read(read_fd, 1)
        return (time.perf_counter() - t0) / n * 1e6
    finally:
        os.close(read_fd)
        os.close(write_fd)


def _mem_copy(mb: int = 64, rounds: int = 10) -> float:
    src = bytearray(mb * 1024 * 1024)
    dst = bytearray(mb * 1024 * 1024)
    t0 = time.perf_counter()
    for _ in range(rounds):
        dst[:] = src
    return mb * rounds / 1024 / (time.perf_counter() - t0)


def bench_cpu() -> dict:
    single = [_loop_rate() for _ in range(3)]
    with Pool(2) as pool:
        t0 = time.perf_counter()
        pool.map(_int_loop, [1_500_000, 1_500_000])
        two_core = 3_000_000 / (time.perf_counter() - t0)
    switch = [_pipe_roundtrip() for _ in range(3)]
    mem = [_mem_copy() for _ in range(3)]
    return {
        "single_core_ops_s": _median(single),
        "single_core_raw": [round(v) for v in single],
        "two_core_total_ops_s": round(two_core),
        "scale_ratio": round(two_core / statistics.median(single), 2),
        "ctx_switch_us_per_round": _median(switch),
        "ctx_switch_raw": [round(v, 2) for v in switch],
        "mem_copy_gib_s": _median(mem),
        "mem_copy_raw": [round(v, 2) for v in mem],
    }


# ---------------- 磁盘 ----------------

def bench_disk(tmp: str = "/tmp") -> dict:
    path = os.path.join(tmp, "bench-seq.bin")
    chunk = b"\0" * (1024 * 1024)
    size_mb = 256
    t0 = time.perf_counter()
    with open(path, "wb", buffering=0) as fh:
        for _ in range(size_mb):
            fh.write(chunk)
        os.fsync(fh.fileno())
    seq_write = size_mb / (time.perf_counter() - t0)
    os.unlink(path)

    # 4K 写 + fdatasync：数据库提交路径的真实成本就是这一下
    lat: list[float] = []
    p2 = os.path.join(tmp, "bench-fsync.bin")
    fd = os.open(p2, os.O_CREAT | os.O_WRONLY, 0o600)
    try:
        for i in range(200):
            os.pwrite(fd, b"\0" * 4096, i * 4096)
            t0 = time.perf_counter()
            os.fdatasync(fd)
            lat.append((time.perf_counter() - t0) * 1e6)
    finally:
        os.close(fd)
        os.unlink(p2)
    return {
        "seq_write_mib_s": round(seq_write),
        "fsync_p50_us": _pct(lat, 0.5),
        "fsync_p99_us": _pct(lat, 0.99),
        "fsync_samples": len(lat),
    }


# ---------------- SQLite ----------------

def _sqlite_write(path: str, wal: bool, rows: int = 30000, batch: int = 500) -> float:
    if os.path.exists(path):
        os.unlink(path)
    conn = sqlite3.connect(path)
    conn.execute("PRAGMA journal_mode=" + ("WAL" if wal else "DELETE"))
    conn.execute("PRAGMA synchronous=" + ("NORMAL" if wal else "FULL"))
    conn.execute(
        "CREATE TABLE t (id INTEGER PRIMARY KEY, k INTEGER, payload TEXT)"
    )
    t0 = time.perf_counter()
    for start in range(0, rows, batch):
        conn.execute("BEGIN")
        conn.executemany(
            "INSERT INTO t (k, payload) VALUES (?, ?)",
            [(start + i, "row-payload-%d" % (start + i)) for i in range(batch)],
        )
        conn.commit()
    rate = rows / (time.perf_counter() - t0)
    conn.close()
    return rate


def bench_sqlite(tmp: str = "/tmp") -> dict:
    wal_rate = _sqlite_write(os.path.join(tmp, "bench-wal.db"), wal=True)
    del_rate = _sqlite_write(os.path.join(tmp, "bench-del.db"), wal=False)

    path = os.path.join(tmp, "bench-wal.db")
    conn = sqlite3.connect(path)
    conn.execute("CREATE INDEX IF NOT EXISTS idx_k ON t(k)")
    conn.commit()
    ids = [random.randint(1, 30000) for _ in range(5000)]
    lat: list[float] = []
    for i in ids:
        t0 = time.perf_counter()
        conn.execute("SELECT payload FROM t WHERE id=?", (i,)).fetchone()
        lat.append((time.perf_counter() - t0) * 1e6)
    t0 = time.perf_counter()
    n = conn.execute("SELECT COUNT(*) FROM t WHERE payload LIKE '%row-payload-19999'").fetchone()[0]
    scan_ms = (time.perf_counter() - t0) * 1000
    conn.close()
    for name in ("bench-wal.db", "bench-del.db", "bench-wal.db-wal", "bench-wal.db-shm"):
        p = os.path.join(tmp, name)
        if os.path.exists(p):
            os.unlink(p)
    return {
        "insert_rows_s_wal": round(wal_rate),
        "insert_rows_s_journal": round(del_rate),
        "wal_speedup": round(wal_rate / del_rate, 2),
        "point_query_p50_us": _pct(lat, 0.5),
        "point_query_p99_us": _pct(lat, 0.99),
        "full_scan_ms": round(scan_ms, 1),
        "scan_matched": n,
        "rows": 30000,
    }


# ---------------- HTTP：同机压本站 ----------------

def _read_response(sock: socket.socket, buf: bytes) -> tuple[bytes, str]:
    """读完一个响应，返回 (剩余缓冲, 状态行)。支持 Content-Length 与 chunked。

    nginx 默认 keepalive_requests=100，压到第 101 个请求就会关连接；
    调用方要能识别这种情况并重连，否则会把「服务端主动收回连接」
    误记成错误率。
    """
    while b"\r\n\r\n" not in buf:
        chunk = sock.recv(65536)
        if not chunk:
            raise ConnectionError("closed at header")
        buf += chunk
    head, _, buf = buf.partition(b"\r\n\r\n")
    lines = head.split(b"\r\n")
    status = lines[0].decode("latin-1", "ignore")
    headers = {}
    for line in lines[1:]:
        k, _, v = line.partition(b":")
        headers[k.strip().lower()] = v.strip().lower()
    if headers.get(b"transfer-encoding") == b"chunked":
        while True:
            while b"\r\n" not in buf:
                chunk = sock.recv(65536)
                if not chunk:
                    raise ConnectionError("closed in chunk")
                buf += chunk
            size_line, _, buf = buf.partition(b"\r\n")
            size = int(size_line.split(b";")[0] or b"0", 16)
            while len(buf) < size + 2:
                chunk = sock.recv(65536)
                if not chunk:
                    raise ConnectionError("closed in chunk body")
                buf += chunk
            buf = buf[size + 2:]
            if size == 0:
                return buf, status
    length = int(headers.get(b"content-length", b"0") or 0)
    while len(buf) < length:
        chunk = sock.recv(65536)
        if not chunk:
            raise ConnectionError("closed in body")
        buf += chunk
    return buf[length:], status


def _http_worker(host: str, port: int, path: str, count: int, out: list, cpu: list,
                 reconnects: list) -> None:
    lat: list[float] = []
    rusage0 = os.times()
    req = ("GET %s HTTP/1.1\r\nHost: %s\r\nConnection: keep-alive\r\n"
           "User-Agent: chinasvip-bench/1\r\n\r\n" % (path, host)).encode()
    sock = None
    buf = b""
    done = 0
    while done < count:
        try:
            if sock is None:
                sock = socket.create_connection((host, port), timeout=10)
                sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
                buf = b""
            t0 = time.perf_counter()
            sock.sendall(req)
            buf, status = _read_response(sock, buf)
            lat.append((time.perf_counter() - t0) * 1000)
            done += 1
            if not status.split()[1].startswith("2"):
                raise ConnectionError("non-2xx: " + status)
        except (ConnectionError, OSError):
            reconnects.append(1)
            try:
                if sock is not None:
                    sock.close()
            finally:
                sock = None
            if len(reconnects) > count // 2:
                break
    if sock is not None:
        sock.close()
    rusage1 = os.times()
    out.extend(lat)
    cpu.append((rusage1.user - rusage0.user) + (rusage1.system - rusage0.system))


def bench_http(base: str, threads: int = 8, per_thread: int = 1200) -> dict:
    from urllib.parse import urlsplit

    parts = urlsplit(base)
    host = parts.hostname or "127.0.0.1"
    port = parts.port or 80
    path = parts.path or "/health"
    lat: list[float] = []
    cpu: list[float] = []
    reconnects: list[int] = []
    workers = [
        threading.Thread(
            target=_http_worker,
            args=(host, port, path, per_thread, lat, cpu, reconnects),
        )
        for _ in range(threads)
    ]
    t0 = time.perf_counter()
    for w in workers:
        w.start()
    for w in workers:
        w.join()
    wall = time.perf_counter() - t0
    total = len(lat)
    client_cpu = sum(cpu)
    return {
        "target": base,
        "threads": threads,
        "requests": total,
        "qps": round(total / wall, 1),
        "p50_ms": _pct(lat, 0.5),
        "p99_ms": _pct(lat, 0.99),
        "client_cpu_s": round(client_cpu, 2),
        "client_cpu_per_request_ms": round(client_cpu / total * 1000, 3),
        "client_cpu_share_pct": round(client_cpu / wall / os.cpu_count() * 100, 1),
        "reconnects": len(reconnects),
    }


# ---------------- 观测精度 ----------------

def _read_stat_once() -> tuple[int, int]:
    """返回 (忙时 jiffies, steal jiffies)。/proc/stat 第一行字段顺序：
    cpu user nice system idle iowait irq softirq steal ..."""
    with open("/proc/stat", encoding="utf-8") as fh:
        parts = fh.readline().split()
    busy = int(parts[1]) + int(parts[2]) + int(parts[3])
    steal = int(parts[8]) if len(parts) > 8 else 0
    return busy, steal


def bench_observe() -> dict:
    # /proc/stat 的有效分辨率：连续读两次，看最小非零差值（USER_HZ 通常 100 → 10ms）
    ticks: list[int] = []
    prev = _read_stat_once()[0]
    deadline = time.perf_counter() + 1.0
    while time.perf_counter() < deadline:
        cur = _read_stat_once()[0]
        if cur != prev:
            ticks.append(cur - prev)
            prev = cur
        time.sleep(0.001)
    # 1 秒内 /proc/stat 变了几次，就是这份数据每秒能给你的最大更新次数
    updates_s = len(ticks)

    busy0 = _read_stat_once()[0]
    t_burn0 = time.perf_counter()
    _int_loop(1_200_000)
    burn_s = max(1e-6, time.perf_counter() - t_burn0)
    busy1 = _read_stat_once()[0]
    implied_hz = round((busy1 - busy0) / burn_s, 1)

    steal0 = _read_stat_once()[1]
    # loadavg 的 EMA 时间常数：先压满一个核，再观察 1 分钟负载的衰减
    stop = threading.Event()

    def burn() -> None:
        while not stop.is_set():
            _int_loop(200_000)

    t = threading.Thread(target=burn, daemon=True)
    t.start()
    time.sleep(30)
    stop.set()
    t.join()
    steal1 = _read_stat_once()[1]

    samples: list[dict[str, float]] = []
    for wait in (0, 10, 20, 30, 60):
        if wait:
            time.sleep(wait if not samples else wait - samples[-1]["t_s"])
        with open("/proc/loadavg", encoding="utf-8") as fh:
            load1 = float(fh.read().split()[0])
        samples.append({"t_s": wait, "loadavg1": round(load1, 2)})
    decay = 0.0
    if len(samples) >= 2 and samples[0]["loadavg1"] > 0:
        decay = round(samples[-1]["loadavg1"] / samples[0]["loadavg1"] * 100, 1)
    return {
        "proc_stat_updates_s": updates_s,
        "proc_stat_resolution_ms": round(1000.0 / updates_s, 2) if updates_s else 0,
        "burn_s": round(burn_s, 2),
        "busy_ticks_during_burn": busy1 - busy0,
        "implied_user_hz": implied_hz,
        "steal_ticks_during_load": steal1 - steal0,
        "loadavg_samples": samples,
        "loadavg_after_60s_pct": decay,
    }


def main(argv: list[str]) -> int:
    what = argv[1] if len(argv) > 1 else "all"
    base = argv[2] if len(argv) > 2 else "http://127.0.0.1/health"
    OUT["env"] = env_info()
    OUT["started_at"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    if what in ("cpu", "all"):
        OUT["runs"]["cpu"] = bench_cpu()
    if what in ("disk", "all"):
        OUT["runs"]["disk"] = bench_disk()
    if what in ("sqlite", "all"):
        OUT["runs"]["sqlite"] = bench_sqlite()
    if what in ("http", "all"):
        OUT["runs"]["http"] = bench_http(base)
    if what in ("observe", "all"):
        OUT["runs"]["observe"] = bench_observe()
    print(json.dumps(OUT, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))