"""从 chinasvip.com 拉取最新数据覆盖本地 data/。

用标准库，不引入依赖——仓库是给别人看的数据集，clone 下来不该还要装环境。
有变化才写文件，配合 GitHub Actions 的 git diff，可以在数据没变时不产生空提交。
"""
from __future__ import annotations

import json
import re
import sys
import time
import urllib.request
from pathlib import Path

BASE = "https://chinasvip.com"
DATA = Path(__file__).resolve().parent.parent / "data"

SOURCES = [
    (f"{BASE}/bench/table.csv", "bench-table.csv"),
    (f"{BASE}/api/bench.json", "bench.json"),
    (f"{BASE}/api/triage.json", "triage.json"),
    (f"{BASE}/api/gpu-ledger.json", "gpu-ledger.json"),
    # 整份规格走合并，不整文件覆盖：站点只维护数字与来源，
    # arch/process/ecc 这些人工补的字段在仓库这边，覆盖会丢。
    (f"{BASE}/api/gpu-specs.json", "gpu-specs.json"),
]

# 站点是这些字段的唯一出处；其余字段（arch/process/form_factor/intra_link/ecc…）仓库自己维护。
SPEC_FIELDS = (
    "vendor", "memory_gb", "bandwidth_gbps",
    "fp64_tflops", "fp32_tflops", "tf32_tflops", "fp16_dense_tflops",
    "bf16_dense_tflops", "int8_tops", "fp8_dense_tflops", "fp16_sparse_tflops",
    "tdp_w", "source", "source_type",
)


def _spec_key(model: str) -> str:
    """卡名对齐用的键：去掉括号里的口径说明，忽略大小写与空格。

    站点叫 “B200（折算）”，仓库叫 “B200 (DGX B200 整机折算)”，同一条数据，
    按字面匹配会被当成两张卡——2026-12-19 第一次合并就这样造出了 13 张重复卡。
    """
    name = re.sub(r"[（(][^）)]*[）)]", "", str(model))
    return re.sub(r"\s+", "", name).lower()


def merge_gpu_specs(body: bytes) -> bytes:
    """把站点的整份规格合并进本地文件，返回要写入的字节。

    2026-12-19 的教训：站点内部字段叫 fp16_tflops，仓库文件叫 fp16_dense_tflops，
    两边各改各的，P40 的 0.183 TFLOPS 就这样在文件里变成了空值。现在改名只在
    站点出口做一次，仓库这边只负责合并，不再手抄。
    """
    remote = json.loads(body.decode("utf-8-sig"))
    path = DATA / "gpu-specs.json"
    local = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    if not local:
        return json.dumps(remote, ensure_ascii=False, indent=2).encode() + b"\n"

    order = [c["model"] for c in local.get("cards", [])]
    cards = {c["model"]: dict(c) for c in local.get("cards", [])}
    by_key = {_spec_key(c["model"]): c["model"] for c in local.get("cards", [])}
    filled, added = [], []
    for rc in remote.get("cards", []):
        name = rc.get("model")
        if not name:
            continue
        local_name = by_key.get(_spec_key(name))
        lc = cards.get(local_name) if local_name else None
        if lc is None:
            item = dict(rc)
            item["partial"] = True          # 站点侧字段少，arch/process 等还要人工补
            cards[name] = item
            order.append(name)
            by_key[_spec_key(name)] = name
            added.append(name)
            continue
        for f in SPEC_FIELDS:
            if rc.get(f) is None:
                continue
            if lc.get(f) != rc[f]:
                if lc.get(f) is None:
                    filled.append(f"{local_name}.{f}")
                lc[f] = rc[f]
        if rc.get("note") and rc["note"] != lc.get("note"):
            lc["site_note"] = rc["note"]   # 站点的来源说明单独存，不覆盖本地口径
        if "missing" in rc:
            lc["missing"] = rc["missing"]
        if "derived_fields" in rc:
            lc["derived_fields"] = rc["derived_fields"]

    # 模型也按同样规则合并：站点给层数/KV 头/来源，本地的 hidden 等字段留着
    if "models" in remote:
        m_order = [m["name"] for m in local.get("models", [])]
        models = {m["name"]: dict(m) for m in local.get("models", [])}
        m_key = {_spec_key(m["name"]): m["name"] for m in local.get("models", [])}
        for rm in remote.get("models", []):
            name = rm.get("name")
            if not name:
                continue
            local_name = m_key.get(_spec_key(name))
            lm = models.get(local_name) if local_name else None
            if lm is None:
                models[name] = dict(rm)
                m_order.append(name)
                m_key[_spec_key(name)] = name
                continue
            for k, v in rm.items():
                if v is not None:
                    lm[k] = v
        remote["models"] = [models[n] for n in m_order]

    out = {k: v for k, v in local.items() if k not in ("cards", "fetched")}
    out["fetched"] = remote.get("fetched", local.get("fetched", ""))
    out["cards"] = [cards[n] for n in order]
    for k in ("models", "usable_for_comparison", "excluded_from_comparison"):
        if k in remote:
            out[k] = remote[k]
    if filled or added:
        print("gpu-specs 合并：" + (f"补空 {len(filled)} 项" if filled else "无补空")
              + (f"，新增 {len(added)} 张卡（{', '.join(added)}）" if added else ""))
        for f in filled:
            print(f"  filled {f}")
    return json.dumps(out, ensure_ascii=False, indent=2).encode() + b"\n"


def fetch(url: str, tries: int = 3) -> bytes:
    """拉一次，失败退避重试。云端跑 cron 时偶发的 DNS 抖动不该让整轮作废。"""
    last: Exception | None = None
    for i in range(tries):
        req = urllib.request.Request(url, headers={"User-Agent": "perf-truth-table-refresh/1.0"})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read()
        except Exception as exc:
            last = exc
            if i + 1 < tries:
                time.sleep(2 * (i + 1))
    raise last  # type: ignore[misc]


def main() -> int:
    changed = []
    failed = []
    DATA.mkdir(parents=True, exist_ok=True)
    for url, name in SOURCES:
        try:
            body = fetch(url)
        except Exception as exc:  # 单个源失败不拖垮其他三个
            print(f"skip {name}: {exc}", file=sys.stderr)
            failed.append(name)
            continue
        # 校验一下确实是 JSON，避免把错误页写进数据文件
        if name.endswith(".json"):
            try:
                json.loads(body.decode("utf-8-sig"))
            except Exception as exc:
                print(f"skip {name}: invalid json ({exc})", file=sys.stderr)
                failed.append(name)
                continue
        target = DATA / name
        if name == "gpu-specs.json":
            try:
                body = merge_gpu_specs(body)
            except Exception as exc:
                print(f"skip {name}: merge failed ({exc})", file=sys.stderr)
                failed.append(name)
                continue
        old = target.read_bytes() if target.exists() else b""
        if old != body:
            target.write_bytes(body)
            changed.append(name)

    print("changed: " + (", ".join(changed) if changed else "none"))
    if len(failed) == len(SOURCES):
        # 全部源都挂说明是源站或网络的问题，让这次 run 变红而不是静静成功
        print("all sources failed", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())