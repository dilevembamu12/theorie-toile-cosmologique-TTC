// Exact enumeration of cycle offsets and discrete candidate states, Node.js.
const rows=[];
for(const n of [3,4,5]){
 const offsets=[];function rec(a){if(a.length===n){offsets.push(a);return;}for(const b of [-1,0,1])rec([...a,b]);}rec([]);
 const states=[];function st(a){if(a.length===n){states.push(a);return;}for(let x=-2;x<=2;x++)st([...a,x]);}st([0]);
 for(const b of offsets){
 const sum=b.reduce((a,v)=>a+v,0), optimum=sum*sum/n;
 const energy=x=>b.reduce((a,v,i)=>a+(x[(i+1)%n]-x[i]-v)**2,0);
 const tree=[0];for(let i=0;i<n-1;i++)tree.push(tree[i]+b[i]);
 const global=[0];for(let i=0;i<n-1;i++)global.push(global[i]+b[i]-sum/n);
 const treeLoss=energy(tree),globalLoss=energy(global);
 let discrete=Infinity;for(const x of states)discrete=Math.min(discrete,energy(x));
 if(Math.abs(globalLoss-optimum)>1e-9||discrete+1e-9<optimum||Math.abs(treeLoss-sum*sum)>1e-9)throw Error("bound");
 rows.push({n,b,sum,treeLoss,globalLoss,discrete,compatible:sum===0});
 }
}
const summary=[3,4,5].map(n=>{const r=rows.filter(x=>x.n===n);return {n,cases:r.length,compatible:r.filter(x=>x.compatible).length,meanTree:r.reduce((a,x)=>a+x.treeLoss,0)/r.length,meanGlobal:r.reduce((a,x)=>a+x.globalLoss,0)/r.length,meanDiscrete:r.reduce((a,x)=>a+x.discrete,0)/r.length};});
const result={summary,rows};
console.log(JSON.stringify(result,null,2));
