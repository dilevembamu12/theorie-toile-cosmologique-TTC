// R05.E exact finite circle cycle pilot, Node.js.
const N=12,D=Array.from({length:N},(_,i)=>i),mod=x=>((x%N)+N)%N,d=x=>Math.min(mod(x),mod(-x));
const summary=[];let checks=0;
for(const n of [3,4]){
 const tuples=(k)=>k===0?[[]]:tuples(k-1).flatMap(a=>D.map(b=>[...a,b]));
 const states=tuples(n-1).map(a=>[0,...a]);let compatible=0,improved=0,totalMin=0,totalTree=0,evals=0;
 for(const b of tuples(n)){
  const H=d(b.reduce((s,v)=>s+v,0)),q=Math.floor(H/n),r=H%n,expected=(n-r)*q*q+r*(q+1)**2;
  let best=Infinity;for(const x of states){let loss=0;for(let i=0;i<n;i++)loss+=d(x[(i+1)%n]-x[i]-b[i])**2;best=Math.min(best,loss);evals++;}
  if(best!==expected||(best===0)!==(H===0))throw Error("cycle optimum");checks++;
  compatible+=+(H===0);improved+=+(best<H*H);totalMin+=best;totalTree+=H*H;
 }
 summary.push({n,cases:N**n,compatible,improved,evals,meanMin:totalMin/N**n,meanTree:totalTree/N**n});
}
// General isometry holonomy: exact fixed point tests in Z/12Z, including reflections.
let holonomyCases=0,holonomyChecks=0;
for(const s of [-1,1])for(const a of D)for(const t of [-1,1])for(const b of D){
 const direct=D.filter(x=>mod(t*mod(s*x+a)+b)===x);
 const predicted=D.filter(x=>mod((1-t*s)*x)===mod(t*a+b));
 if(JSON.stringify(direct)!==JSON.stringify(predicted))throw Error("holonomy");holonomyCases++;holonomyChecks++;
}
const result={summary,checks,holonomyCases,holonomyChecks};
console.log(JSON.stringify(result,null,2));
