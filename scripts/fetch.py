"""从 chinasvip.com 拉取最新数据覆盖本地 data/。

用标准库，不引入依赖——仓库是给别人看的数据集，clone 下来不该还要装环境。
有变化才写文件，配合 GitHub Actions 的 git diff，可以在数据没变时不产生空提交。
"""
from __future__ import annotations

import json
import sys
import urllib.request
from pathlib import Path

BASE = "https://chinasvip.com"
DATA = Path(__file__).resolve().parent.parent / "data"

SOURCES = [
    (f"{BASE}/bench/table.csv", "bench-table.csv"),
    (f"{BASE}/api/bench.json", "bench.json"),
    (f"{BASE}/api/triage.json", "triage.json"),
    (f"{BASE}/api/gpu-ledger.json", "gpu-ledger.json"),
]


def fetch(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "perf-truth-table-refresh/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def main() -> int:
    changed = []
    DATA.mkdir(parents=True, exist_ok=True)
    for url, name in SOURCES:
        try:
            body = fetch(url)
        except Exception as exc:  # 网络问题不该让整个任务失败退出
            print(f"skip {name}: {exc}", file=sys.stderr)
            continue
        # 校验一下确实是 JSON，避免把错误页写进数据文件
        if name.endswith(".json"):
            try:
                json.loads(body.decode("utf-8-sig"))
            except Exception as exc:
                print(f"skip {name}: invalid json ({exc})", file=sys.stderr)
                continue
        target = DATA / name
        old = target.read_bytes() if target.exists() else b""
        if old != body:
            target.write_bytes(body)
            changed.append(name)

    print("changed: " + (", ".join(changed) if changed else "none"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())