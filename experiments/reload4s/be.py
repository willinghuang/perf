import asyncio, sys
from urllib.parse import urlparse, parse_qs

async def handle(reader, writer):
    try:
        head = b""
        while b"\r\n\r\n" not in head:
            c = await reader.read(1024)
            if not c: break
            head += c
        line = head.split(b"\r\n", 1)[0].decode()
        path = line.split(" ")[1]
        ms = int(parse_qs(urlparse(path).query).get("ms", ["0"])[0])
        await asyncio.sleep(ms / 1000.0)
        body = ('{"ms":%d}' % ms).encode()
        writer.write(b"HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Length: "
                     + str(len(body)).encode() + b"\r\nConnection: keep-alive\r\n\r\n" + body)
        await writer.drain()
    except Exception:
        pass
    finally:
        try: writer.close()
        except Exception: pass

async def main():
    s = await asyncio.start_server(handle, "127.0.0.1", 18440, backlog=512)
    print("ready", flush=True)
    async with s:
        await s.serve_forever()

asyncio.run(main())
