# quick_check 的盲区：一个字节的索引 rowid 翻转

对应文章：`db-quick-check-blind-spot`

机器：2 vCPU（Intel Xeon Platinum 8457C）/ 4 GiB / 内核 6.6.95 / SQLite 3.49.1（`dbstat` 已编译）。

## 复跑

```
python3.12 exp.py     # 建 30 万 / 60 万 / 120 万行三档库，翻转索引里一个 rowid 字节，跑两档检查
python3.12 exp2.py    # 只读模式复测 + 干净库与损坏库的待办 id 集合 diff
python3.12 plot.py    # 三张图
```

脚本里的 `D=` 是本机数据目录，复跑前改成自己的路径。`.db` 与 `.db.clean` 体积大（21/42/85 MB），不入库，由 `exp.py` 重建。

## 文件

- `exp.py`：建库、dbstat 定位索引 leaf cell、异或翻转 rowid 末字节、两档检查计时
- `exp2.py`：只读模式（`mode=ro`）复测与 id 列表 diff
- `r1.json` / `r2.json`：原始结果
- `plot.py`：作图脚本

## 结论

一个字节的索引 rowid 翻转：`quick_check` 三档库全报 ok，`integrity_check` 报 46~47 条；耗时变化 0.002 秒、待办行数都是 12 045，只有做集合 diff 才看得见。
