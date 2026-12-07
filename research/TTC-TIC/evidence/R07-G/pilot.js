// R07.G: full-feedback binary online prediction; exhaustive stationary and switching targets.
const rows=[];let checks=0;
const N=12,eta=.5;
for(let mask=0;mask<(1<<N);mask++){
 const y=Array.from({length:N},(_,i)=>(mask>>i)&1);
 const losses=[0,0];let hedge=0,window=0,last=0,static0=0,switches=0;
 for(let t=0;t<N;t++){
 const w=losses.map(l=>Math.exp(-eta*l)),p=w[1]/(w[0]+w[1]);
 hedge+=y[t]?1-p:p;
 const recent=y.slice(Math.max(0,t-3),t),pred=recent.reduce((s,v)=>s+v,0)>recent.length/2?1:0;
 window+=+(pred!==y[t]);last+=+((t?y[t-1]:0)!==y[t]);static0+=+!!y[t];
 if(t&&y[t]!==y[t-1])switches++;
 for(let a=0;a<2;a++)losses[a]+=+(a!==y[t]);
 }
 const best=Math.min(...losses),regret=hedge-best,bound=Math.log(2)/eta+eta*N/8;
 if(regret>bound+1e-12)throw Error("Hedge bound");checks++;
 if(last!==switches+y[0])throw Error("switch accounting");checks++;
 rows.push({switches,hedge,window,last,static0,best,regret});
}
const groups=[0,1,2,3,4,5,6,7,8,9,10,11].map(s=>{const r=rows.filter(x=>x.switches===s);return {switches:s,n:r.length,...Object.fromEntries(["hedge","window","last","static0","best"].map(k=>[k,r.reduce((a,x)=>a+x[k],0)/r.length]))};});
let guardChecks=0,blocked=0;
for(let a=0;a<16;a++)for(let b=0;b<16;b++)for(let m=1;m<16;m++)for(let proposal=0;proposal<2;proposal++){
 const allowed=[a,b],accept=(allowed[proposal]&m)===m;
 const explicit=[0,1,2,3].filter(x=>m&(1<<x)).every(x=>allowed[proposal]&(1<<x));
 if(accept!==explicit)throw Error("guard");guardChecks++;blocked+=+!accept;
}
const result={sequences:rows.length,checks,guardChecks,blocked,total:checks+guardChecks,bound:Math.log(2)/eta+eta*N/8,maxRegret:Math.max(...rows.map(r=>r.regret)),groups};
console.log(JSON.stringify(result,null,2));
