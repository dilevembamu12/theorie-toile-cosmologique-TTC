// R08.H: targeted regressions and factorial controls, derived from archived E/G.
const dynamics=(()=>{// R08.E: matched grid sizes, causal budget pacing and adaptive coupling.
const h=.02,N=300,B0=.8,M=2,alpha=1.2;
function scenario(seed){let s=(seed^0x9e3779b9)>>>0;const rnd=()=>{s^=s<<13;s^=s>>>17;s^=s<<5;return (s>>>0)/4294967296;};return {x:rnd(),c:rnd(),p:(2*rnd()-1)*alpha,ax:.2*rnd(),ac:.2*rnd(),ap:.2*rnd(),w:1+3*rnd(),kind:seed%4};}
function run(seed,P){const d=scenario(seed);let {x,c,p}=d,B=B0,k=0,R=0,F=0,U=0,exit=false,exhausted=false,checks=0;
for(let n=0;n<N;n++){const q=1-Math.cos(p),t=n*h,remaining=(N-n)*h;
const target=P.K*Math.min(1,q/.5)*Math.min(1,B/(B0*remaining/(N*h)));
k=P.type==="adaptive"?k+P.rho*(target-k):P.K;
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

const train=Array.from({length:32},(_,i)=>4003+7919*i),test=Array.from({length:64},(_,i)=>5000011+104729*i);
function avg(seeds,P){const r=seeds.map(s=>run(s,P));return Object.fromEntries(["J","R","F","U","exit","exhausted","checks"].map(k=>[k,r.reduce((a,x)=>a+x[k],0)/(["checks","exit","exhausted"].includes(k)?1:r.length)]));}
const rows=[];let checks=0;
for(const type of ["fixed","constant","adaptive"])for(const pace of [0,1,2]){let grid=[];for(const a of [.5,1,1.5])for(const b of [.5,1,1.5])for(const K of type==="fixed"?[0]:[.5,2])for(const rho of type==="adaptive"?[.1,.5]:[0]){const P={type,a,b,K,rho,pace};const r=avg(train,P);checks+=r.checks;grid.push({P,...r});}grid.sort((a,b)=>a.J-b.J);const best=grid[0],r=avg(test,best.P);checks+=r.checks;rows.push({type,pace,gridN:grid.length,best:best.P,trainJ:best.J,...r});}
return {rows,checks};})();
const acquisition=(()=>{// R08.G: active information acquisition with periodic message availability.
// Four independent hidden bits; six sensors, each gives a deterministic parity.
// Sensor availability repeats every 3 slots; one query per slot, budget 3.
const pop=x=>{let n=0;while(x){n+=x&1;x>>=1;}return n;};
const parity=(x,m)=>pop(x&m)%2;
const states=Array.from({length:16},(_,i)=>i);
function scenario(seed){let s=(seed^0x9e3779b9)>>>0;const rnd=()=>{s^=s<<13;s^=s>>>17;s^=s<<5;return(s>>>0)/4294967296;};const sensors=Array.from({length:6},()=>({mask:1+Math.floor(15*rnd()),phase:Math.floor(3*rnd())}));return {sensors,target:1+Math.floor(15*rnd()),truth:Math.floor(16*rnd())};}
const value=(B,m)=>Math.max(...[0,1].map(y=>B.filter(x=>parity(x,m)===y).length))/B.length;
const split=(B,m)=>[0,1].map(y=>B.filter(x=>parity(x,m)===y)).filter(b=>b.length);
function run(S,mode,weight=.25){let B=states.slice(),used=new Set(),cost=0,checks=0;
for(let t=0;t<6;t++){if(cost===3||value(B,S.target)===1)break;
const available=S.sensors.map((s,i)=>({...s,i})).filter(s=>s.phase===t%3&&!used.has(s.i));
if(!available.length)continue;
const gain=(s)=>split(B,s.mask).reduce((z,b)=>z+b.length/B.length*value(b,S.target),0)-value(B,S.target);
const info=s=>1-split(B,s.mask).reduce((z,b)=>z+(b.length/B.length)**2,0);
const score=s=>mode==="fifo"?-s.i:mode==="entropy"?info(s):mode==="target"?gain(s):gain(s)+weight*info(s);
available.sort((a,b)=>score(b)-score(a)||a.i-b.i);
const a=available[0];if(mode==="target"&&gain(a)<=1e-12)continue;
if(mode==="hybrid"&&value(B,S.target)===1)break;
B=B.filter(x=>parity(x,a.mask)===parity(S.truth,a.mask));used.add(a.i);cost++;
if(!B.includes(S.truth)||cost>3||!B.length)throw Error("belief/budget");checks++;
}
return {value:value(B,S.target),cost,checks};}
function oracle(S){const memo=new Map();function dp(B,t,used,b){if(t===6||!b||value(B,S.target)===1)return value(B,S.target);
const key=B.join(",")+"|"+t+"|"+used+"|"+b;if(memo.has(key))return memo.get(key);
let v=dp(B,t+1,used,b);
for(let i=0;i<6;i++){const a=S.sensors[i];if((used>>i&1)||a.phase!==t%3)continue;v=Math.max(v,split(B,a.mask).reduce((z,c)=>z+c.length/B.length*dp(c,t+1,used|1<<i,b-1),0));}
memo.set(key,v);return v;}return dp(states,0,0,3);}

const train=Array.from({length:120},(_,i)=>70001+7919*i),test=Array.from({length:240},(_,i)=>900001+104729*i);
let checks=0;
function evaluate(seeds,mode,weight){const r=seeds.map(seed=>run(scenario(seed),mode,weight));checks+=r.reduce((a,x)=>a+x.checks,0);return {mode,weight,V:r.reduce((a,x)=>a+x.value,0)/r.length,cost:r.reduce((a,x)=>a+x.cost,0)/r.length,exact:r.filter(x=>x.value===1).length};}
const tune=[.01,.1,.25,.5,1,2,4].map(w=>evaluate(train,"hybrid",w));tune.sort((a,b)=>b.V-a.V||a.cost-b.cost);const rows=["fifo","entropy","target","hybrid"].map(m=>evaluate(test,m,tune[0].weight));
let exact=0;
for(const seed of test){const S=scenario(seed),opt=oracle(S);let best=0;function search(t,maskset,span,b){if(span.has(S.target)){best=1;return;}if(t===6||!b||best)return;search(t+1,maskset,span,b);for(let i=0;i<6;i++){const a=S.sensors[i];if((maskset>>i&1)||a.phase!==t%3)continue;const ns=new Set([...span,...Array.from(span,x=>x^a.mask)]);search(t+1,maskset|1<<i,ns,b-1);}}search(0,0,new Set([0]),3);if(opt!==(.5+.5*best))throw Error("span oracle");checks++;exact+=best;}
return {tune,rows,oracleV:.5+.5*exact/test.length,oracleExact:exact,checks};})();
const result={dynamics,acquisition,checks:dynamics.checks+acquisition.checks};
console.log(JSON.stringify(result,null,2));
