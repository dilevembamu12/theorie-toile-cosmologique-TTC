// R04.G deterministic finite enumeration; Node.js, no dependencies.
const profiles=[];for(let a=0;a<=4;a++)for(let b=0;b<=4;b++)for(let c=0;c<=4;c++)profiles.push([a/4,b/4,c/4]);
const mean=x=>x.reduce((s,v)=>s+v,0)/x.length;
const rms=x=>Math.sqrt(mean(x.map(v=>v*v)));
const max=x=>Math.max(...x);
const unique=x=>mean(x); // original diagnostic identity list; copied first diagnostic ignored
const sign=x=>Math.abs(x)<1e-12?0:Math.sign(x);
const compare=(f,a,b)=>sign(f(a)-f(b));
const rows=[];let dominated=0,paretoFailures=0,dupReversals=0,dupChanges=0,balancedDisagree=0,robust=0,ambiguous=0;
for(let i=0;i<profiles.length;i++)for(let j=i+1;j<profiles.length;j++){
 const a=profiles[i],b=profiles[j];
 const order=compare(mean,a,b), duplicated=compare(x=>mean([x[0],...x]),a,b);
 const r=compare(rms,a,b),m=compare(max,a,b);
 const dom=a.every((v,k)=>v<=b[k])?-1:b.every((v,k)=>v<=a[k])?1:0;
 if(dom){dominated++;if(order!==dom||r!==dom||(m!==0&&m!==dom))paretoFailures++;}
 if(order*duplicated<0)dupReversals++;
 if(order!==duplicated)dupChanges++;
 if(order*m<0)balancedDisagree++;
 const d=a.map((v,k)=>v-b[k]);const lo=Math.min(...d),hi=Math.max(...d);
 if(lo>0||hi<0)robust++;else ambiguous++;
 rows.push({i,j,order,duplicated,rms:r,max:m,dom,lo,hi});
}
const result={profileCount:profiles.length,pairs:rows.length,dominated,paretoFailures,dupReversals,dupChanges,balancedDisagree,robust,ambiguous,profiles,rows};
if(paretoFailures)throw Error("Pareto");

console.log(JSON.stringify(result,null,2));
