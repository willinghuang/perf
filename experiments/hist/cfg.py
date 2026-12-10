import json
s=open('body2.md').read()
imgs=[("https://chinasvip.com/media/8f/8fee625c8052a47c4e669d37109031c280f096123dadcbc24b3a9482acd38f2f.png","三档并发下中位数的四种记法"),
("https://chinasvip.com/media/d4/d494351f3e1978c8238dcf500d94980e831fdccc7ff9c073f5d1f21a6630d7c7.png","桶宽从 1 微秒扫到 50 毫秒的相对误差"),
("https://chinasvip.com/media/15/15ebaf7504942682ff8849d374771620401829466b3a1cc20c65717c89b5931b.png","毫秒时间戳造成的台阶与分位偏差")]
for i,(u,a) in enumerate(imgs,1):
    s=s.replace('/PH'+str(i),'!['+a+']('+u+')')
open('body_final.md','w').write(s)
cfg={"title":"同一批 34904 条实测延迟：中位数真值 0.718 毫秒，10 毫秒桶读成 10 毫秒，差 13.9 倍",
"slug":"loadtest-histogram-bucket-quantization","channel":"loadtest",
"summary":"三万四千多条实测样本只换统计口径：中位数 0.718 毫秒，10 毫秒桶读成 10 毫秒、差 13.9 倍，50 毫秒桶差 69.6 倍；同一组桶宽放到 46 毫秒的样本上只差 8%。另测毫秒时间戳把 25.4% 的请求记成 0、中位数抬高 39%。给出按真值 5% 定桶宽、对数桶锁相对误差的选型方法。",
"tags":["压测","分位数","直方图","统计误差","客户端测量"],
"series":"压测结果可信度实测","series_no":2,
"body":"/home/user/.sdd/data/hist/body_final.md","author_name":"黄文生"}
json.dump(cfg,open('/tmp/cron/cfg_loadtest.json','w'),ensure_ascii=False,indent=1)
print('summary len',len(cfg['summary']),'imgs',s.count('!['))
