import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
fm.fontManager.addfont("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
plt.rcParams["font.family"]="Noto Sans CJK JP"; plt.rcParams["axes.unicode_minus"]=False

# 图1 吞吐：四写法 × 两并发
cases=["async def 直接阻塞","普通 def 交线程池","async def 真异步等待","async def 显式线程池"]
r8=[49.1,380.5,386.1,379.7]; r16=[49.2,761.5,770.1,761.1]
fig,ax=plt.subplots(figsize=(9,5.2)); x=range(len(cases)); w=0.38
b1=ax.bar([i-w/2 for i in x],r8,w,label="并发 8",color="#4C78A8")
b2=ax.bar([i+w/2 for i in x],r16,w,label="并发 16",color="#F58518")
for b in list(b1)+list(b2):
    ax.annotate(f"{b.get_height():.1f}",(b.get_x()+b.get_width()/2,b.get_height()),ha="center",va="bottom",fontsize=9)
ax.set_xticks(list(x)); ax.set_xticklabels(cases,fontsize=9)
ax.set_ylabel("吞吐（次/秒）"); ax.set_ylim(0,900); ax.grid(axis="y",alpha=.3)
ax.set_title("同一 20 毫秒等待：并发翻倍也救不回阻塞写法（单 worker，2 vCPU 绑核）")
ax.annotate("15.5 倍",xy=(0+w/2,761.5),xytext=(1.0,700),fontsize=11,color="#C0392B",
            arrowprops=dict(arrowstyle="->",color="#C0392B"))
ax.legend(); fig.tight_layout(); fig.savefig("f1_rps.png",dpi=140); plt.close(fig)

# 图2 双面板：p50 随并发 + 每请求 CPU
fig,(a1,a2)=plt.subplots(1,2,figsize=(11,4.8))
conc=[8,16]
a1.plot(conc,[142.27,304.83],"o-",color="#C0392B",label="async def 直接阻塞（实测）")
a1.plot(conc,[20*(c-1)+20 for c in conc],"s--",color="#C0392B",alpha=.6,label="串行排队估算 20×(并发-1)+20")
a1.plot(conc,[20.86,20.79],"o-",color="#4C78A8",label="普通 def 交线程池")
a1.plot(conc,[20.73,20.68],"o-",color="#54A24B",label="async def 真异步等待")
a1.plot(conc,[20.90,20.78],"o-",color="#F58518",label="async def 显式线程池")
a1.set_xlabel("客户端并发（条）"); a1.set_ylabel("p50 延迟（毫秒）"); a1.set_xticks(conc)
a1.set_title("阻塞写法：延迟随并发线性涨，吞吐不动"); a1.grid(alpha=.3); a1.legend(fontsize=8)
cpu=[round(v*10/r,3) for v,r in [(1.2,49.2),(18.7,761.5),(9.1,770.1),(18.5,761.1)]]
bars=a2.bar(cases,cpu,color=["#C0392B","#4C78A8","#54A24B","#F58518"])
for b,v in zip(bars,cpu): a2.annotate(f"{v:.3f}",(b.get_x()+b.get_width()/2,v),ha="center",va="bottom",fontsize=9)
a2.set_ylabel("每请求 CPU 时间（毫秒，单核口径）"); a2.set_ylim(0,0.32)
a2.set_xticks(list(range(4))); a2.set_xticklabels(cases,fontsize=8); a2.grid(axis="y",alpha=.3)
a2.set_title("每请求 CPU：真异步只有线程池的一半")
fig.tight_layout(); fig.savefig("f2_p50_cpu.png",dpi=140); plt.close(fig)

# 图3 线程池 40 槽上限
fig,ax=plt.subplots(figsize=(8,5))
lab=["客户端需求 64÷50ms","线程池上限 40÷50ms","实测 普通 def","实测 async 线程池"]
val=[1280,800,788.5,786.8]
bars=ax.bar(lab,val,color=["#9DA9B8","#54A24B","#4C78A8","#F58518"])
for b,v in zip(bars,val): ax.annotate(f"{v:.1f}",(b.get_x()+b.get_width()/2,v),ha="center",va="bottom",fontsize=10)
ax.set_ylabel("吞吐（次/秒）"); ax.set_ylim(0,1450); ax.grid(axis="y",alpha=.3)
ax.set_title("并发 64、每次 50 毫秒：先撞上的是 40 个线程槽，不是 CPU（实测 98.6% 上限）")
ax.tick_params(axis="x",labelsize=9)
fig.tight_layout(); fig.savefig("f3_pool40.png",dpi=140); plt.close(fig)

# 图4 无关端点被饿死
fig,(a1,a2)=plt.subplots(1,2,figsize=(11,4.6))
sc=["无负载","旁挂阻塞写法","旁挂 def 线程池","旁挂真异步"]
p50=[0.17,61.05,0.19,0.18]; p99=[0.55,61.97,0.88,0.80]
xx=range(len(sc)); w=.36
a1.bar([i-w/2 for i in xx],p50,w,label="p50",color="#4C78A8")
a1.bar([i+w/2 for i in xx],p99,w,label="p99",color="#F58518")
a1.set_yscale("log"); a1.set_ylabel("无延迟端点延迟（毫秒，对数）")
a1.set_xticks(list(xx)); a1.set_xticklabels(sc,fontsize=8,rotation=8); a1.grid(axis="y",alpha=.3,which="both")
for i,v in enumerate(p50): a1.annotate(f"{v:.2f}",(i-w/2,v),ha="center",va="bottom",fontsize=8)
for i,v in enumerate(p99): a1.annotate(f"{v:.2f}",(i+w/2,v),ha="center",va="bottom",fontsize=8)
a1.set_title("无关端点的 p50/p99：阻塞写法把每次调用推到 61 毫秒"); a1.legend(fontsize=8)
thr=[4689,16.5,4160,4406]
bars=a2.bar(sc,thr,color=["#9DA9B8","#C0392B","#4C78A8","#54A24B"])
a2.set_yscale("log"); a2.set_ylabel("无延迟端点吞吐（次/秒，对数）"); a2.grid(axis="y",alpha=.3,which="both")
for b,v in zip(bars,thr): a2.annotate(f"{v:.1f}",(b.get_x()+b.get_width()/2,v),ha="center",va="bottom",fontsize=9)
a2.set_xticks(list(range(len(sc)))); a2.set_xticklabels(sc,fontsize=8,rotation=8)
a2.set_title("同一端点吞吐掉 284 倍：4 个在途阻塞请求就够")
fig.tight_layout(); fig.savefig("f4_starvation.png",dpi=140); plt.close(fig)
print("done")
