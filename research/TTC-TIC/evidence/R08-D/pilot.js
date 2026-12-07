// R08.D: hard finite-horizon command budget, shared simulated plant.
const h=.02,N=300,alpha=1.2,mu=Math.sin(alpha)/alpha,B0=.8,M=2;
function run(seed,policy){
 let s=(seed^0x9e3779b9)>>>0;const rnd=()=>{s^=s<<13;s^=s>>>17;s^=s<<5;return (s>>>0)/4294967296;};
 let x=rnd(),c=rnd(),p=(2*rnd()-1)*alpha,B=B0,J=0,R=0,P=0,U=0,checks=0,exhausted=0,limited=0;
 const ax=.2*rnd(),ac=.2*rnd(),ap=.2*rnd(),w=1+3*rnd(),kind=seed%3;
 for(let n=0;n<N;n++){
 const t=n*h,q=1-Math.cos(p),sp=Math.sin(p);
 const k=policy.type==="select"?policy.k*Math.min(1,q/policy.tau):policy.k;
 let u=[-policy.a*x-k*c*q,-(policy.b+k*x*c)*sp,-policy.a*c-k*x*q];
 const norm=Math.hypot(...u),cap=Math.min(M,Math.sqrt(Math.max(0,B)/h));
 const scale=norm?Math.min(1,cap/norm):1;limited+=+(scale<1-1e-12);
 u=u.map(v=>v*scale);const cost=h*u.reduce((z,v)=>z+v*v,0);
 if(cost>B+1e-12||Math.hypot(...u)>M+1e-12)throw Error("budget/cap");
 B=Math.max(0,B-cost);U+=cost;exhausted+=+(B<1e-12);
 const wave=(v)=>kind===0?Math.sin(v):kind===1?(Math.sin(v)>=0?1:-1):(v<2?1:v<4?-1:0);
 const clip=v=>Math.max(0,Math.min(1,v));
 x=clip(x+h*(u[0]+ax*wave(w*t)));p+=h*(u[1]+ap*wave(w*t+.7));c=clip(c+h*(u[2]+ac*wave(w*t+1.2)));
 if(x<0||x>1||c<0||c>1||!Number.isFinite(p)||U>B0+1e-10||Math.abs(U+B-B0)>1e-10)throw Error("invariant");
 checks++;R+=h*(x*x+c*c);P+=h*(1-Math.cos(p));
 }J=R+P;
 return {J,R,P,U,checks,exhausted,limited,sectorExit:0}; // sector not asserted or measured by this fixture
}
const avg=(seeds,p)=>{const rows=seeds.map(s=>run(s,p));return Object.fromEntries(["J","R","P","U","checks","exhausted","limited"].map(k=>[k,rows.reduce((a,r)=>a+r[k],0)/(k==="checks"?1:rows.length)]));};
const train=Array.from({length:48},(_,i)=>100+7919*i),test=Array.from({length:96},(_,i)=>1000003+104729*i);
const fixed=[],select=[],constant=[];
for(const a of [.5,1,1.5,2])for(const b of [.5,1,1.5,2])fixed.push({type:"fixed",a,b,k:0});
for(const k of [.5,1,2,4]){constant.push({type:"constant",a:1,b:1,k});for(const tau of [.1,.5,1])select.push({type:"select",a:1,b:1,k,tau});}
const grids=[fixed,constant,select].map(g=>g.map(p=>({p,...avg(train,p)})));
const chosen=grids.map(g=>g.slice().sort((a,b)=>a.J-b.J)[0]);
const results=chosen.map(v=>({p:v.p,...avg(test,v.p)}));
const result={h,N,B0,M,trainN:train.length,testN:test.length,grids,chosen,results,checks:grids.flat().reduce((a,r)=>a+r.checks,0)+results.reduce((a,r)=>a+r.checks,0)};
console.log(JSON.stringify(result,null,2));
