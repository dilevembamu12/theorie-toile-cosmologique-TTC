// R06.E exhaustive two-request interleavings: read, commit.
const schedules=["AABB","ABAB","ABBA","BAAB","BABA","BBAA"];
const policies=["snapshot-debit","snapshot-overwrite","atomic-recheck","version-CAS"];
const stats=Object.fromEntries(policies.map(p=>[p,{runs:0,unsafe:0,lostAccounting:0,accepted:0,blocked:0}]));
let checks=0;
for(let initial=0;initial<=10;initial++)for(let a=1;a<=10;a++)for(let b=1;b<=10;b++)for(const schedule of schedules)for(const policy of policies){
 let stock=initial,version=0,accepted=0,blocked=0,spent=0,unsafe=false;const reads={},q={A:a,B:b};
 for(const id of schedule){
 if(!reads[id]){reads[id]={stock,version};continue;}
 const r=reads[id];const ok=policy==="atomic-recheck"?stock>=q[id]:r.stock>=q[id]&&(policy!=="version-CAS"||r.version===version);
 if(ok){stock=policy==="snapshot-overwrite"?r.stock-q[id]:stock-q[id];version++;accepted++;spent+=q[id];}else blocked++;
 unsafe ||= stock<0;
 }
 const lost=stock!==initial-spent;const s=stats[policy];s.runs++;s.unsafe+=+unsafe;s.lostAccounting+=+lost;s.accepted+=accepted;s.blocked+=blocked;
 if(policy==="atomic-recheck"||policy==="version-CAS"){if(unsafe||lost)throw Error("invariant");checks++;}
}
let traceChecks=0,finalOnlyFalseAccept=0;
// All triples of signed stock changes, each in [-3,3].
for(let s=0;s<=5;s++)for(let a=-3;a<=3;a++)for(let b=-3;b<=3;b++)for(let c=-3;c<=3;c++){
 const states=[s,s+a,s+a+b,s+a+b+c];const safe=states.every(x=>x>=0);
 let running=s,ok=true;for(const d of [a,b,c]){if(running+d<0){ok=false;break;}running+=d;}
 if(ok!==safe)throw Error("trace");traceChecks++;finalOnlyFalseAccept+=+(states[3]>=0&&!safe);
}
const result={stats,checks,traceChecks,finalOnlyFalseAccept};
console.log(JSON.stringify(result,null,2));
