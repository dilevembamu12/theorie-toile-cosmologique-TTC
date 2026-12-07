// R05.B finite circle Z/12Z, exact arithmetic.
const N=12,D=Array.from({length:N},(_,i)=>i),mod=x=>((x%N)+N)%N,dist=(a,b)=>Math.min(mod(a-b),mod(b-a));
const counts={};function check(k,v){counts[k]=(counts[k]||0)+1;if(!v)throw Error(k);}
let naiveChanges=0;
for(const a of D)for(const b of D)for(const r of D){
 const base=dist(mod(b-a),r);
 check("common_rotation",dist(mod((b+ r)-(a+r)),0)===dist(b,a));
 for(const s of D){
 const ap=mod(a+r),bp=mod(b+s),ref=mod(s-r);
 check("independent_frame",dist(mod(bp-ap),ref)===dist(b,a));
 if(dist(bp,ap)!==dist(b,a))naiveChanges++;
 }
 check("orientation_reversal",dist(mod(a-b),mod(-r))===base);
}
for(const a of D)for(const r of D)for(const s of D)check("composition",mod(mod(a+r)+s)===mod(a+r+s));
// Decision invariance on nonempty phase belief sets and circular windows.
for(let mask=1;mask<1<<N;mask++){
 const S=D.filter(p=>mask&(1<<p)),A=[0,1,2];
 const gate=S.every(p=>A.includes(p));
 for(const r of D)check("window_covariance",S.map(p=>mod(p+r)).every(p=>A.map(q=>mod(q+r)).includes(p))===gate);
}
const result={counts,total:Object.values(counts).reduce((a,b)=>a+b,0),naiveChanges,naiveCases:counts.independent_frame};
console.log(JSON.stringify(result,null,2));
