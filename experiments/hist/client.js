const http=require('http'),fs=require('fs');
const [,,out,conc='32',durMs='30000',warmMs='3000']=process.argv;
const agent=new http.Agent({keepAlive:true,maxSockets:+conc});
const dur=+durMs, warm=+warmMs;
const lat=[]; let t0=process.hrtime.bigint(); const tStart=Date.now();
function one(){
  const s=process.hrtime.bigint();
  const req=http.get({host:'127.0.0.1',port:18099,path:'/data.json',agent},res=>{
    res.resume();
    res.on('end',()=>{
      const us=Number(process.hrtime.bigint()-s)/1000;
      const el=Date.now()-tStart;
      if(el>=warm) lat.push(Math.round(us*10)/10);
      if(el<dur) one(); else finish();
    });
  });
  req.on('error',()=>{ if(Date.now()-tStart<dur) one(); else finish(); });
}
let done=false;
function finish(){ if(done)return; done=true;
  fs.writeFileSync(out,lat.join('\n')+'\n');
  console.log(JSON.stringify({n:lat.length,wallMs:Date.now()-tStart,conc:+conc}));
  process.exit(0);
}
for(let i=0;i<+conc;i++) one();
