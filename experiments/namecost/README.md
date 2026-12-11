# 名字解析 vs 函数调用：CPython 3.12 的每层开销

对应文章：`py-name-lookup-4pct-vs-call-27ns`

机器：2 vCPU（Intel Xeon 6986P-C）/ 4 GiB / 内核 6.6.95 / CPython 3.12.11。

## 复跑

```
taskset -c 0 python3.12 exp2.py    # 生成 r2.json
python3.12 plot.py                 # 生成三张图
```

## 文件

- `exp2.py`：12 种取名字写法 × 200 万次迭代，热身后跑 5 次取中位数；另有 4 种写法的观测窗口扫描（10 万 / 50 万 / 100 万 / 400 万次），并导出 `dis.dis(adaptive=True)` 字节码
- `r2.json`：原始结果，含每次 repetition 明细与字节码文本
- `plot.py`：作图脚本

## 结论

名字解析差异 0.64~4.89 ns，一次 Python 调用本身 27~32 ns，差 12~30 倍。全局函数抄局部只省 2.28 ns（4.3%）。
