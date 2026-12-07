// R07.B: exhaustive contextual decision policies on four latent states.
const X=[0,1,2,3];let cells=0,checks=0,unsafeNominal=0,strictInfo=0,noRobustAction=0;
for(let truth=0;truth<16;truth++)for(let allowed0=0;allowed0<16;allowed0++)for(let allowed1=0;allowed1<16;allowed1++){
 const A=[allowed0,allowed1];
 for(let b=1;b<16;b++){
 const B=X.filter(x=>b&(1<<x)),score=a=>B.filter(x=>((truth>>x)&1)===a).length;
 const robust=[0,1].filter(a=>(A[a]&b)===b);
 const best=robust.length?Math.max(...robust.map(score)):0;
 const nominal=score(0)>=score(1)?0:1;
 unsafeNominal+=+!robust.includes(nominal);noRobustAction+=+!robust.length;
 // Oracle can choose per state, or abstain (zero reward).
 const oracle=B.filter(x=>A[(truth>>x)&1]&(1<<x)).length;
 if(best>oracle)throw Error("information bound");checks++;
 // Split by observed parity, apply the same robust policy class independently.
 let refined=0;for(const mask of [5,10]){const sub=b&mask;if(!sub)continue;const states=X.filter(x=>sub&(1<<x));const r=[0,1].filter(a=>(A[a]&sub)===sub);refined+=Math.max(0,...r.map(a=>states.filter(x=>((truth>>x)&1)===a).length));}
 if(refined<best||refined>oracle)throw Error("refinement");checks++;strictInfo+=+(refined>best);cells++;
 }
}
// Nonanticipation: enumerate all binary policies on 2 observed bits and 1 future bit.
let policies=0,causal=0,leaky=0,causalBest=0,leakyBest=0;
for(let p=0;p<256;p++){
 const f=(h,y)=>(p>>(2*h+y))&1;
 const ok=[0,1,2,3].every(h=>f(h,0)===f(h,1));
 let successes=0;for(let h=0;h<4;h++)for(let y=0;y<2;y++)successes+=+(f(h,y)===y);
 if(ok){causal++;if(successes!==4)throw Error("future leakage baseline");causalBest=Math.max(causalBest,successes);}else{leaky++;leakyBest=Math.max(leakyBest,successes);}checks++;policies++;
}
const result={decision:{cells,unsafeNominal,strictInfo,noRobustAction},nonanticipation:{policies,causal,leaky,causalBest,leakyBest},checks};
console.log(JSON.stringify(result,null,2));
