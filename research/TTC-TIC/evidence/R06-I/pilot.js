// R06.I: exact weighted repair with protected constraints.
const X=[0,1,2,3],w=[1,2,4],sat=(m,s)=>X.some(x=>m.every((v,j)=>!(s&(1<<j))||(v&(1<<x))));
let cases=0,checks=0,impossible=0,greedyWorse=0,greedyCost=0,optCost=0,feasible=0;
for(let a=0;a<16;a++)for(let b=0;b<16;b++)for(let c=0;c<16;c++)for(let hard=0;hard<8;hard++){
 const m=[a,b,c],cost=d=>w.reduce((s,v,j)=>s+((d>>j&1)*v),0);
 const cores=[];for(let s=1;s<8;s++)if(!sat(m,s)&&w.every((_,j)=>!(s&(1<<j))||sat(m,s&~(1<<j))))cores.push(s);
 const candidates=[];for(let d=0;d<8;d++)if(!(d&hard)){
 const ok=sat(m,7^d),hit=cores.every(s=>s&d);if(ok!==hit)throw Error("duality");checks++;if(ok)candidates.push(d);
 }
 candidates.sort((a,b)=>cost(a)-cost(b)||a-b);const best=candidates[0];cases++;
 if((best===undefined)===sat(m,hard))throw Error("hard feasibility");checks++;
 if(best===undefined){impossible++;continue;}feasible++;
 // Greedy remove cheapest eligible constraint in first remaining core.
 let d=0;while(!sat(m,7^d)){const core=cores.find(s=>!(s&d));const choices=w.map((v,j)=>({v,j})).filter(({j})=>(core&(1<<j))&&!(hard&(1<<j))).sort((a,b)=>a.v-b.v);if(!choices.length)throw Error("greedy");d|=1<<choices[0].j;}
 if(cost(d)<cost(best))throw Error("optimality");checks++;greedyWorse+=+(cost(d)>cost(best));greedyCost+=cost(d);optCost+=cost(best);
}
// Robust reachability: all two-action nonempty successor sets for two safe states; third state target, fourth forbidden.
let models=0,reachChecks=0,greedyTraps=0;
const sets=Array.from({length:15},(_,i)=>i+1);
for(const a of sets)for(const b of sets)for(const c of sets)for(const d of sets){
 const T=[[a,b],[c,d]],target=4;let R=target;
 for(let i=0;i<3;i++){let next=R;for(let x=0;x<2;x++)if(T[x].some(m=>(m&R)===m))next|=1<<x;if(next===R)break;R=next;}
 // Independent exhaustive stationary policy test: every possible path reaches target within 2 transitions.
 for(let x=0;x<2;x++){
 const works=[0,1,2,3].some(p=>{let states=1<<x;for(let t=0;t<2;t++){let ns=states&12;for(let j=0;j<2;j++)if(states&(1<<j))ns|=T[j][p>>j&1];states=ns;}return states===target;});
 if(works!==Boolean(R&(1<<x)))throw Error("reachability");reachChecks++;
 if(!(R&(1<<x))&&T[x].some(m=>!(m&8)))greedyTraps++;
 }models++;
}
const result={repair:{cases,checks,impossible,feasible,greedyWorse,greedyCost,optCost},reachability:{models,reachChecks,greedyTraps},totalChecks:checks+reachChecks};
console.log(JSON.stringify(result,null,2));
