// R07.C active deterministic sensing, four equally likely states.
const X=[0,1,2,3],pop=m=>X.filter(x=>m&(1<<x)).length;
let cases=0,checks=0,greedyLoss=0,complementarity=0,exactBetter=0,adaptiveBetter=0;
for(let target=0;target<16;target++)for(let a=0;a<16;a++)for(let b=0;b<16;b++)for(let c=0;c<16;c++){
 const sensors=[a,b,c],value=m=>Math.max(pop(m&target),pop(m&(~target&15)));
 const split=(m,s)=>[m&s,m&(~s&15)].filter(Boolean);
 const fixed=ids=>{let cells=[15];for(const i of ids)cells=cells.flatMap(m=>split(m,sensors[i]));return cells.reduce((s,m)=>s+value(m),0);};
 const base=value(15),single=sensors.map((_,i)=>fixed([i])),pairs=[[0,1],[0,2],[1,2]],best=Math.max(...pairs.map(fixed));
 const first=single.indexOf(Math.max(...single)),greedy=Math.max(...[0,1,2].filter(i=>i!==first).map(i=>fixed([first,i])));
 const adapt=Math.max(...sensors.map((s,i)=>split(15,s).reduce((v,m)=>v+Math.max(...sensors.map((t,j)=>i===j?value(m):split(m,t).reduce((z,n)=>z+value(n),0))),0)));
 if(base>greedy||greedy>best||best>adapt||adapt>4)throw Error("bounds");checks++;
 const sufficient=ids=>X.every(x=>X.every(y=>((target>>x&1)===(target>>y&1))||ids.some(i=>(sensors[i]>>x&1)!==(sensors[i]>>y&1))));
 if(pairs.some(ids=>sufficient(ids)!==(fixed(ids)===4)))throw Error("identification");checks++;
 cases++;greedyLoss+=+(greedy<best);complementarity+=+(single.every(v=>v===base)&&best>base);exactBetter+=+(best>Math.max(...single));adaptiveBetter+=+(adapt>best);
}
const result={cases,checks,greedyLoss,complementarity,exactBetter,adaptiveBetter};
console.log(JSON.stringify(result,null,2));
