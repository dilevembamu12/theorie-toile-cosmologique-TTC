// R05.F: reduced amplitude-phase model, deterministic Node.js.
const E=(a,d,k)=>.5*(a-1)**2+k*a*a*(1-Math.cos(d));
const grad=(a,d,k)=>[a-1+2*k*a*(1-Math.cos(d)),k*a*a*Math.sin(d)];
const rows=[];let checks=0,backtracks=0,maxDerivativeError=0;
for(const k of [0,.25,1,4])for(const a0 of [0,.1,1,2])for(const d0 of [0,Math.PI/6,Math.PI/2,Math.PI-.01,Math.PI]){
 let a=a0,d=d0;const initial=E(a,d,k);
 for(let i=0;i<400;i++){
  const [ga,gd]=grad(a,d,k),e=E(a,d,k),eps=1e-6;
  const err=Math.max(Math.abs(ga-(E(a+eps,d,k)-E(a-eps,d,k))/(2*eps)),Math.abs(gd-(E(a,d+eps,k)-E(a,d-eps,k))/(2*eps)));
  maxDerivativeError=Math.max(maxDerivativeError,err);if(err>1e-7)throw Error("gradient");checks++;
  let h=1,aa,dd;while(true){aa=a-h*ga;dd=d-h*gd;if(aa>=0&&E(aa,dd,k)<=e-.5*h*(ga*ga+gd*gd)+1e-13)break;h/=2;backtracks++;if(h<1e-14)throw Error("step");}
  if(E(aa,dd,k)>e+1e-12)throw Error("energy");checks++;a=aa;d=dd;
 }
 rows.push({k,a0,d0,initial,final:E(a,d,k),a,d,gradientNorm:Math.hypot(...grad(a,d,k))});
}
const summary={trajectories:rows.length,steps:rows.length*400,checks,backtracks,maxDerivativeError,byK:[0,.25,1,4].map(k=>{const a=rows.filter(r=>r.k===k);return {k,cases:a.length,aligned:a.filter(r=>Math.abs(Math.sin(r.d/2))<1e-4).length,meanFinal:a.reduce((s,r)=>s+r.final,0)/a.length,antipodal:a.filter(r=>r.d0===Math.PI).map(r=>({a0:r.a0,a:r.a,d:r.d,final:r.final}))};})};
const result={summary,rows};
console.log(JSON.stringify(result,null,2));
