// R08.J: exact integer budget reserve and weighted antisymmetry regression.
let reserve=0,weighted=0,unweightedFailures=0;
for(let N=1;N<=40;N++)for(let B0=1;B0<=30;B0++){let B=B0;for(let n=0;n<N;n++){let spend=Math.floor(B/(N-n));B-=spend;if(B*N<B0*(N-n-1))throw Error("reserve");reserve++;}}
for(let mask=1;mask<64;mask++){const E=[];let bit=0;for(let i=0;i<4;i++)for(let j=i+1;j<4;j++,bit++)if(mask>>bit&1)E.push([i,j]);const d=Array.from({length:4},(_,i)=>E.filter(e=>e.includes(i)).length);for(let state=0;state<81;state++){let x=Array.from({length:4},(_,i)=>Math.floor(state/3**i)%3),f=[0,0,0,0],g=[0,0,0,0];for(const [i,j] of E){let q=x[j]-x[i];f[i]+=q/d[i];f[j]-=q/d[j];g[i]+=q/Math.sqrt(d[i]*d[j]);g[j]-=q/Math.sqrt(d[i]*d[j]);}if(Math.abs(f.reduce((s,v,i)=>s+v*d[i],0))>1e-10||Math.abs(g.reduce((s,v)=>s+v,0))>1e-10)throw Error("conservation");weighted++;unweightedFailures+=+(Math.abs(f.reduce((s,v)=>s+v,0))>1e-10);}}
const result={reserve,weighted,unweightedFailures,total:reserve+weighted};
console.log(JSON.stringify(result,null,2));
