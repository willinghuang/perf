import asyncio
PORT=18461
BODY=b'{"ok":true}'
async def handle(r,w):
    try:
        while True:
            await r.readuntil(b'\r\n\r\n')
            w.write(b'HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Length: %d\r\n\r\n'%len(BODY)+BODY)
            await w.drain()
    except Exception: pass
    finally:
        try: w.close()
        except Exception: pass
async def main():
    s=await asyncio.start_server(handle,'127.0.0.1',PORT,backlog=2048)
    print('up',PORT,flush=True)
    async with s: await s.serve_forever()
asyncio.run(main())
