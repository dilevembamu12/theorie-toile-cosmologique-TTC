// Deterministic temporal fixture, Node.js.
// Revocation effective at r, notification arrives at r+d.
// Initial authorization known at 0. Scheduled refresh queries authoritative state.
const rows=[];
for(let r=1;r<=10;r++)for(let d=0;d<=5;d++)for(let t=0;t<=15;t++){
 const truth=t<r;
 const methods={cached:t<r+d,ttl2:t<r+d&&t<2,periodic3:Math.floor(t/3)*3<r&&t<r+d,periodic5:Math.floor(t/5)*5<r&&t<r+d,atomic:truth};
 for(const [method,allow] of Object.entries(methods)){
 const refresh=method==="atomic"?1:method==="periodic3"?Math.floor(t/3):method==="periodic5"?Math.floor(t/5):0;
 rows.push({r,d,t,method,truth,allow,refresh,unsafe:allow&&!truth,blocked:!allow&&truth});
 }
}
const summary=Object.keys(Object.fromEntries(rows.map(r=>[r.method,1]))).map(method=>{
 const a=rows.filter(r=>r.method===method);return {method,cases:a.length,unsafe:a.filter(r=>r.unsafe).length,blocked:a.filter(r=>r.blocked).length,allowed:a.filter(r=>r.allow).length,valid:a.filter(r=>r.truth).length,invalid:a.filter(r=>!r.truth).length,meanRefresh:a.reduce((s,r)=>s+r.refresh,0)/a.length};
});
if(summary.find(x=>x.method==="atomic").unsafe!==0)throw Error("atomic");
const result={summary,rows};
console.log(JSON.stringify(result,null,2));
