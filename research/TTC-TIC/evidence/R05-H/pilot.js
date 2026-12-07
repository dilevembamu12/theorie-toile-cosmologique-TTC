// R05.H: signed Laplacian and nonlinear perturbation pilot.
const cases=[];
for(const n of [3,4,5])for(const a of [.1,.2,.25,.3,.5,1])for(const eps of [.001,.01]){
// path of n nodes, positive unit edges, closing negative edge -a.
// reference offsets chosen so equilibrium theta=0 has residual pi on closing edge.
const edges=Array.from({length:n-1},(_,i)=>[i,i+1,1]);edges.push([0,n-1,-a]);
const rhs=x=>{const y=Array(n).fill(0);for(const [i,j,w] of edges){const f=w*Math.sin(x[j]-x[i]);y[i]+=f;y[j]-=f;}return y;};
const q=x=>edges.reduce((s,[i,j,w])=>s+w*(x[j]-x[i])**2,0);
const v=Array.from({length:n},(_,i)=>i-(n-1)/2),initial=v.map(z=>eps*z);
const expected=(n-1)*(1-a*(n-1));if(Math.abs(q(v)-expected)>1e-12)throw Error("quadratic");
let x=[...initial];const norm=x=>Math.hypot(...x),h=.02;
for(let t=0;t<10000;t++){const f=rhs(x);x=x.map((z,i)=>z+h*f[i]);}
const ratio=norm(x)/norm(initial),regime=a<1/(n-1)?"stable":a>1/(n-1)?"unstable":"critical";
if(regime==="stable"&&ratio>=1||regime==="unstable"&&ratio<=1)throw Error("perturbation");
cases.push({n,a,eps,regime,ratio,quadratic:q(v),meanError:Math.abs(x.reduce((s,z)=>s+z,0))});
}
// two independent cycles sharing a node, each 5-cycle with winding one, zero frequencies.
const edges=[[0,1],[1,2],[2,3],[3,4],[4,0],[0,5],[5,6],[6,7],[7,8],[8,0]];
const theta=[0,1,2,3,4,1,2,3,4].map(x=>x*2*Math.PI/5);
const f=Array(9).fill(0);for(const [i,j] of edges){const s=Math.sin(theta[j]-theta[i]);f[i]+=s;f[j]-=s;}
const multi={maxResidual:Math.max(...f.map(Math.abs)),minWeight:Math.min(...edges.map(([i,j])=>Math.cos(theta[j]-theta[i]))),energy:edges.reduce((s,[i,j])=>s+1-Math.cos(theta[j]-theta[i]),0)};
if(multi.maxResidual>1e-12||multi.minWeight<=0)throw Error("multicycle");
const result={summary:{cases:cases.length,steps:cases.length*10000,regimes:["stable","critical","unstable"].map(regime=>{const r=cases.filter(x=>x.regime===regime);return {regime,n:r.length,minRatio:Math.min(...r.map(x=>x.ratio)),maxRatio:Math.max(...r.map(x=>x.ratio))};}),multi},cases};
console.log(JSON.stringify(result,null,2));
