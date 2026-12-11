import subprocess, os, json, time, shutil, signal, socket

D = "/home/user/.sdd/data/reload4s"
NGX = "/tmp/ngxrl"
CONF = """
worker_processes 1;
error_log __DIR__/error.log warn;
pid __DIR__/nginx.pid;
events { worker_connections 1024; }
http {
  access_log off;
  client_body_temp_path __DIR__/cb;
  proxy_temp_path __DIR__/pt;
  fastcgi_temp_path __DIR__/fc;
  uwsgi_temp_path __DIR__/uw;
  scgi_temp_path __DIR__/sc;
  __SHUT__
  server {
    listen 18700;
    location / {
      proxy_pass http://127.0.0.1:18440;
      proxy_http_version 1.1;
      proxy_set_header Connection "";
      proxy_read_timeout 30s;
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


def port_open(p, host="127.0.0.1"):
    s = socket.socket()
    s.settimeout(0.3)
    try:
        s.connect((host, p))
        return True
    except Exception:
        return False
    finally:
        s.close()


def nginx(args):
    return subprocess.run(["nginx", "-p", NGX, "-c", NGX + "/nginx.conf"] + args,
                          stderr=subprocess.DEVNULL)


def run_case(shut, ms, dur=40, conc=12, reload_every=4):
    be = subprocess.Popen(["/opt/python3.12/bin/python3", D + "/be.py"],
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(50):
        if port_open(18440):
            break
        time.sleep(0.1)
    mkconf(shut)
    rc = nginx([]).returncode
    if rc != 0:
        raise RuntimeError("nginx start failed shut=" + str(shut) + " ms=" + str(ms))
    time.sleep(0.5)
    reloads = []
    t0 = time.perf_counter()

    def reloader(stop_at):
        while time.perf_counter() < stop_at:
            time.sleep(reload_every)
            if time.perf_counter() >= stop_at:
                break
            t = time.perf_counter()
            nginx(["-s", "reload"])
            reloads.append(round((t - t0) * 1000))

    import threading
    th = threading.Thread(target=reloader, args=(t0 + dur,))
    p = subprocess.Popen(["taskset", "-c", "1", "/opt/python3.12/bin/python3", D + "/cli.py",
                          "18700", str(ms), str(dur), str(conc)], stdout=subprocess.PIPE, text=True)
    th.start()
    out, _ = p.communicate()
    th.join()
    nginx(["-s", "stop"])
    time.sleep(0.4)
    be.send_signal(signal.SIGTERM)
    be.wait()
    d = json.loads(out.strip().splitlines()[-1])
    d["shutdown_timeout"] = shut
    d["reloads_ms"] = reloads
    return d


cases = []
for shut in (None, 10):
    for ms in (500, 3000, 4500, 6000):
        try:
            d = run_case(shut, ms)
            cases.append(d)
            print("shut=" + str(shut) + " ms=" + str(ms) + " n=" + str(d["n"]) + " " +
                  json.dumps(d["outcomes"], ensure_ascii=False) + " reloads=" + str(len(d["reloads_ms"])),
                  flush=True)
        except Exception as e:
            print("FAIL shut=" + str(shut) + " ms=" + str(ms) + " " + repr(e), flush=True)
        json.dump(cases, open(D + "/r1.json", "w"), ensure_ascii=False)