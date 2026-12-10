import asyncio, time
from fastapi import FastAPI
from starlette.concurrency import run_in_threadpool

app = FastAPI()

@app.get("/ab20")
async def ab20():
    time.sleep(0.02)            # 阻塞调用写在 async def 里
    return {"ok": 1}

@app.get("/sb20")
def sb20():
    time.sleep(0.02)            # 普通 def，框架丢进线程池
    return {"ok": 1}

@app.get("/aa20")
async def aa20():
    await asyncio.sleep(0.02)   # 真异步
    return {"ok": 1}

@app.get("/at20")
async def at20():
    await run_in_threadpool(time.sleep, 0.02)   # 显式交给线程池
    return {"ok": 1}

@app.get("/sb50")
def sb50():
    time.sleep(0.05)
    return {"ok": 1}

@app.get("/at50")
async def at50():
    await run_in_threadpool(time.sleep, 0.05)
    return {"ok": 1}

@app.get("/fast")
async def fast():
    return {"ok": 1}
