// R06.H autonomous coupled potential, deterministic projected gradient.
const E=(x,t,k)=>.5*(x-1)**2+(1+k*x*x)*(1-Math.cos(t));
const grad=(x,t,k)=>[x-1+2*k*x*(1-Math.cos(t)),(1+k*x*x)*Math.sin(t)];
const rows=[];let checks=0,maxGradientError=0;
for(const k of [0,.25,1,4])for(const x0 of [1.25,1.5,2])for(const t0 of [0,Math.PI/6,Math.PI/2,Math.PI-.01,Math.PI])for(const policy of ["free","projected"]){
 let x=x0,t=t0,bad=false,reductions=0;
 for(let i=0;i<400;i++){
 const [gx,gt]=grad(x,t,k),e=E(x,t,k),eps=1e-6;
 const err=Math.max(Math.abs(gx-(E(x+eps,t,k)-E(x-eps,t,k))/(2*eps)),Math.abs(gt-(E(x,t+eps,k)-E(x,t-eps,k))/(2*eps)));
 maxGradientError=Math.max(maxGradientError,err);if(err>1e-7)throw Error("gradient");checks++;
 let h=.5,y,s;
 for(;;){y=x-h*gx;s=t-h*gt;if(policy==="projected")y=Math.max(1.25,Math.min(2,y));const norm=(y-x)**2+(s-t)**2;if(E(y,s,k)<=e-norm/(2*h)+1e-12)break;h/=2;reductions++;if(h<1e-12)throw Error("line search");}
 if(E(y,s,k)>e+1e-12)throw Error("dissipation");checks++;
 bad ||= y<1.25-1e-10||y>2+1e-10;
 if(policy==="projected"&&bad)throw Error("guard");if(policy==="projected")checks++;
 x=y;t=s;
 }
 rows.push({k,x0,t0,policy,x,t,E:E(x,t,k),bad,reductions,aligned:Math.abs(Math.sin(t/2))<1e-4});
}
const result={summary:{trajectories:rows.length,steps:rows.length*400,checks,maxGradientError,policies:["free","projected"].map(policy=>{const r=rows.filter(x=>x.policy===policy);return {policy,n:r.length,unsafe:r.filter(x=>x.bad).length,aligned:r.filter(x=>x.aligned).length,meanEnergy:r.reduce((s,x)=>s+x.E,0)/r.length,reductions:r.reduce((s,x)=>s+x.reductions,0)};})},rows};
console.log(JSON.stringify(result,null,2));
