const http=require('http');
const [,,path,conc,durMs,warmMs]=process.argv;
const agent=new http.Agent({keepAlive:true,maxSockets:+conc});
function once(){return new Promise(r=>{const t=process.hrtime.bigint();
 const req=http.get({host:'127.0.0.1',port:8000,path,agent},res=>{res.resume();res.on('end',()=>{r(Number(process.hrtime.bigint()-t)/1e6)});});
 req.on('error',()=>r(NaN));});}
async function run(ms){const lat=[];const end=Date.now()+ms;
 async function worker(){while(Date.now()<end){lat.push(await once());}}
 await Promise.all(Array.from({length:+conc},worker));return lat;}
(async()=>{await run(+warmMs||1500);
 const t0=Date.now();const lat=await run(+durMs);const el=(Date.now()-t0)/1000;
 const ok=lat.filter(x=>!isNaN(x)).sort((a,b)=>a-b);
 const q=p=>ok[Math.min(ok.length-1,Math.floor(p*ok.length))];
 console.log(JSON.stringify({n:ok.length,rps:+(ok.length/el).toFixed(1),p50:+q(.5).toFixed(2),p90:+q(.9).toFixed(2),p99:+q(.99).toFixed(2),max:+ok[ok.length-1].toFixed(2)}));
})();
