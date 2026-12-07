// R06.D exhaustive binary constraint networks: path and triangle.
const X=Array.from({length:8},(_,i)=>[i&1,(i>>1)&1,(i>>2)&1]);
const edges=[[0,1],[1,2],[2,0]];
function sat(masks,subset){return X.filter(x=>edges.every(([i,j],e)=>!(subset&(1<<e))||Boolean(masks[e]&(1<<(2*x[i]+x[j])))));}
function ac(masks,n){const d=[3,3,3];let changed=true;while(changed){changed=false;for(let e=0;e<n;e++){const [i,j]=edges[e];for(const [u,v,rev] of [[i,j,false],[j,i,true]])for(let a=0;a<2;a++)if(d[u]&(1<<a)){let supported=false;for(let b=0;b<2;b++)if((d[v]&(1<<b))&&(masks[e]&(1<<(rev?2*b+a:2*a+b))))supported=true;if(!supported){d[u]&=~(1<<a);changed=true;}}}}return d;}
const summary={path:{cases:0,sat:0,acReject:0},triangle:{cases:0,sat:0,acReject:0,missed:0,musSizes:[0,0,0,0],multiMUS:0},checks:0};
for(let a=1;a<16;a++)for(let b=1;b<16;b++)for(let c=1;c<16;c++){
 const m=[a,b,c];for(const n of (c===1?[2,3]:[3])){
 const s=n===2?summary.path:summary.triangle,full=(1<<n)-1,sol=sat(m,full),d=ac(m,n),reject=d.includes(0);s.cases++;s.sat+=+!!sol.length;s.acReject+=+reject;
 if(sol.some(x=>x.some((v,i)=>!(d[i]&(1<<v)))))throw Error("soundness");summary.checks++;
 if(n===2){if(reject!==!sol.length)throw Error("tree completeness");summary.checks++;if(sol.length)for(let i=0;i<3;i++){const proj=sol.reduce((v,x)=>v|(1<<x[i]),0);if(proj!==d[i])throw Error("projection");summary.checks++;}}
 else if(!sol.length){s.missed+=+!reject;const cores=[];for(let k=1;k<=full;k++)if(!sat(m,k).length&&edges.every((_,e)=>!(k&(1<<e))||sat(m,k&~(1<<e)).length))cores.push(k);
 let current=full;for(let e=0;e<3;e++)if(!sat(m,current&~(1<<e)).length)current&=~(1<<e);
 if(!cores.includes(current))throw Error("deletion core");summary.checks++;s.multiMUS+=+(cores.length>1);for(const k of cores)s.musSizes[k.toString(2).replace(/0/g,"").length]++;
 }
 }
}
const result=summary;
console.log(JSON.stringify(result,null,2));
