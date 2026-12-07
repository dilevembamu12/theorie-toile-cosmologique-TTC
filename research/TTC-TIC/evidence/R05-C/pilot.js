// R05.C finite circular geometry, deterministic Node.js.
const N=12,D=Array.from({length:N},(_,i)=>i),mod=x=>((x%N)+N)%N,d=(a,b)=>Math.min(mod(a-b),mod(b-a)),rad=x=>x*2*Math.PI/N;
const counts={};function check(k,v){counts[k]=(counts[k]||0)+1;if(!v)throw Error(k);}
for(const a of D)for(const b of D){check("metric_pair",d(a,b)>=0&&d(a,b)===d(b,a)&&(d(a,b)===0)===(a===b));for(const c of D)check("triangle",d(a,c)<=d(a,b)+d(b,c));}
let undefinedMean=0,naiveWorse=0,naiveEqual=0,naiveBetter=0,gridNonunique=0;const rows=[];
for(const a of D)for(const b of D)for(const c of D){
 const p=[a,b,c],X=p.reduce((s,v)=>s+Math.cos(rad(v)),0)/3,Y=p.reduce((s,v)=>s+Math.sin(rad(v)),0)/3,R=Math.hypot(X,Y);
 const mean=R<1e-10?null:mod(Math.atan2(Y,X)*N/(2*Math.PI));
 const naive=(a+b+c)/3;
 const chord=t=>p.reduce((s,v)=>s+1-Math.cos(rad(v-t)),0)/3;
 const g=t=>p.reduce((s,v)=>s+d(v,t)**2,0)/3;
 const vals=D.map(g),minimum=Math.min(...vals),mins=D.filter(t=>Math.abs(vals[t]-minimum)<1e-10);
 if(mins.length>1)gridNonunique++;
 if(mean===null){undefinedMean++;check("zero_resultant",D.every(t=>Math.abs(chord(t)-1)<1e-10));}
 else{check("chord_optimum",Math.abs(chord(mean)-(1-R))<1e-10);const diff=chord(naive)-chord(mean);if(diff>1e-10)naiveWorse++;else if(diff< -1e-10)naiveBetter++;else naiveEqual++;
 for(const k of D){const q=p.map(v=>mod(v+k)),x=q.reduce((s,v)=>s+Math.cos(rad(v)),0)/3,y=q.reduce((s,v)=>s+Math.sin(rad(v)),0)/3;check("mean_rotation",d(mod(Math.atan2(y,x)*N/(2*Math.PI)),mod(mean+k))<1e-9);}}
 rows.push({p,R,mean,naive,gridMinimizers:mins,gridMinimum:minimum,chordNaive:chord(naive),chordMean:mean===null?null:chord(mean)});
}
const result={summary:{triples:rows.length,undefinedMean,definedMean:rows.length-undefinedMean,naiveWorse,naiveEqual,naiveBetter,gridNonunique,counts,total:Object.values(counts).reduce((a,b)=>a+b,0)},rows};

console.log(JSON.stringify(result,null,2));
