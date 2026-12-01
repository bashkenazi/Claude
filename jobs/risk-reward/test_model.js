const fs=require('fs'), vm=require('vm');
const uni=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));
const store={rr:{universe:uni},rr_edit:{}};
const db={collection:c=>({doc:id=>({get:async()=>({exists:!!(store[c]||{})[id],data:()=>store[c][id]}),set:async v=>{store[c][id]=v;}}),get:async()=>({docs:Object.entries(store[c]||{}).map(([id,v])=>({id,exists:true,data:()=>v}))})})};
// fake FactSet from real NVDA numbers + synthetic history
const months=[];for(let i=59;i>=0;i--){const d=new Date(Date.UTC(2026,10-i,1));months.push(d.toISOString().slice(0,10));}
const mcp={callTool:async(srv,tool,inp)=>{const id=inp.ids[0];const data=[];
 if(tool==='FactSet_GlobalPrices'&&inp.data_type==='prices'&&!inp.frequency) data.push({requestId:'NVDA-US',date:'2026-11-30',price:152.55,currency:'USD'});
 if(tool==='FactSet_GlobalPrices'&&inp.data_type==='market_value') data.push({requestId:'NVDA-US',currentMarketValue:3676455,currency:'USD'});
 if(tool==='FactSet_GlobalPrices'&&inp.frequency==='M') months.forEach((m,i)=>{const d=new Date(m);d.setUTCDate(d.getUTCDate()-3);data.push({requestId:'NVDA-US',date:d.toISOString().slice(0,10),price:20+i*2.2});});
 if(tool==='FactSet_EstimatesConsensus'&&inp.periodicity==='ANN'){const m=inp.metrics[0];
   if(m==='EPS')[['2027-01-31',9.63,9.98,9.24],['2028-01-31',16.55,18.785,12.27],['2029-01-31',21.72,27.15,11.02]].forEach(r=>data.push({requestId:'NVDA-US',fiscalEndDate:r[0],mean:r[1],high:r[2],low:r[3],median:r[1],estimateCount:50}));
   if(m==='NET_DEBT')data.push({requestId:'NVDA-US',fiscalEndDate:'2026-01-31',mean:-54016,median:-54088});}
 if(tool==='FactSet_EstimatesConsensus'&&inp.periodicity==='NTMA'){const m=inp.metrics[0];months.forEach((d,i)=>data.push({requestId:'NVDA-US',estimateDate:d,mean:m==='EPS'?0.6+i*0.24:m==='SALES'?30000+i*12000:20000+i*8000}));}
 return {payload:{data}};}};
const win={claude:{use:async k=>k==='db'?db:mcp},location:{hash:''},addEventListener(){},dispatchEvent(){}};
const ctx={window:win,location:win.location,console,HashChangeEvent:function(){},document:{},Promise,setTimeout};
vm.createContext(ctx); vm.runInContext(fs.readFileSync(process.argv[3],'utf8'),ctx);
(async()=>{const D=win.__rrDbg; await D.RR.ready; const n=D.RR.by.get('NVDA'); await D.loadMkt([n]);
 const m=D.model(n,{}); const S=m.S;
 console.log('Y',m.Y,'M',m.M,m.why,'px',m.px,'sh',(m.sh/1e9).toFixed(2)+'B','nd',m.nd,m.ndSrc);
 console.log('bear',S.bear,'\nbase',S.base,'\nbull',S.bull);
 console.log('er',m.er,'ratio',m.ratio,'skew',m.skew);
 for(const k of ['pe','evebitda','evs','pfcf']){const a=m.all[k];console.log(k,'now',a.now&&a.now.toFixed(1),'h',a.h&&[a.h.min,a.h.med,a.h.max].map(x=>x.toFixed(1)),'tp',a.tp&&a.tp.toFixed(1));}
 // method rule spot checks without FactSet
 for(const t of ['CRWD','MSFT','CRWV','SNOW','IREN','VST','9984','SPCX','2383','000660']){const x=D.RR.by.get(t);if(!x){console.log(t,'missing');continue;}const mm=D.model(x,{});console.log(t,x.sub,'Y',mm.Y,'->',mm.M,'|',mm.why);}
})().catch(e=>console.error('ERR',e));
