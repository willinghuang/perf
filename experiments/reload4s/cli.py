import asyncio, sys, time, json, collections

PORT = int(sys.argv[1]); MS = int(sys.argv[2]); DUR = float(sys.argv[3]); CONC = int(sys.argv[4])

async def one():
    rd, w = await asyncio.open_connection("127.0.0.1", PORT)
    w.write(("GET /slow?ms=" + str(MS) + " HTTP/1.1\r\nHost: x\r\nConnection: keep-alive\r\n\r\n").encode())
    await w.drain()
    head = b""
    while b"\r\n\r\n" not in head:
        c = await rd.read(4096)
        if not c:
            raise ConnectionError("eof")
        head += c
    status = int(head.split(b" ")[1])
    hdr, body = head.split(b"\r\n\r\n", 1)
    n = 0
    for ln in hdr.split(b"\r\n"):
        if ln.lower().startswith(b"content-length:"):
            n = int(ln.split(b":")[1])
    left = n - len(body)
    while left > 0:
        c = await rd.read(left)
        if not c:
            raise ConnectionError("eof-body")
        left -= len(c)
    w.close()
    return status

T0 = time.perf_counter()

async def worker(stop, out):
    while time.perf_counter() < stop:
        t0 = time.perf_counter()
        try:
            st = await asyncio.wait_for(one(), timeout=MS / 1000.0 + 20)
            out.append([round((t0 - T0) * 1000), str(st)])
        except Exception as e:
            out.append([round((t0 - T0) * 1000), type(e).__name__])
        await asyncio.sleep(0)

async def main():
    stop = T0 + DUR
    out = []
    await asyncio.gather(*[worker(stop, out) for _ in range(CONC)])
    c = collections.Counter(x[1] for x in out)
    print(json.dumps({"ms": MS, "conc": CONC, "dur": DUR, "n": len(out),
                      "outcomes": dict(c), "rows": out}))

asyncio.run(main())