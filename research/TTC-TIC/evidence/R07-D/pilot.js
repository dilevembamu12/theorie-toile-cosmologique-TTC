// R07.D: one-bit memory, future task distribution, exact decoder.
const X=[0,1,2,3],pop=m=>X.filter(x=>m&(1<<x)).length;
const score=(m,t)=>[m,15^m].reduce((s,b)=>s+Math.max(pop(b&t),pop(b&(15^t))),0);
let cases=0,checks=0,shiftLoss=0,jointBetter=0,irreversible=0;
for(let a=0;a<16;a++)for(let b=0;b<16;b++)for(let w=0;w<=4;w++){
 const current=Array.from({length:16},(_,m)=>m).sort((m,n)=>score(n,a)-score(m,a)||m-n)[0];
 const objective=m=>w*score(m,a)+(4-w)*score(m,b);
 const best=Math.max(...Array.from({length:16},(_,m)=>objective(m)));
 if(best<objective(current)||best>16)throw Error("bound");checks++;cases++;
 shiftLoss+=+(score(current,b)<4);jointBetter+=+(best>objective(current));
 irreversible+=+(!Array.from({length:16},(_,m)=>m).some(m=>score(m,a)===4&&score(m,b)===4));
}
// Versioned replay: two records with validity and acquisition independently varied.
// Compare as-of filter with independent explicit enumeration of visible candidates.
let replay=0,latestWrong=0;
for(let a=0;a<4;a++)for(let b=0;b<4;b++)for(let v=1;v<4;v++)for(let t=0;t<4;t++)for(let s=0;s<4;s++){
 const records=[{id:0,acq:a,start:0,end:v},{id:1,acq:b,start:v,end:4}];
 const visible=records.filter(r=>r.acq<=s&&r.start<=t&&t<r.end);
 const actual=visible.length?visible[0].id:-1;
 const expected=t<v?(a<=s?0:-1):(b<=s?1:-1);
 if(actual!==expected)throw Error("asof");replay++;
 const latest=records.filter(r=>r.acq<=s).sort((x,y)=>y.acq-x.acq||y.id-x.id)[0]?.id??-1;
 latestWrong+=+(latest!==expected);
}
const result={memory:{cases,checks,shiftLoss,jointBetter,irreversible},temporal:{replay,latestWrong},total:checks+replay};
console.log(JSON.stringify(result,null,2));
