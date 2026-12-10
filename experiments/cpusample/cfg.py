import json
s=open('body.md').read()
imgs=[("https://chinasvip.com/media/03/03da8e11eaa7ca9979600a6bca17aacea44c2a4d93fe85d940d0cd50578dc965.png","四条窗口曲线叠在同一段时间上"),
("https://chinasvip.com/media/82/82e52aaecc10c0c608129f7f0438f969c2a80d76a83280c9afe47bf8209ba6df.png","尖峰宽度与 1 秒窗口读数的关系"),
("https://chinasvip.com/media/ff/ffcf3cf3b090f0a947b2167d67dc84fe3f3d79f93b537f0d71f7dea8fdcbe2e5.png","累计平均的追赶曲线与实测点")]
for i,(u,a) in enumerate(imgs,1):
    s=s.replace('/PH'+str(i),'!['+a+']('+u+')')
open('body_final.md','w').write(s)
cfg={"title":"累计平均报 13.6%，真实 100%：40 秒满载只把它抬高 5.3 个百分点",
"slug":"diag-cpu-cumulative-window-lag","channel":"diagnose",
"summary":"开机 735 秒的机器两核满载 40 秒：1 秒窗口当场读到 100%，10 秒窗口第 4 秒只有 40.7%，自开机累计平均从 8.29% 爬到 13.55%。另测 1 秒粒度对 50 至 2000 毫秒尖峰的捕获率，50 毫秒只剩 13.1%。给出按公式估算累计值追赶时长与选窗口的三条规则。",
"tags":["CPU 利用率","监控窗口","计数器","诊断","尖峰"],
"series":"2 核机器的观测误差","series_no":2,
"body":"/home/user/.sdd/data/cpusample/body_final.md","author_name":"黄文生"}
json.dump(cfg,open('/tmp/cron/cfg_diagnose.json','w'),ensure_ascii=False,indent=1)
print('summary',len(cfg['summary']),'imgs',s.count('!['))
