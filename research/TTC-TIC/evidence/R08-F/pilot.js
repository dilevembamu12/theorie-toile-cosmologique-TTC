// R08.F: graph consensus + phase alignment, joint command budget.
const h=.02,N=200,B0=2,M=3,n=5;
const clip=x=>Math.max(0,Math.min(1,x));
function run(seed,top,k,g,anchor){
 let s=(seed^0x9e3779b9)>>>0;const rnd=()=>{s^=s<<13;s^=s>>>17;s^=s<<5;return(s>>>0)/4294967296;};
 let z=Array.from({length:n},()=>[rnd(),(2*rnd()-1)*1.2,rnd()]);
 const edges=[];for(let i=0;i<n;i++)for(let j=i+1;j<n;j++)if(top==="complete"||j===i+1||top==="ring"&&i===0&&j===n-1)edges.push([i,j]);
 let B=B0,U=0,R=0,P=0,C=0,checks=0;
 for(let t=0;t<N;t++){
 const v=z.map(([x,p,c])=>[-anchor*x,-anchor*Math.sin(p),-anchor*c]);
 const edgev=Array.from({length:n},()=>[0,0,0]);
 for(const [i,j] of edges){const [x,p,c]=z[i],[y,q,d]=z[j],dp=p-q,dx=x-y,dc=c-d;
 const w=[g*dx*(1+k*(1-Math.cos(dp))),g*(1+k*(dx*dx+dc*dc)/2)*Math.sin(dp),g*dc*(1+k*(1-Math.cos(dp)))];
 for(let a=0;a<3;a++){edgev[i][a]-=w[a];edgev[j][a]+=w[a];}}
 for(let a=0;a<3;a++)if(Math.abs(edgev.reduce((s,v)=>s+v[a],0))>1e-10)throw Error("antisymmetry");checks++;
 for(let i=0;i<n;i++)for(let a=0;a<3;a++)v[i][a]+=edgev[i][a];
 const norm=Math.hypot(...v.flat()),scale=norm?Math.min(1,M/norm,Math.sqrt(B/h)/norm):1;
 const cost=h*norm*norm*scale*scale;B=Math.max(0,B-cost);U+=cost;
 z=z.map((v0,i)=>v0.map((a,j)=>{const y=a+h*scale*v[i][j];return j===1?y:clip(y);}));
 if(U>B0+1e-10||Math.abs(U+B-B0)>1e-10||norm*scale>M+1e-10||z.some(([x,p,c])=>x<0||x>1||c<0||c>1||Math.abs(p)>1.2+1e-10))throw Error("domain/budget");checks++;
 R+=h*z.reduce((s,[x,p,c])=>s+x*x+c*c,0)/n;P+=h*z.reduce((s,[x,p])=>s+1-Math.cos(p),0)/n;
 C+=h*edges.reduce((s,[i,j])=>s+(z[i][0]-z[j][0])**2+(z[i][2]-z[j][2])**2+1-Math.cos(z[i][1]-z[j][1]),0)/edges.length;
 }
 return {R,P,C,J:R+P+C,U,checks};
}
const rows=[];for(const top of ["path","ring","complete"])for(const g of [0,.5,1])for(const k of [0,1,4]){if(g===0&&k!==0)continue;const r=Array.from({length:48},(_,i)=>run(3001+7919*i,top,k,g,1));rows.push({top,g,k,...Object.fromEntries(["R","P","C","J","U","checks"].map(a=>[a,r.reduce((s,x)=>s+x[a],0)/(a==="checks"?1:r.length)]))});}
const result={rows,trajectories:rows.length*48,checks:rows.reduce((s,r)=>s+r.checks,0)};
console.log(JSON.stringify(result,null,2));
