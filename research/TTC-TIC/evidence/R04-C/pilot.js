// Node.js, deterministic exact enumeration of binary observations.
const scenarios=[{name:"equal",q:[.8,.8,.8],prior:[.5,.5,.5]},{name:"heterogeneous",q:[.55,.8,.98],prior:[.5,.5,.5]},{name:"skewed",q:[.8,.8,.8],prior:[.95,.5,.7]}];
const rows=[];
for(const s of scenarios){
for(let mask=0;mask<8;mask++){
// each task has one existing report; mask marks whether a second report conflicts.
const p=s.prior.map((v,i)=>mask&(1<<i)?.5:v);
const risk=p.map(v=>Math.min(v,1-v));
const after=p.map((v,i)=>Math.min(v*s.q[i],(1-v)*(1-s.q[i]))+Math.min(v*(1-s.q[i]),(1-v)*s.q[i]));
const gains=risk.map((v,i)=>v-after[i]);
const argmax=a=>a.reduce((j,v,i)=>v>a[j]+1e-12?i:j,0);
const choices={conflict:argmax(p.map((_,i)=>Number(Boolean(mask&(1<<i))))),uncertainty:argmax(risk),bayes:argmax(gains),fixed:0};
const base=risk.reduce((a,b)=>a+b,0);
rows.push({scenario:s.name,mask,p,q:s.q,risk,after,gains,choices,base,loss:Object.fromEntries(Object.entries(choices).map(([k,i])=>[k,base-gains[i]])),random:base-gains.reduce((a,b)=>a+b,0)/3});
}}
const summary=scenarios.map(s=>{const r=rows.filter(x=>x.scenario===s.name);return {scenario:s.name,n:r.length,baseline:r.reduce((a,x)=>a+x.base,0)/r.length,...Object.fromEntries(["conflict","uncertainty","bayes","fixed","random"].map(k=>[k,r.reduce((a,x)=>a+(k==="random"?x.random:x.loss[k]),0)/r.length]))}});
const result={summary,rows}; 
console.log(JSON.stringify(result,null,2));
