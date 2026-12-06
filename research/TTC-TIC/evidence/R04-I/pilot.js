// R04.I deterministic projected-gradient pilot, Node.js
const rows=[];
for(const a of [1,4,16])for(const b of [1,4,16])for(const gx of [-2,0,2])for(const gy of [-2,0,2]){
 const f=x=>.5*(a*(x[0]-gx)**2+b*(x[1]-gy)**2);
 const grad=x=>[a*(x[0]-gx),b*(x[1]-gy)];
 // feasible triangle x>=0,y>=0,x+y<=1; exact Euclidean projection
 const proj=v=>{const p=v.map(x=>Math.max(0,x));if(p[0]+p[1]<=1)return p;const z=Math.max(0,Math.min(1,(v[0]-v[1]+1)/2));return [z,1-z];};
 const feasible=x=>x[0]>=-1e-10&&x[1]>=-1e-10&&x[0]+x[1]<=1+1e-10;
 const candidates=[[0,0],[1,0],[0,1],[Math.max(0,Math.min(1,gx)),0],[0,Math.max(0,Math.min(1,gy))]];
 const z=Math.max(0,Math.min(1,(a*gx+b*(1-gy))/(a+b)));candidates.push([z,1-z]);
 if(feasible([gx,gy]))candidates.push([gx,gy]);
 const opt=Math.min(...candidates.map(f));
 for(const method of ["unconstrained","projected","backtracking","coordinate"]){
 let x=[.25,.25],violations=0,increases=0,evals=0;const trace=[{x:[...x],loss:f(x)}];
 for(let t=0;t<40;t++){
 const g=grad(x);let y;
 if(method==="coordinate"){
 const i=t%2,j=1-i;y=[...x];y[i]=Math.max(0,Math.min(1-x[j],i===0?gx:gy));
 }else{
 let h=method==="backtracking"?1:1/Math.max(a,b);
 do{const v=x.map((q,i)=>q-h*g[i]);y=method==="unconstrained"?v:proj(v);evals++;
 if(method!=="backtracking"||f(y)<=f(x)-.5/h*y.reduce((s,v,i)=>s+(v-x[i])**2,0)+1e-12)break;h/=2;
 }while(h>1e-12);
 }
 if(!feasible(y))violations++;if(f(y)>f(x)+1e-10)increases++;
 x=y;trace.push({x:[...x],loss:f(x)});
 }
 if(method!=="unconstrained"&&(violations||increases||f(x)<opt-1e-9))throw Error("constraint or objective");
 rows.push({a,b,gx,gy,method,opt,final:f(x),gap:f(x)-opt,violations,increases,evals,trace});
 }
}
const summary=["unconstrained","projected","backtracking","coordinate"].map(method=>{const r=rows.filter(x=>x.method===method);return {method,cases:r.length,unsafeTrajectories:r.filter(x=>x.violations).length,unsafeSteps:r.reduce((s,x)=>s+x.violations,0),increases:r.reduce((s,x)=>s+x.increases,0),meanGap:r.reduce((s,x)=>s+x.gap,0)/r.length,optimal:r.filter(x=>!x.violations&&Math.abs(x.gap)<1e-8).length,meanTrials:r.reduce((s,x)=>s+x.evals,0)/r.length};});
const result={summary,rows};
console.log(JSON.stringify(result,null,2));
