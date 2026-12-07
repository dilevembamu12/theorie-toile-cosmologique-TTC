// R06.G exact joint-score bounds and critical guards.
const X=[0,1,2,3],weights=[1,2,4],W=7;
let cases=0,checks=0,strictLower=0,strictUpper=0,allMarginalPossibleButNoJoint=0,naiveAccept=0,criticalNotRobust=0,criticalViolationCertain=0;
for(let a=0;a<16;a++)for(let b=0;b<16;b++)for(let c=0;c<16;c++)for(let obs=1;obs<16;obs++){
 const masks=[a,b,c],B=X.filter(x=>obs&(1<<x));
 const score=x=>masks.reduce((s,m,j)=>s+weights[j]*Number(Boolean(m&(1<<x))),0);
 const scores=B.map(score),L=Math.min(...scores),H=Math.max(...scores);
 const l=masks.reduce((s,m,j)=>s+weights[j]*Number((m&obs)===obs),0),h=masks.reduce((s,m,j)=>s+weights[j]*Number(Boolean(m&obs)),0);
 if(l>L||H>h||L>H)throw Error("bounds");checks++;
 if((L===W)!==B.every(x=>masks.every(m=>m&(1<<x)))||(H===W)!==B.some(x=>masks.every(m=>m&(1<<x))))throw Error("joint fidelity");checks++;
 strictLower+=+(l<L);strictUpper+=+(H<h);allMarginalPossibleButNoJoint+=+(h===W&&H<W);
 // nominal optimistic threshold 5/7, requirement 0 is critical
 const accept=H>=5;naiveAccept+=+accept;criticalNotRobust+=+(accept&&(a&obs)!==obs);criticalViolationCertain+=+(accept&&!(a&obs));
 cases++;
}
let rankChecks=0,rankReversals=0,robustPairs=0;
const profiles=Array.from({length:27},(_,i)=>[i%3,Math.floor(i/3)%3,Math.floor(i/9)]);
for(let i=0;i<profiles.length;i++)for(let j=i+1;j<profiles.length;j++){
 const d=profiles[i].map((x,k)=>x-profiles[j][k]);
 const vals=[];for(let a=0;a<=4;a++)for(let b=0;b<=4-a;b++){const c=4-a-b;vals.push(a*d[0]+b*d[1]+c*d[2]);}
 if(Math.min(...vals)!==4*Math.min(...d)||Math.max(...vals)!==4*Math.max(...d))throw Error("weight extrema");rankChecks++;
 rankReversals+=+(Math.min(...vals)<0&&Math.max(...vals)>0);robustPairs+=+(Math.min(...vals)>0||Math.max(...vals)<0);
}
const result={joint:{cases,checks,strictLower,strictUpper,allMarginalPossibleButNoJoint,naiveAccept,criticalNotRobust,criticalViolationCertain},ranking:{pairs:rankChecks,rankReversals,robustPairs},totalChecks:checks+rankChecks};
console.log(JSON.stringify(result,null,2));
