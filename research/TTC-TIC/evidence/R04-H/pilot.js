// R04.H: deterministic finite linear propagation pilot, Node.js.
const n=6, graphs={path:[[0,1],[1,2],[2,3],[3,4],[4,5]],cycle:[[0,1],[1,2],[2,3],[3,4],[4,5],[5,0]],star:[[0,1],[0,2],[0,3],[0,4],[0,5]],complete:Array.from({length:n},(_,i)=>Array.from({length:n-i-1},(_,j)=>[i,i+j+1])).flat()};
const rows=[];let checks=0;
for(const [graph,edges] of Object.entries(graphs)){
 const deg=Array(n).fill(0);for(const [i,j] of edges){deg[i]++;deg[j]++;}
 const h=0.5/Math.max(...deg);
 for(let source=0;source<n;source++){
  let x=Array.from({length:n},(_,i)=>+(i===source));
  const dist=Array(n).fill(Infinity);dist[source]=0;for(let k=0;k<n;k++)for(const [i,j] of edges){dist[i]=Math.min(dist[i],dist[j]+1);dist[j]=Math.min(dist[j],dist[i]+1);}
  let previous=Infinity;
  for(let t=0;t<=30;t++){
   const mass=x.reduce((a,b)=>a+b,0),variance=x.reduce((a,b)=>a+(b-1/n)**2,0);
   if(Math.abs(mass-1)>1e-10||Math.min(...x)<-1e-10||variance>previous+1e-10||x.some((v,i)=>dist[i]>t&&Math.abs(v)>1e-10))throw Error("diffusion");
   checks++;previous=variance;
   rows.push({model:"diffusion",graph,source,t,mass,variance,x:[...x]});
   const y=[...x];for(const [i,j] of edges){y[i]+=h*(x[j]-x[i]);y[j]+=h*(x[i]-x[j]);}x=y;
  }
 }
}
const influence=[];
for(const k of [.5,.9,1,1.1,1.5]){
 let x=[1,0,0];for(let t=0;t<=20;t++){const mass=x.reduce((a,b)=>a+b,0);if(Math.abs(mass-k**t)>1e-8)throw Error("gain");checks++;influence.push({k,t,mass,x:[...x]});x=[k*x[2],k*x[0],k*x[1]];}
}
// Stable nilpotent feed-forward example exhibits transient amplification.
let z=[0,1];const transient=[];for(let t=0;t<=3;t++){transient.push({t,x:z,norm:Math.max(...z.map(Math.abs))});z=[10*z[1],0];}
const summary={diffusionTrajectories:24,diffusionSnapshots:rows.length,influenceSnapshots:influence.length,checks,finalVariance:Object.fromEntries(Object.keys(graphs).map(g=>[g,rows.filter(r=>r.graph===g&&r.t===30).reduce((a,r)=>a+r.variance,0)/n])),gainAt20:influence.filter(r=>r.t===20).map(({k,mass})=>({k,mass})),transient};
const result={summary,rows,influence};
console.log(JSON.stringify(result,null,2));
