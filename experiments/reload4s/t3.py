import subprocess, os, json, time, shutil, signal, socket, threading

D = "/home/user/.sdd/data/reload4s"
NGX = "/tmp/ngxw"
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
  server {
    listen 18730;
    location / { proxy_pass http://127.0.0.1:18440; proxy_http_version 1.1;
                 proxy_set_header Connection ""; proxy_read_timeout 60s; }
  }
}
"""


def port_open(p):
    s = socket.socket(); s.settimeout(0.3)
    try:
        s.connect(("127.0.0.1", p)); return True
    except Exception:
        return False
    finally:
        s.close()


def nginx(args):
    return subprocess.run(["nginx", "-p", NGX, "-c", NGX + "/nginx.conf"] + args,
                          stderr=subprocess.DEVNULL)


def workers():
    try:
        master = int(open(NGX + "/nginx.pid").read().strip())
    except Exception:
        return []
    out = subprocess.run(["ps", "-eo", "pid,ppid,rss,args"], capture_output=True, text=True).stdout
    rows = []
    for ln in out.splitlines():
        parts = ln.split()
        if len(parts) < 4:
            continue
        try:
            ppid = int(parts[1])
        except ValueError:
            continue
        if ppid == master and "worker" in ln:
            rows.append((int(parts[0]), int(parts[2])))
    return rows


if os.path.exists(NGX):
    shutil.rmtree(NGX)
for sub in ("cb", "pt", "fc", "uw", "sc"):
    os.makedirs(NGX + "/" + sub)
open(NGX + "/nginx.conf", "w").write(CONF.replace("__DIR__", NGX))

be = subprocess.Popen(["/opt/python3.12/bin/python3", D + "/be.py"],
                      stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
for _ in range(50):
    if port_open(18440):
        break
    time.sleep(0.1)
nginx([])
time.sleep(0.5)

samples = []
stop_at = time.perf_counter() + 24
t0 = time.perf_counter()


def sampler():
    while time.perf_counter() < stop_at:
        w = workers()
        samples.append([round((time.perf_counter() - t0) * 1000), len(w),
                        sum(x[1] for x in w) // 1024])
        time.sleep(0.25)


def reloader():
    while time.perf_counter() < stop_at - 1:
        time.sleep(2)
        if time.perf_counter() >= stop_at - 1:
            break
        nginx(["-s", "reload"])
        samples.append([round((time.perf_counter() - t0) * 1000), -1, -1])


p = subprocess.Popen(["taskset", "-c", "1", "/opt/python3.12/bin/python3", D + "/cli.py",
                      "18730", "6000", "24", "12"], stdout=subprocess.PIPE, text=True)
ths = [threading.Thread(target=sampler), threading.Thread(target=reloader)]
for t in ths:
    t.start()
out, _ = p.communicate()
for t in ths:
    t.join()
nginx(["-s", "stop"])
time.sleep(0.3)
be.send_signal(signal.SIGTERM); be.wait()
d = json.loads(out.strip().splitlines()[-1])
d["samples"] = samples
json.dump(d, open(D + "/r3.json", "w"), ensure_ascii=False)
print("n=" + str(d["n"]), json.dumps(d["outcomes"], ensure_ascii=False),
      "max_workers=" + str(max(s[1] for s in samples)),
      "max_rss_kb=" + str(max(s[2] for s in samples)))