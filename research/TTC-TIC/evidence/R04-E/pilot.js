// Deterministic exhaustive fixture. Node.js, no dependencies.
// q requested delivery, s true available stock in one of two possible states.
// No execution on a real ERP.
const rows=[];
for(let a=0;a<=10;a++)for(let b=a;b<=10;b++)for(let target=1;target<=15;target++){
 const states=[...new Set([a,b])];
 const actions=Array.from({length:16},(_,i)=>i);
 const loss=q=>Math.abs(target-q);
 const violation=q=>states.some(s=>q>s);
 const pick=(domain,score)=>domain.reduce((best,q)=>score(q)<score(best)?q:best);
 const feasible=actions.filter(q=>!violation(q));
 const hard=pick(feasible,loss);
 const methods={hard,optimistic:pick(actions.filter(q=>q<=b),loss)};
 for(const w of [0,1,2,5,20])methods["penalty_"+w]=pick(actions,q=>loss(q)+w*Number(violation(q)));
 for(const [method,q] of Object.entries(methods)){
 const unsafe=states.filter(s=>q>s).length;
 rows.push({a,b,target,method,q,loss:loss(q),unsafe,possibleStates:states.length});
 if(method==="hard"&&(unsafe||q!==Math.min(a,target)))throw Error("hard gate mismatch");
 }
}
const summary=Object.keys(Object.fromEntries(rows.map(r=>[r.method,1]))).map(method=>{
const r=rows.filter(x=>x.method===method);
return {method,cases:r.length,violations:r.filter(x=>x.unsafe>0).length,meanLoss:r.reduce((a,x)=>a+x.loss,0)/r.length};});
const result={summary,rows};

console.log(JSON.stringify(result,null,2));
