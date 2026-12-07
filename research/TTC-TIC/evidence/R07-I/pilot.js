// R07.I: phase-aware periodic resource scheduling, factorial ablation.
const modes=Array.from({length:8},(_,i)=>i),rows=[];let checks=0;
const circ=(a,b)=>1-Math.cos(2*Math.PI*(a-b)/6);
for(let seed=0;seed<60;seed++){
 let s=seed+1;const rnd=()=>((s=(Math.imul(s,1664525)+1013904223)>>>0)/4294967296);
 const jobs=Array.from({length:30},(_,i)=>({slot:Math.floor(rnd()*6),weight:1+Math.floor(rnd()*4),group:Math.floor(rnd()*3),id:i}));
 const capacity=2+seed%3;
 // Six slots per cycle; each job one service, deadline at cycle end.
 // T: priority/age, P: circular preferred slot, C: soft group collision penalty.
 const run=mode=>{let left=jobs.slice(),served=0,utility=0,conflicts=0,phase=0;
 for(let t=0;t<6;t++){const used=new Set();for(let k=0;k<capacity&&left.length;k++){
 const score=j=>((mode&1)?j.weight:0)-((mode&2)?circ(t,j.slot):0)-((mode&4)?2*(used.has(j.group)?1:0):0);
 left.sort((a,b)=>score(b)-score(a)||a.id-b.id);const j=left.shift();
 conflicts+=+used.has(j.group);used.add(j.group);served++;utility+=j.weight;phase+=circ(t,j.slot);
 }}
 return {served,utility,conflicts,phase,net:utility-2*conflicts-phase};};
 const r=modes.map(run);
 // Strong classical baseline: same weighted dispatch formula, not renamed as novel.
 const classical=run(7);
 if(JSON.stringify(classical)!==JSON.stringify(r[7]))throw Error("equivalence");checks++;
 for(const v of r){if(v.served!==Math.min(jobs.length,6*capacity)||v.conflicts<0)throw Error("capacity");checks++;}
 rows.push({seed,capacity,r});
}
const means=modes.map(m=>({mode:m,...Object.fromEntries(["served","utility","conflicts","phase","net"].map(k=>[k,rows.reduce((s,r)=>s+r.r[m][k],0)/rows.length]))}));
const result={scenarios:rows.length,checks,means,rows};
console.log(JSON.stringify(result,null,2));
