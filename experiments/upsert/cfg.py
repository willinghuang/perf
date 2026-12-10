import json
s=open('body.md').read()
imgs=[("https://chinasvip.com/media/14/144cc3b7d1e8d24ca80eb403779ac8de60a6d33211b7b80f12348e53dca2b058.png","五轮每行成本与 max(id) 对照"),
("https://chinasvip.com/media/f9/f96451aee1c530b27702e35dce4e5d65d77f234d8e56c275c1f1567a240b667e.png","外键场景的耗时与子表剩余行数"),
("https://chinasvip.com/media/c4/c47f27ef5fdd3cbb0bf310c96c19ba170e0fbe44b54ed27408efcf20348b68f3.png","两种写法的触发器触发次数")]
for i,(u,a) in enumerate(imgs,1):
    s=s.replace('/PH'+str(i),'!['+a+']('+u+')')
open('body_final.md','w').write(s)
cfg={"title":"INSERT OR REPLACE 更新 1 万行花 59 秒、静默删掉 3 万子行：它是删了再插，不是更新",
"slug":"sqlite-replace-delete-insert-cascade-1560x","channel":"database",
"summary":"带 ON DELETE CASCADE 的父子表上更新 1 万父行：INSERT OR REPLACE 耗 59.312 秒、子表从 6 万掉到 3 万行；ON CONFLICT DO UPDATE 只要 0.038 秒、子行一行不少，差 1560 倍。REPLACE 的隐式删除还不触发 DELETE 触发器，审计查不到。另给无外键场景的五轮实测：每行稳定贵两成，max(id) 翻到 6 倍。",
"tags":["SQLite","UPSERT","外键级联","触发器","写放大"],
"series":"SQLite 写路径实测","series_no":3,
"body":"/home/user/.sdd/data/upsert/body_final.md","author_name":"黄文生"}
json.dump(cfg,open('/tmp/cron/cfg_database.json','w'),ensure_ascii=False,indent=1)
print('summary',len(cfg['summary']),'imgs',s.count('!['))
