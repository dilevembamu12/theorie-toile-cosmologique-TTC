// R08.B: projected Euler for residuals, exact frozen-rate angular substep.
const rows=[];let checks=0;
for(const k of [0,.25,1,4,16])for(const x0 of [0,.25,1])for(const c0 of [0,.25,1])for(const p0 of [0,.1,1,Math.PI-1e-6,Math.PI]){
 let x=x0,c=c0,p=p0;const h=.005,N=4000;
 const antipode=p0===Math.PI;let qhalf=antipode?0:Math.tan(p0/2);
 for(let n=0;n<N;n++){
 const q=1-Math.cos(p),a=1+k*x*c;
 const nx=Math.max(0,x-h*(x+k*c*q)),nc=Math.max(0,c-h*(c+k*x*q));
 qhalf*=Math.exp(-h*a);const np=antipode?Math.PI:2*Math.atan(qhalf);
 if(nx<0||nx>x||nc<0||nc>c||np<0||np>p)throw Error("invariance");checks++;
 if(nx>x0*Math.exp(-(n+1)*h)+1e-12||nc>c0*Math.exp(-(n+1)*h)+1e-12)throw Error("residual bound");checks++;
 x=nx;c=nc;p=np;
 }
 if(antipode?p!==Math.PI:p>2*Math.atan(Math.tan(p0/2)*Math.exp(-N*h))+1e-12)throw Error("angle bound");checks++;
 rows.push({k,x0,c0,p0,x,c,p});
}
const result={trajectories:rows.length,steps:rows.length*4000,checks,antipodes:rows.filter(r=>r.p===Math.PI).length,nearAntipodeMax:Math.max(...rows.filter(r=>r.p0===Math.PI-1e-6).map(r=>r.p)),rows};
console.log(JSON.stringify(result,null,2));
