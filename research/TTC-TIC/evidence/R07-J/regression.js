// R07.J independent targeted regressions.
let rev=0,stale=0,missing=0,both=0;
const rules=[[1,2],[2,1],[2,4],[4,8],[8,4],[3,8],[16,32],[32,16]];
const close=(b,r)=>{let s=b;for(;;){let n=s;for(const [a,h] of r)if((s&a)===a)n|=h;if(n===s)return s;s=n;}};
let ruleRev=0,ruleLoss=0;
for(let m=0;m<256;m++){const r=rules.filter((_,i)=>m>>i&1);for(let b=0;b<64;b++){
 const c=close(b,r);
 for(let i=0;i<6;i++)if(b>>i&1){const x=close(b&~(1<<i),r),cache=c&~(1<<i);const extra=!!(cache&~x),lost=!!(x&~cache);stale+=+extra;missing+=+lost;both+=+(extra&&lost);if(x&~c)throw Error("retraction");rev++;}
 for(let i=0;i<r.length;i++){const x=close(b,r.filter((_,j)=>j!==i));if(x&~c)throw Error("rule deletion");ruleRev++;ruleLoss+=+(x!==c);}
}}
// Witness strict adaptive planning gain: start states 0,1; intermediate 2,3; target4, bad5.
// Both first actions map 0->2,1->3; second action 0 works only at2, 1 only at3.
const T=[[2,2],[3,3],[4,5],[5,4],[4,4],[5,5]];
let adaptiveChecks=0;const witness=[];
for(const distinguish of [false,true]){const obs=x=>distinguish&&x===3?1:0;let fixed=0,adaptive=0;
for(let u=0;u<2;u++)for(let v=0;v<2;v++)fixed=Math.max(fixed,+[0,1].every(x=>T[T[x][u]][v]===4));
for(let u=0;u<2;u++)for(let p=0;p<4;p++)adaptive=Math.max(adaptive,+[0,1].every(x=>{const y=T[x][u];return T[y][p>>obs(y)&1]===4;}));
if(fixed!==0||adaptive!==+distinguish)throw Error("witness");adaptiveChecks++;witness.push({distinguish,fixed,adaptive});}
// Exact global scheduling oracle on small instances; 3 circular slots, 6 jobs, cap 1 or2.
// Independent enumeration of subsets/permutations, compare greedy dispatch.
let schedulingChecks=0,strict=0,gap=0,maxGap=0;const schedules=[];
for(let seed=0;seed<120;seed++){let s=seed+1;const rnd=()=>((s=(Math.imul(s,1664525)+1013904223)>>>0)/4294967296);
const jobs=Array.from({length:6},(_,id)=>({id,w:1+Math.floor(rnd()*4),p:Math.floor(rnd()*3),g:Math.floor(rnd()*3)}));
const cap=1+seed%2,n=3*cap;
const inc=(j,t,used)=>j.w-(1-Math.cos(2*Math.PI*(t-j.p)/3))-2*Number(used.has(j.g));
let left=jobs.slice(),greedy=0;for(let t=0;t<3;t++){let used=new Set();for(let k=0;k<cap;k++){left.sort((a,b)=>inc(b,t,used)-inc(a,t,used)||a.id-b.id);const j=left.shift();greedy+=inc(j,t,used);used.add(j.g);}}
let best=-Infinity;function enumerate(rest,i,used,val){if(i===n){best=Math.max(best,val);return;}const t=Math.floor(i/cap),u=i%cap===0?new Set():used;for(const j of rest){const next=new Set(u);next.add(j.g);enumerate(rest.filter(k=>k.id!==j.id),i+1,next,val+inc(j,t,u));}}
enumerate(jobs,0,new Set(),0);if(greedy>best+1e-9)throw Error("oracle");schedulingChecks++;const g=best-greedy;strict+=+(g>1e-9);gap+=g;maxGap=Math.max(maxGap,g);schedules.push({seed,cap,greedy,best,gap:g});}
const result={rev,stale,missing,both,union:stale+missing-both,ruleRev,ruleLoss,adaptiveChecks,witness,schedulingChecks,strict,meanGap:gap/120,maxGap,schedules,total:rev+ruleRev+adaptiveChecks+schedulingChecks};
console.log(JSON.stringify(result,null,2));
