// R05.G deterministic two-oscillator synchronization pilot.
const rows=[];let checks=0,maxMeanError=0;
const wrap=x=>Math.atan2(Math.sin(x),Math.cos(x));
for(const dw of [0,.5,1,2])for(const K of [0,.25,.5,1,2])for(const b of [0,Math.PI/2,Math.PI])for(const init of [-2,-.5,0,.5,2]){
 let x=0,y=b+init;const x0=x,y0=y,h=.02,steps=15000;
 const rhs=(x,y)=>{const s=K*Math.sin(y-x-b);return [-dw/2+s,dw/2-s];};
 let previous=y-x,tail=0;
 for(let i=0;i<steps;i++){
  const a=rhs(x,y),c=rhs(x+h*a[0]/2,y+h*a[1]/2),d=rhs(x+h*c[0]/2,y+h*c[1]/2),e=rhs(x+h*d[0],y+h*d[1]);
  x+=h*(a[0]+2*c[0]+2*d[0]+e[0])/6;y+=h*(a[1]+2*c[1]+2*d[1]+e[1])/6;
  if(i===steps-5001)previous=y-x;
 }
 tail=(y-x-previous)/100;
 const meanError=Math.abs((x+y-x0-y0)/2);maxMeanError=Math.max(maxMeanError,meanError);
 if(meanError>1e-8)throw Error("mean");checks++;
 const regime=dw>2*K?"drift":dw===2*K?"critical":"strictLock";
 const residual=wrap(y-x-b),freqError=Math.abs(dw-2*K*Math.sin(residual));
 if(regime==="strictLock"&&freqError>1e-6)throw Error("strict lock");checks+=+(regime==="strictLock");
 const expectedDrift=Math.sqrt(Math.max(0,dw*dw-4*K*K));
 rows.push({dw,K,b,init,regime,residual,freqError,tail,expectedDrift,meanError,R:Math.abs(Math.cos((y-x)/2))});
}
const summary={trajectories:rows.length,steps:rows.length*15000,checks,maxMeanError,regimes:["strictLock","critical","drift"].map(regime=>{const r=rows.filter(x=>x.regime===regime);return {regime,n:r.length,frequencyMatched:r.filter(x=>x.freqError<1e-6).length,maxDriftError:Math.max(...r.map(x=>Math.abs(x.tail-x.expectedDrift))),meanR:r.reduce((s,x)=>s+x.R,0)/r.length};})};
const result={summary,rows};
console.log(JSON.stringify(result,null,2));
