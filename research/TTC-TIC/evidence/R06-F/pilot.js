// R06.F finite robust viability, exhaustive two-state systems.
const X=[0,1,2],S=[0,1],actions=[0,1],sets=[1,2,3,4,5,6,7];
const succ=(m)=>X.filter(x=>m&(1<<x));
let models=0,checks=0,shrinks=0,empty=0,oneStepTrap=0;
for(const a of sets)for(const b of sets)for(const c of sets)for(const d of sets){
 const T=[[a,b],[c,d],[4,4]],pre=K=>S.filter(x=>actions.some(u=>succ(T[x][u]).every(y=>K.includes(y))));
 let K=S,steps=0;while(true){const L=pre(K);if(L.join()===K.join())break;K=L;steps++;}
 const policies=[[0,0],[0,1],[1,0],[1,1]];
 const brute=S.filter(x=>policies.some(p=>{let R=[x];for(let i=0;i<3;i++){R=[...new Set(R.flatMap(y=>y===2?[2]:succ(T[y][p[y]])))];if(R.includes(2))return false;}return true;}));
 if(K.join()!==brute.join())throw Error("viability");checks++;models++;shrinks+=+(steps>0);empty+=+!K.length;oneStepTrap+=pre(S).filter(x=>!K.includes(x)).length;
}
// two-agent consensus with interval constraints, exact dyadic arithmetic.
let trajectories=0,consensusChecks=0,unsafe=0,finalSafeAfterUnsafe=0,finalConsensus=0;
for(let x=0;x<=8;x++)for(let y=0;y<=8;y++)for(const h of [.25,.5,.75,1,1.25]){
 let a=x,b=y,bad=false;for(let t=0;t<12;t++){const aa=(1-h)*a+h*b,bb=h*a+(1-h)*b;
 if(Math.abs(aa+bb-x-y)>1e-9)throw Error("balance");consensusChecks++;
 if(h<=1&&(aa<Math.min(x,y)-1e-9||aa>Math.max(x,y)+1e-9||bb<Math.min(x,y)-1e-9||bb>Math.max(x,y)+1e-9))throw Error("convex hull");
 if(h<=1)consensusChecks++;
 bad ||= aa<0||aa>8||bb<0||bb>8;a=aa;b=bb;
 }
 trajectories++;unsafe+=+bad;finalSafeAfterUnsafe+=+(bad&&a>=0&&a<=8&&b>=0&&b<=8);finalConsensus+=+(Math.abs(a-b)<.01);
}
// Spectrally convergent but nonpositive mixing on three nodes: path Laplacian h=.6.
let convergentUnsafe=0,convergentRecovered=0;
for(let a=0;a<=4;a++)for(let b=0;b<=4;b++)for(let c=0;c<=4;c++){
 let x=[a,b,c],bad=false;for(let t=0;t<100;t++){const [p,q,r]=x;x=[.4*p+.6*q,.6*p-.2*q+.6*r,.6*q+.4*r];bad ||= x.some(v=>v< -1e-10||v>4+1e-10);}
 if(Math.max(...x)-Math.min(...x)>1e-8)throw Error("convergence");checks++;convergentUnsafe+=+bad;convergentRecovered+=+(bad&&x.every(v=>v>=-1e-10&&v<=4+1e-10));
}
const result={viability:{models,shrinks,empty,oneStepTrap},consensus:{trajectories,consensusChecks,unsafe,finalSafeAfterUnsafe,finalConsensus},path:{cases:125,convergentUnsafe,convergentRecovered},checks:checks+consensusChecks};
console.log(JSON.stringify(result,null,2));
