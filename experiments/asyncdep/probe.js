const http=require('http');
const agent=new http.Agent({keepAlive:true,maxSockets:1});
function once(p){return new Promise(r=>{const t=process.hrtime.bigint();
 http.get({host:'127.0.0.1',port:8000,path:p,agent},res=>{res.resume();res.on('end',()=>r(Number(process.hrtime.bigint()-t)/1e6));}).on('error',()=>r(NaN));});}
(async()=>{for(let i=0;i<20;i++)await once('/fast');
 const lat=[];const end=Date.now()+4000;
 while(Date.now()<end)lat.push(await once('/fast'));
 lat.sort((a,b)=>a-b);const q=p=>+lat[Math.min(lat.length-1,Math.floor(p*lat.length))].toFixed(2);
 console.log(JSON.stringify({n:lat.length,p50:q(.5),p90:q(.9),p99:q(.99),max:+lat[lat.length-1].toFixed(2)}));})();
