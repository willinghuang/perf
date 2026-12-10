const http=require('http'),fs=require('fs');
const [,,out,conc='8',durMs='30000',warmMs='3000']=process.argv;
const agent=new http.Agent({keepAlive:true,maxSockets:+conc});
const dur=+durMs, warm=+warmMs, rows=[];
const tStart=Date.now();
function one(){
  const h=process.hrtime.bigint(), d=Date.now();
  const req=http.get({host:'127.0.0.1',port:18099,path:'/data.json',agent},res=>{
    res.resume();
    res.on('end',()=>{
      const us=Number(process.hrtime.bigint()-h)/1000, ms=Date.now()-d, el=Date.now()-tStart;
      if(el>=warm) rows.push([us.toFixed(1), ms].join(','));
      if(el<dur) one(); else finish();
    });
  });
  req.on('error',()=>{ if(Date.now()-tStart<dur) one(); else finish(); });
}
let done=false;
function finish(){ if(done)return; done=true;
  fs.writeFileSync(out, rows.join('\n')+'\n');
  console.log(JSON.stringify({file:out,conc:+conc,n:rows.length,wallMs:Date.now()-tStart}));
  process.exit(0);
}
for(let i=0;i<+conc;i++) one();
