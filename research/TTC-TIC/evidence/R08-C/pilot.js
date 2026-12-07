// R08.C: bounded disturbances and fixed-gain comparators.
const h=.01,N=600,alpha=1.2,mu=Math.sin(alpha)/alpha;
function run(seed,k,g,r){
 let s=seed+1;const rnd=()=>((s=(Math.imul(s,1664525)+1013904223)>>>0)/4294967296);
 let x=rnd(),c=rnd(),p=(2*rnd()-1)*alpha;const x0=x,c0=c,p0=p;
 const dx=.2*rnd(),dc=.2*rnd(),dp=.2*rnd(),w=1+3*rnd();
 let R=0,P=0,U=0,checks=0;
 for(let n=0;n<N;n++){
 const t=n*h,q=1-Math.cos(p),ux=-g*x-k*c*q,uc=-g*c-k*x*q,up=-(r+k*x*c)*Math.sin(p);
 const clip=v=>Math.max(0,Math.min(1,v));
 x=clip(x+h*(ux+dx*Math.sin(w*t)));c=clip(c+h*(uc+dc*Math.cos(w*t)));p+=h*(up+dp*Math.sin(w*t+.3));
 const a=1-h*g,b=1-h*r*mu;
 if(x>Math.pow(a,n+1)*x0+dx/g*(1-Math.pow(a,n+1))+1e-12||c>Math.pow(a,n+1)*c0+dc/g*(1-Math.pow(a,n+1))+1e-12||Math.abs(p)>Math.pow(b,n+1)*Math.abs(p0)+dp/(r*mu)*(1-Math.pow(b,n+1))+1e-12||Math.abs(p)>alpha+1e-12)throw Error("bound");
 checks++;R+=h*(x*x+c*c);P+=h*(1-Math.cos(p));U+=h*(ux*ux+uc*uc+up*up);
 }
 return {R,P,U,J:R+P,checks};
}
const avg=(start,n,k,g,r)=>{const a=Array.from({length:n},(_,i)=>run(start+i,k,g,r));return Object.fromEntries(["R","P","U","J","checks"].map(key=>[key,a.reduce((s,v)=>s+v[key],0)/(key==="checks"?1:n)]));};
const coupled=avg(0,40,4,1,1),grid=[];
for(const g of [1,1.25,1.5,2,2.5,3])for(const r of [1,1.25,1.5,2,2.5,3])grid.push({g,r,...avg(0,40,0,g,r)});
const selected=grid.filter(v=>v.U<=coupled.U+1e-12).sort((a,b)=>a.J-b.J||a.U-b.U)[0];
const test=[{name:"unit",...avg(1000,80,0,1,1)},{name:"coupled",...avg(1000,80,4,1,1)},{name:"fixed",...avg(1000,80,0,selected.g,selected.r)}];
const result={h,N,alpha,mu,coupled,grid,selected,test,checks:coupled.checks+grid.reduce((s,v)=>s+v.checks,0)+test.reduce((s,v)=>s+v.checks,0)};
console.log(JSON.stringify(result,null,2));
