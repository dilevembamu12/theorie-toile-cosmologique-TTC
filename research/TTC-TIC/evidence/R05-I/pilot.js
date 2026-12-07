// R05.I exact integer-grid intervention design; units normalized.
const rows=[];let checks=0,evals=0;
for(const d of [0,1,2,3,4,5,6])for(const k0 of [1,2,3])for(const umax of [0,1,2])for(const vmax of [0,1,2])for(const cu of [1,3]){
 const feasible=(u,v)=>d-u<=k0+v; // sin(delta_max)=1/2, delta_max=pi/6
 const opts=[];for(let u=0;u<=Math.min(d,umax);u++)for(let v=0;v<=vmax;v++){evals++;if(feasible(u,v))opts.push({u,v,cost:cu*u+2*v});}
 opts.sort((a,b)=>a.cost-b.cost||a.u-b.u||a.v-b.v);
 const best=opts[0]??null;
 const candidates=[];for(let u=0;u<=Math.min(d,umax);u++){const v=Math.max(0,d-u-k0);if(v<=vmax)candidates.push({u,v,cost:cu*u+2*v});}
 candidates.sort((a,b)=>a.cost-b.cost||a.u-b.u||a.v-b.v);
 const reduced=candidates[0]??null;
 if(JSON.stringify(best)!==JSON.stringify(reduced))throw Error("optimum");checks++;
 if(Boolean(best)!==(d<=k0+vmax+umax))throw Error("feasibility");checks++;
 const couplingOnly=d<=k0+vmax?2*Math.max(0,d-k0):null;
 const frequencyOnly=d<=k0+umax?cu*Math.max(0,d-k0):null;
 rows.push({d,k0,umax,vmax,cu,best,couplingOnly,frequencyOnly});
}
const summary={cases:rows.length,evals,checks,feasible:rows.filter(r=>r.best).length,blocked:rows.filter(r=>!r.best).length,couplingOnly:rows.filter(r=>r.couplingOnly!==null).length,frequencyOnly:rows.filter(r=>r.frequencyOnly!==null).length,strictCheaperThanCoupling:rows.filter(r=>r.best&&r.couplingOnly!==null&&r.best.cost<r.couplingOnly).length,strictCheaperThanFrequency:rows.filter(r=>r.best&&r.frequencyOnly!==null&&r.best.cost<r.frequencyOnly).length};
const result={summary,rows};
console.log(JSON.stringify(result,null,2));
