// R05.D deterministic integer phase increments in ticks, 360 ticks per turn.
const N=360,wrap=x=>((x%N)+N)%N,principal=x=>wrap(x+180)-180;
const rows=[];let checks=0;
for(const w of [-240,-180,-120,-60,0,60,120,180,240])for(const h of [1,2,3])for(const e0 of [-10,0,10])for(const e1 of [-10,0,10]){
 const real=w*h,obs=wrap(real+e1-e0),est=principal(obs),bound=Math.abs(real)+20<180;
 const candidates=[];for(let k=-3;k<=3;k++){const v=est+360*k;if(v>=-240*h-20&&v<=240*h+20)candidates.push(v);}
 const trueNoisy=real+e1-e0;
 if(!candidates.includes(trueNoisy))throw Error("coverage");checks++;
 if(bound){if(est!==trueNoisy||Math.abs(est-real)>20)throw Error("unwrap");checks++;}
 rows.push({w,h,e0,e1,real,obs,est,bound,correctBranch:est===trueNoisy,candidates});
}
const forecasts=[];for(const start of [0,30,90,150,210,330])for(const speed of [30,60,90])for(const uncertainty of [0,10,30])for(let t=0;t<=12;t++){
 const center=start+speed*t,radius=uncertainty*t,possible=[];
 for(let x=center-radius;x<=center+radius;x++)possible.push(wrap(x));
 const valid=x=>x>=90&&x<=150;
 const robust=possible.every(valid),nominal=valid(wrap(center)),mixed=possible.some(valid)&&!robust;
 if(robust&&!nominal)throw Error("center");checks++;
 forecasts.push({start,speed,uncertainty,t,robust,nominal,mixed,nominalUnsafe:nominal&&!robust});
}
const summary={unwrapCases:rows.length,certified:rows.filter(r=>r.bound).length,certifiedErrors:rows.filter(r=>r.bound&&!r.correctBranch).length,branchErrors:rows.filter(r=>!r.correctBranch).length,ambiguousCandidates:rows.filter(r=>r.candidates.length>1).length,forecastCases:forecasts.length,nominalAllow:forecasts.filter(r=>r.nominal).length,robustAllow:forecasts.filter(r=>r.robust).length,nominalUnsafe:forecasts.filter(r=>r.nominalUnsafe).length,mixed:forecasts.filter(r=>r.mixed).length,checks};
const result={summary,rows,forecasts};
console.log(JSON.stringify(result,null,2));
