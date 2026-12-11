# upsert

`INSERT OR REPLACE` 更新 1 万行花 59 秒，还静默删掉 3 万子行。它不是更新，是删了再插——外键级联、自增 id、触发器全跟着走一遍。

**文章**：[INSERT OR REPLACE 更新 1 万行花 59 秒、静默删掉 3 万子行：它是删了再插，不是更新](https://chinasvip.com/article/sqlite-replace-delete-insert-cascade-1560x)  
**环境**：2 vCPU / 4 GiB 云主机，SQLite（WAL 模式）  
**许可**：CC BY 4.0

## 脚本

- `run.py` ~ `run5.py` — 五个场景：REPLACE、UPSERT、UPDATE、带外键、带触发器
- `cfg.py` — 表结构与行数
- `add.py` — 构造带子表与触发器的数据集
- `plot.py` — 画图

## 数据与图

- `raw.json` `raw2.json` `raw3.json` — 三种写法的耗时与行数变化
- `fk.json` `fk_reps.json` — 外键级联删除的实测
- `u1_cost_and_rowid.png` `u2_fk_cascade.png` `u3_triggers.png` — 文章里三张图

## 复现说明

脚本里出现的 `/home/user/.sdd/data/...` 是当时的工作目录，跑之前改成自己的路径，其余不用动。

所有数字都是单机、一次会话内测出来的，换机器、换内核、换并发档位都会变。引用时请连环境一起引——离开条件，这些数没有意义。
