// R08.G: active information acquisition with periodic message availability.
// Four independent hidden bits; six sensors, each gives a deterministic parity.
// Sensor availability repeats every 3 slots; one query per slot, budget 3.
const pop=x=>{let n=0;while(x){n+=x&1;x>>=1;}return n;};
const parity=(x,m)=>pop(x&m)%2;
const states=Array.from({length:16},(_,i)=>i);
function scenario(seed){let s=(seed^0x9e3779b9)>>>0;const rnd=()=>{s^=s<<13;s^=s>>>17;s^=s<<5;return(s>>>0)/4294967296;};const sensors=Array.from({length:6},()=>({mask:1+Math.floor(15*rnd()),phase:Math.floor(3*rnd())}));return {sensors,target:1+Math.floor(15*rnd()),truth:Math.floor(16*rnd())};}
const value=(B,m)=>Math.max(...[0,1].map(y=>B.filter(x=>parity(x,m)===y).length))/B.length;
const split=(B,m)=>[0,1].map(y=>B.filter(x=>parity(x,m)===y)).filter(b=>b.length);
function run(S,mode){let B=states.slice(),used=new Set(),cost=0,checks=0;
for(let t=0;t<6;t++){if(cost===3)break;
const available=S.sensors.map((s,i)=>({...s,i})).filter(s=>s.phase===t%3&&!used.has(s.i));
if(!available.length)continue;
const gain=(s)=>split(B,s.mask).reduce((z,b)=>z+b.length/B.length*value(b,S.target),0)-value(B,S.target);
const info=s=>1-split(B,s.mask).reduce((z,b)=>z+(b.length/B.length)**2,0);
const score=s=>mode==="fifo"?-s.i:mode==="entropy"?info(s):mode==="target"?gain(s):gain(s)+.25*info(s);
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
const modes=["fifo","entropy","target","hybrid"],rows=[];let checks=0;
for(let i=0;i<240;i++){const S=scenario(10007+7919*i),opt=oracle(S),r=modes.map(m=>run(S,m));for(const a of r){if(a.value>opt+1e-12)throw Error("oracle");checks+=a.checks+1;}rows.push({i,opt,r});}
const means=modes.map((mode,i)=>({mode,value:rows.reduce((s,r)=>s+r.r[i].value,0)/rows.length,cost:rows.reduce((s,r)=>s+r.r[i].cost,0)/rows.length,exact:rows.filter(r=>r.r[i].value===1).length}));
const result={scenarios:rows.length,checks,means,oracle:rows.reduce((s,r)=>s+r.opt,0)/rows.length,rows};
console.log(JSON.stringify(result,null,2));
