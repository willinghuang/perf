import json, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
fm.fontManager.addfont('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
plt.rcParams['font.family']='Noto Sans CJK JP'; plt.rcParams['axes.unicode_minus']=False
d=json.load(open('r1.json'))
# 复算逐次累计（exp3 里只存了汇总，重跑一遍拿时间线）
import os,time,fcntl
r,w=os.pipe(); pid=os.fork()
if pid==0:
    os.close(w); time.sleep(1.0)
    while True:
        x=os.read(r,1024)
        if not x: break
        time.sleep(0.01)
    os._exit(0)
os.close(r); cum=[]; t0=time.perf_counter()
for i in range(200):
    os.write(w,b'z'*1024); cum.append((i+1,(time.perf_counter()-t0)*1000))
os.close(w); os.waitpid(pid,0)
json.dump(cum,open('timeline.json','w'))
x=[c[0] for c in cum]; y=[c[1] for c in cum]
C1='#2f6fb3'; C2='#d1495b'
fig,ax=plt.subplots(figsize=(8.4,4.6),dpi=160)
ax.plot(x,y,color=C1,lw=1.8)
ax.axvline(65,ls='--',color=C2,lw=1.2)
ax.annotate('第 65 KB：管道满\n开始阻塞 1031 ms',(65,200),textcoords='offset points',xytext=(10,60),
            fontsize=9,color=C2)
ax.annotate(f'200 KB 共用 {y[-1]:.0f} ms，约 {200/(y[-1]/1000):.0f} KB/s',(120,1650),fontsize=9)
ax.set_xlabel('累计写入量（KB）'); ax.set_ylabel('累计耗时（ms）')
ax.set_title('消费者每 10 ms 只读 1 KB：第 65 KB 起写入被拖到 84.7 KB/s',fontsize=10.5)
ax.grid(alpha=.25)
fig.tight_layout(); fig.savefig('p1_stall.png')

fig,axs=plt.subplots(1,2,figsize=(9.6,4.2),dpi=160)
axs[0].bar(['写管道\n(有空位)','写文件\n(缓冲写)'], [d['median_write_us_pipe'],d['median_write_us_file']],
           color=[C1,C2],width=.5)
for i,v in enumerate([d['median_write_us_pipe'],d['median_write_us_file']]):
    axs[0].annotate(f"{v:.1f} µs",(i,v),textcoords='offset points',xytext=(0,4),ha='center',fontsize=10)
axs[0].set_yscale('log'); axs[0].set_ylabel('每 1 KB 写入耗时（µs，对数轴）'); axs[0].set_title('管道更快，但会被消费者拖死',fontsize=10)
axs[0].grid(axis='y',alpha=.25)
th=[200/(d['elapsed_ms']/1000), 200/(d['file_total_ms']/1000)]
axs[1].bar(['管道 + 慢消费者','写文件'],th,color=[C2,C1],width=.5)
for i,v in enumerate(th): axs[1].annotate(f"{v:.0f} KB/s",(i,v),textcoords='offset points',xytext=(0,4),ha='center',fontsize=10)
axs[1].set_ylabel('吞吐 KB/s'); axs[1].set_title('同一份 200 KB 日志：84.7 对 3162 KB/s',fontsize=10)
axs[1].grid(axis='y',alpha=.25)
fig.tight_layout(); fig.savefig('p2_cost.png')
print('ok')
