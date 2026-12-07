// R06.A exhaustive finite compatibility catalogue on three binary variables.
const X=Array.from({length:8},(_,i)=>i),D=[0,1,2,3],edges=[[0,1],[1,2],[2,0]];
const local=(m,a,b)=>Boolean(m&(1<<(2*a+b)));
const rows=[];let checks=0;
for(let m=1;m<16;m++)for(let n=1;n<16;n++)for(let p=1;p<16;p++){
 const masks=[m,n,p],ok=(x,e)=>local(masks[e],(x>>edges[e][0])&1,(x>>edges[e][1])&1);
 const S=X.filter(x=>edges.every((_,e)=>ok(x,e)));
 const pairwise=edges.every((_,e)=>X.some(x=>ok(x,e)&&ok(x,(e+1)%3)));
 const min=Math.min(...X.map(x=>edges.reduce((s,_,e)=>s+Number(!ok(x,e)),0)));
 if((min===0)!==(S.length>0))throw Error("zero fidelity");checks++;
 if(S.length&&!pairwise)throw Error("local necessity");checks++;
 rows.push({masks,solutions:S.length,pairwise,min});
}
let epistemicChecks=0,counts={robust:0,incompatible:0,mixed:0,empty:0};
for(let s=0;s<256;s++)for(let b=0;b<256;b++){
 const B=X.filter(x=>b&(1<<x)),S=X.filter(x=>s&(1<<x));
 const k=B.length===0?"empty":B.every(x=>S.includes(x))?"robust":B.every(x=>!S.includes(x))?"incompatible":"mixed";
 const inter=b&s,expected=b===0?"empty":inter===b?"robust":inter===0?"incompatible":"mixed";
 if(k!==expected)throw Error("classification");epistemicChecks++;counts[k]++;
}
const result={summary:{catalogue:rows.length,global:rows.filter(r=>r.solutions>0).length,pairwise:rows.filter(r=>r.pairwise).length,pairwiseButNotGlobal:rows.filter(r=>r.pairwise&&!r.solutions).length,minHistogram:[0,1,2,3].map(k=>rows.filter(r=>r.min===k).length),checks,epistemicChecks,counts},rows};
console.log(JSON.stringify(result,null,2));
