// R08.A: reciprocal gradient fixture, normalized variables x,c in [0,1], phase on S1.
const E=([x,p,c],k)=>.5*x*x+.5*c*c+(1+k*x*c)*(1-Math.cos(p));
const g=([x,p,c],k)=>[x+k*c*(1-Math.cos(p)),(1+k*x*c)*Math.sin(p),c+k*x*(1-Math.cos(p))];
const step=(z,k,h)=>{const v=g(z,k);return z.map((a,i)=>i===1?a-h*v[i]:Math.max(0,Math.min(1,a-h*v[i])));};
const rows=[];let checks=0,maxGradError=0;
for(const k of [0,.25,1,4])for(const x of [.25,.5,1])for(const c of [.25,.5,1])for(const p of [.2,1,2,3]){
 let z=[x,p,c],initial=E(z,k),sumPhase=0,sumResidual=0;
 for(let t=0;t<400;t++){
 const v=g(z,k);for(let i=0;i<3;i++){const a=z.slice(),b=z.slice();a[i]+=1e-6;b[i]-=1e-6;const err=Math.abs((E(a,k)-E(b,k))/2e-6-v[i]);maxGradError=Math.max(maxGradError,err);if(err>1e-7)throw Error("gradient");checks++;}
 const y=step(z,k,.025);if(E(y,k)>E(z,k)+1e-12||y[0]<0||y[0]>1||y[2]<0||y[2]>1)throw Error("descent/domain");checks++;
 z=y;sumPhase+=.025*(1-Math.cos(z[1]));sumResidual+=.025*(z[0]*z[0]+z[2]*z[2]);
 }
 rows.push({k,x,c,p,initial,final:E(z,k),z,sumPhase,sumResidual});
}
const means=[0,.25,1,4].map(k=>{const r=rows.filter(x=>x.k===k);return {k,n:r.length,...Object.fromEntries(["final","sumPhase","sumResidual"].map(a=>[a,r.reduce((s,x)=>s+x[a],0)/r.length]))};});
const result={checks,maxGradError,trajectories:rows.length,means,rows};
console.log(JSON.stringify(result,null,2));
