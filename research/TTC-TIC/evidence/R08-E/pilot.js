// R08.E: matched grid sizes, causal budget pacing and adaptive coupling.
const h=.02,N=300,B0=.8,M=2,alpha=1.2;
function scenario(seed){let s=(seed^0x9e3779b9)>>>0;const rnd=()=>{s^=s<<13;s^=s>>>17;s^=s<<5;return (s>>>0)/4294967296;};return {x:rnd(),c:rnd(),p:(2*rnd()-1)*alpha,ax:.2*rnd(),ac:.2*rnd(),ap:.2*rnd(),w:1+3*rnd(),kind:seed%4};}
function run(seed,P){const d=scenario(seed);let {x,c,p}=d,B=B0,k=0,R=0,F=0,U=0,exit=false,exhausted=false,checks=0;
for(let n=0;n<N;n++){const q=1-Math.cos(p),t=n*h,remaining=(N-n)*h;
const target=P.K*Math.min(1,q/.5)*Math.min(1,B/(B0*remaining/(N*h)));
k=P.type==="adaptive"?k+.1*(target-k):P.K;
const v=[-P.a*x-k*c*q,-(P.b+k*x*c)*Math.sin(p),-P.a*c-k*x*q];
const norm=Math.hypot(...v),cap=Math.min(M,Math.sqrt(B/h),P.pace?Math.sqrt(P.pace*B/remaining):Infinity);
const scale=norm?Math.min(1,cap/norm):1,u=v.map(z=>z*scale),cost=h*u.reduce((s,z)=>s+z*z,0);
if(cost>B+1e-12||Math.hypot(...u)>M+1e-12||k<0||k>P.K+1e-12)throw Error("command");
B=Math.max(0,B-cost);U+=cost;
const wave=z=>d.kind===0?Math.sin(z):d.kind===1?Math.sign(Math.sin(z)):d.kind===2?(z<2?1:z<4?-1:0):1;
const clip=z=>Math.max(0,Math.min(1,z));
x=clip(x+h*(u[0]+d.ax*wave(d.w*t)));p+=h*(u[1]+d.ap*wave(d.w*t+.7));c=clip(c+h*(u[2]+d.ac*wave(d.w*t+1.2)));
exit||=Math.abs(p)>alpha+1e-12;exhausted||=B<1e-12;
if(!Number.isFinite(p)||Math.abs(U+B-B0)>1e-10||U>B0+1e-10||x<0||x>1||c<0||c>1)throw Error("state");checks++;
R+=h*(x*x+c*c);F+=h*(1-Math.cos(p));}
return {J:R+F,R,F,U,exit:+exit,exhausted:+exhausted,checks};}
const train=Array.from({length:48},(_,i)=>207+7919*i),test=Array.from({length:96},(_,i)=>2000003+104729*i);
const avg=(seeds,p)=>{const rows=seeds.map(s=>run(s,p));return Object.fromEntries(["J","R","F","U","exit","exhausted","checks"].map(k=>[k,rows.reduce((a,r)=>a+r[k],0)/(["checks","exit","exhausted"].includes(k)?1:rows.length)]));};
const families=["fixed","paced","constant","adaptive"],grids=families.map(type=>{const arr=[];for(const a of [.5,1,1.5,2])for(const b of [.5,1,1.5,2])for(const z of [.5,1,2]){const P={type,a,b,K:type==="constant"||type==="adaptive"?z:0,pace:type==="paced"?z:type==="adaptive"?1:0};if(type==="fixed"&&z!==1)continue;arr.push({P,...avg(train,P)});}return arr;});
const chosen=grids.map(g=>g.slice().sort((a,b)=>a.J-b.J)[0]);const results=chosen.map(r=>({P:r.P,...avg(test,r.P)}));
const result={h,N,B0,M,alpha,trainN:48,testN:96,gridSizes:grids.map(g=>g.length),grids,chosen,results,checks:grids.flat().reduce((a,r)=>a+r.checks,0)+results.reduce((a,r)=>a+r.checks,0)};
console.log(JSON.stringify(result,null,2));
