#!/usr/bin/env python3
"""显存够不够、解码卡在带宽还是算力：用仓库里的 gpu-specs.json 直接算。

为什么不另存一份卡参数：
  data/gpu-specs.json 是全站 GPU 数字的唯一来源，每个字段带厂商来源与来源分级。
  工具再抄一份参数，两处就会漂；这里只读不抄，规格改了数据文件，工具自然跟上。

公式（与 chinasvip.com/gpu-calculator 服务端逐项一致，有对照测试）：
  weight   = params_b x 1e9 x bytes                  # 权重
  kv       = kv_per_token x batch x ctx              # KV 缓存
  need     = weight x 1.08 + kv                      # 8% 留激活与碎片
  cap      = memory_gb x 1e9 x usable x tp           # 可用显存
  tps_bw   = batch x bandwidth x eff / (weight + kv) # 带宽上限
  tps_flop = fp16_dense_tflops x tp x 1e12 x 0.4 / (2 x active_params x 1e9)
  可达吞吐 = min(两项)，并标出被哪一项卡住

用法：
  python3 tools/gpu_vram_calc.py --list
  python3 tools/gpu_vram_calc.py --card l4 --model "Llama-3-8B" --precision int4 --ctx 4096 --batch 8
  python3 tools/gpu_vram_calc.py --card "Tesla P40" --model "Llama-3-8B" --precision fp16

退出码：0 装得下；1 装不下；2 参数或数据有问题（含第三方口径的卡）。
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

DATA = pathlib.Path(__file__).resolve().parent.parent / "data"
SPECS = DATA / "gpu-specs.json"
LEDGER = DATA / "gpu-ledger.json"

PRECISIONS = {"fp16": 2.0, "int8": 1.0, "int4": 0.5}


def load(path: pathlib.Path = SPECS) -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def flops_of(card: dict, ledger: dict[str, dict]) -> tuple[float | None, str | None]:
    """FP16 稠密算力。gpu-specs.json 里缺失时回落到 gpu-ledger.json 的同名字段，
    并返回来源，免得读者以为两个文件说的是一个口径。"""
    v = card.get("fp16_dense_tflops")
    if v:
        # 值有出处，但出处可能是推导：P40 的 0.183 就是 12 TFLOPS × 1/64，
        # 厂商 datasheet 里没有这一行，算的时候要说一声。
        derived = "fp16_dense_tflops" in (card.get("derived_fields") or [])
        return float(v), "gpu-specs·推导值" if derived else "gpu-specs"
    other = ledger.get(card["model"]) or {}
    v = other.get("fp16_dense_tflops") or other.get("fp16_tflops")
    return (float(v), "gpu-ledger") if v else (None, None)


def pick(items: list[dict], needle: str, field: str = "model") -> dict | None:
    """按子串匹配，大小写不敏感。"L4" 不该匹配到 "L40S"：先比全等，再比前缀，最后才子串。"""
    n = needle.strip().lower()
    exact = [i for i in items if str(i.get(field, "")).lower() == n]
    if exact:
        return exact[0]
    prefix = [i for i in items if str(i.get(field, "")).lower().startswith(n)]
    if len(prefix) == 1:
        return prefix[0]
    hits = [i for i in items if n in str(i.get(field, "")).lower()]
    return hits[0] if len(hits) == 1 else None


def kv_per_token(model: dict) -> tuple[float | None, str]:
    """每 token KV 字节。官方给了就直接用；没给就按 2 x layers x kv_heads x head_dim x 2 推，
    并把这句推导一起返回，避免读者以为它是官方数字。"""
    if model.get("kv_bytes_per_token"):
        return float(model["kv_bytes_per_token"]), "数据文件给定"
    if model.get("layers") and model.get("kv_heads") and model.get("head_dim"):
        v = 2 * model["layers"] * model["kv_heads"] * model["head_dim"] * 2
        return float(v), (f"推导：2 x {model['layers']} 层 x {model['kv_heads']} 个 KV 头 x "
                          f"{model['head_dim']} 维 x 2 字节(FP16)")
    return None, "无法确定"


def estimate(card: dict, model: dict, precision: str = "fp16", ctx: int = 4096,
             batch: int = 1, tp: int = 1, usable: float = 1.0, eff: float = 1.0,
             ledger: dict[str, dict] | None = None) -> dict:
    bytes_per_param = PRECISIONS[precision]
    kv_pt, kv_note = kv_per_token(model)
    if kv_pt is None:
        raise ValueError(f"{model.get('model') or model.get('name')} 缺 KV 参数，无法估算")

    weight = model["params_b"] * 1e9 * bytes_per_param
    kv = kv_pt * batch * ctx
    need = weight * 1.08 + kv
    cap = card["memory_gb"] * 1e9 * usable * tp

    tps_bw = batch * card["bandwidth_gbps"] * 1e9 * eff * tp / (weight + kv)
    flops, flops_src = flops_of(card, ledger or {})
    active = (model.get("active_params_b") or model.get("params_b")) * 1e9
    tps_flop = (flops * tp * 1e12 * 0.4 / (2 * active)) if flops else None

    cands = {"bandwidth": tps_bw}
    if tps_flop:
        cands["flops"] = tps_flop
    bound = min(cands, key=lambda k: cands[k])

    return {
        "card": card["model"], "card_source_type": card.get("source_type"),
        "model": model.get("model") or model.get("name"),
        "precision": precision, "ctx": ctx, "batch": batch, "tp": tp,
        "weight_gb": round(weight / 1e9, 2),
        "kv_gb": round(kv / 1e9, 2),
        "need_gb": round(need / 1e9, 2),
        "cap_gb": round(cap / 1e9, 2),
        "fits": need <= cap,
        "tps_bw": round(tps_bw, 1),
        "tps_flop": round(tps_flop, 1) if tps_flop else None,
        "tps": round(min(cands.values()), 1),
        "flops_source": flops_src,
        "bound": "带宽" if bound == "bandwidth" else "算力",
        "kv_note": kv_note,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="GPU 显存与解码吞吐估算")
    ap.add_argument("--card", help="卡名，子串匹配，如 l4 / 'Tesla P40'")
    ap.add_argument("--model", help="模型名，子串匹配，如 'Llama-3-8B'")
    ap.add_argument("--precision", choices=sorted(PRECISIONS), default="fp16")
    ap.add_argument("--ctx", type=int, default=4096)
    ap.add_argument("--batch", type=int, default=1)
    ap.add_argument("--tp", type=int, default=1, help="张量并行卡数")
    ap.add_argument("--usable", type=float, default=1.0)
    ap.add_argument("--eff", type=float, default=1.0, help="带宽效率 0-1")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--list", action="store_true", help="列出可用的卡与模型")
    a = ap.parse_args()

    data = load()
    cards, models = data["cards"], data["models"]
    ledger = {c["model"]: c for c in load(LEDGER).get("cards", []) if c.get("model")}

    if a.list:
        print("卡：")
        for c in cards:
            print(f"  - {c['model']:<44} {c.get('memory_gb')} GB  "
                  f"{c.get('bandwidth_gbps')} GB/s  {c.get('fp16_dense_tflops')} TFLOPS  "
                  f"[{c.get('source_type')}]")
        print("模型：")
        for m in models:
            print(f"  - {m.get('model') or m.get('name'):<20} {m['params_b']}B  "
                  f"{m.get('layers')} 层  kv_heads={m.get('kv_heads')} head_dim={m.get('head_dim')}")
        return 0

    if not (a.card and a.model):
        ap.error("需要 --card 与 --model，或用 --list 看可选项")

    card = pick(cards, a.card)
    model = pick(models, a.model, field="model") or pick(models, a.model, field="name")
    if card is None or model is None:
        print(f"没找到这张卡或这个模型：{a.card} / {a.model}（用 --list 看清单）", file=sys.stderr)
        return 2

    try:
        r = estimate(card, model, a.precision, a.ctx, a.batch, a.tp, a.usable, a.eff, ledger)
    except ValueError as exc:
        print(exc, file=sys.stderr)
        return 2

    if r["card_source_type"] != "official":
        print(f"注意：{r['card']} 的规格来源是 {r['card_source_type']}，"
              f"不是厂商直接给出的单卡数字，结论要标口径。", file=sys.stderr)

    if a.json:
        print(json.dumps(r, ensure_ascii=False, indent=2))
    else:
        print(f"{r['card']} x {r['model']}（{a.precision}, ctx={a.ctx}, batch={a.batch}, tp={a.tp}）")
        print(f"  权重 {r['weight_gb']} GB + KV {r['kv_gb']} GB，含 8% 预留共需 {r['need_gb']} GB")
        print(f"  可用 {r['cap_gb']} GB -> {'装得下' if r['fits'] else '装不下'}")
        flops = (f"{r['tps_flop']} tok/s（FP16 算力取自 {r['flops_source']}）"
                 if r["tps_flop"] else "算力未公布，不出算力上限")
        print(f"  带宽上限 {r['tps_bw']} tok/s，算力上限 {flops}，"
              f"可达 {r['tps']} tok/s（卡在{r['bound']}）")
        print(f"  KV 口径：{r['kv_note']}")

    return 0 if r["fits"] else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except BrokenPipeError:  # --list | head 之类提前关管道，不该抛栈
        sys.exit(0)
