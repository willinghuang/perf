const http=require('http');
const path=process.argv[2]||'/data?id=1';
const conc=parseInt(process.argv[3]||'8'), durMs=parseInt(process.argv[4]||'5000'), warmMs=parseInt(process.argv[5]||'1500');
const agent=new http.Agent({keepAlive:true,maxSockets:conc});
let lat=[],n=0,bytes=0,err=0,stop=false;
function one(){ if(stop) return; const t=process.hrtime.bigint();
 http.get({host:'127.0.0.1',port:18099,path,agent},r=>{ let len=0;
  r.on('data',c=>{len+=c.length}); r.on('end',()=>{ const dt=Number(process.hrtime.bigint()-t)/1e6; lat.push(dt); n++; bytes+=len; one(); });
 }).on('error',()=>{err++; one();});
}
const t0=Date.now(); for(let i=0;i<conc;i++) one();
setTimeout(()=>{ lat=[]; n=0; bytes=0; },warmMs);
setTimeout(()=>{ stop=true;
 const s=[...lat].sort((a,b)=>a-b), L=s.length, q=p=>L? s[Math.min(L-1,Math.floor(p*L))]:0;
 const dur=(Date.now()-t0-warmMs)/1000;
 console.log(JSON.stringify({path,conc,rps:+(n/dur).toFixed(1),p50:+q(.5).toFixed(2),p99:+q(.99).toFixed(2),max:+ (s[L-1]||0).toFixed(2), mbs:+(bytes/dur/1048576).toFixed(1), n, err}));
 agent.destroy(); process.exit(0);
},warmMs+durMs);
