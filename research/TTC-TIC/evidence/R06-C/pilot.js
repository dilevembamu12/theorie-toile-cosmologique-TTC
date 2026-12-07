// R06.C deterministic evidence lineage and selective decision fixture.
const rows=[];let checks=0;
for(let truth=0;truth<2;truth++)for(let mask=0;mask<8;mask++)for(let copies=1;copies<=9;copies++){
 const roots=[0,1,2].map(i=>({id:i,sign:(mask>>i)&1}));
 const records=[...roots,...Array.from({length:copies},()=>roots[0])];
 const unique=[...new Map(records.map(r=>[r.id,r])).values()];
 const val=a=>[+a.some(r=>r.sign===1),+a.some(r=>r.sign===0)];
 const majority=a=>{const s=a.reduce((t,r)=>t+r.sign,0);return 2*s===a.length?null:+(2*s>a.length);};
 const original=majority(roots),dedup=majority(unique),naive=majority(records);
 if(JSON.stringify(val(roots))!==JSON.stringify(val(records))||dedup!==original)throw Error("duplicate");checks++;
 const safe=val(unique).reduce((a,b)=>a+b,0)===1?unique[0].sign:null;
 rows.push({truth,mask,copies,original,dedup,naive,safe});
}
const summary={cases:rows.length,checks,naiveChanged:rows.filter(r=>r.naive!==r.original).length,naiveWrong:rows.filter(r=>r.naive!==null&&r.naive!==r.truth).length,naiveAnswered:rows.filter(r=>r.naive!==null).length,dedupWrong:rows.filter(r=>r.dedup!==r.truth).length,safeAnswered:rows.filter(r=>r.safe!==null).length,safeWrong:rows.filter(r=>r.safe!==null&&r.safe!==r.truth).length};
const result={summary,rows};
console.log(JSON.stringify(result,null,2));
