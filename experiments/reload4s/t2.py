import subprocess, os, json, time, shutil, signal, socket, threading
import http.client

D = "/home/user/.sdd/data/reload4s"
NGX = "/tmp/ngxsd"
CONF = """
worker_processes 1;
__SHUT__
error_log __DIR__/error.log warn;
pid __DIR__/nginx.pid;
events { worker_connections 256; }
http {
  access_log off;
  client_body_temp_path __DIR__/cb;
  proxy_temp_path __DIR__/pt;
  fastcgi_temp_path __DIR__/fc;
  uwsgi_temp_path __DIR__/uw;
  scgi_temp_path __DIR__/sc;
  server {
    listen 18720;
    location / {
      proxy_pass http://127.0.0.1:18440;
      proxy_http_version 1.1;
      proxy_set_header Connection "";
      proxy_read_timeout 60s;
    }
  }
}
"""


def mkconf(shut):
    if os.path.exists(NGX):
        shutil.rmtree(NGX)
    for sub in ("cb", "pt", "fc", "uw", "sc"):
        os.makedirs(NGX + "/" + sub)
    body = CONF.replace("__DIR__", NGX)
    if shut is None:
        body = body.replace("__SHUT__", "")
    else:
        body = body.replace("__SHUT__", "worker_shutdown_timeout " + str(shut) + "s;")
    open(NGX + "/nginx.conf", "w").write(body)


def nginx(args):
    return subprocess.run(["nginx", "-p", NGX, "-c", NGX + "/nginx.conf"] + args,
                          stderr=subprocess.DEVNULL)


def port_open(p):
    s = socket.socket(); s.settimeout(0.3)
    try:
        s.connect(("127.0.0.1", p)); return True
    except Exception:
        return False
    finally:
        s.close()


def one_request(ms, out, idx):
    t0 = time.perf_counter()
    try:
        c = http.client.HTTPConnection("127.0.0.1", 18720, timeout=40)
        c.request("GET", "/slow?ms=" + str(ms))
        r = c.getresponse()
        r.read()
        c.close()
        out[idx] = (r.status, round((time.perf_counter() - t0) * 1000))
    except Exception as e:
        out[idx] = (type(e).__name__, round((time.perf_counter() - t0) * 1000))


def case(action, ms, shut, n=4, reps=3):
    res = []
    for _ in range(reps):
        be = subprocess.Popen(["/opt/python3.12/bin/python3", D + "/be.py"],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(50):
            if port_open(18440):
                break
            time.sleep(0.1)
        mkconf(shut)
        if nginx([]).returncode != 0:
            raise RuntimeError("start failed shut=" + str(shut))
        time.sleep(0.4)
        out = [None] * n
        ths = [threading.Thread(target=one_request, args=(ms, out, i)) for i in range(n)]
        for t in ths:
            t.start()
        time.sleep(0.3)
        if action == "reload":
            nginx(["-s", "reload"])
        elif action == "quit":
            nginx(["-s", "quit"])
        elif action == "stop":
            nginx(["-s", "stop"])
        for t in ths:
            t.join(timeout=45)
        try:
            nginx(["-s", "stop"])
        except Exception:
            pass
        time.sleep(0.3)
        be.send_signal(signal.SIGTERM); be.wait()
        res.append([r for r in out])
    flat = [r for rep in res for r in rep]
    ok = sum(1 for r in flat if r and r[0] == 200)
    return {"action": action, "ms": ms, "shut": shut, "reps": reps, "n": len(flat),
            "ok": ok, "rows": flat}


out = []
for action, ms, shut, reps in [("reload", 3000, None, 3), ("quit", 3000, None, 3),
                               ("stop", 3000, None, 3), ("quit", 6000, 2, 3),
                               ("quit", 6000, None, 3)]:
    d = case(action, ms, shut, reps=reps)
    out.append(d)
    print(action, "ms=" + str(ms), "shut=" + str(shut), "ok=" + str(d["ok"]) + "/" + str(d["n"]),
          json.dumps(d["rows"], ensure_ascii=False), flush=True)
json.dump(out, open(D + "/r2.json", "w"), ensure_ascii=False)