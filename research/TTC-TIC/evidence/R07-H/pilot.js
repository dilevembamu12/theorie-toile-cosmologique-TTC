// R07.H: distributed binary observations, joint decoding and resource coordination.
const X=[0,1,2,3];let cases=0,checks=0,synergy=0,jointGain=0,perfectJoint=0;
const score=(d,obs)=>{const bins=new Map();for(const x of X){const k=obs(x),a=bins.get(k)||[0,0];a[d>>x&1]++;bins.set(k,a);}return [...bins.values()].reduce((s,a)=>s+Math.max(...a),0);};
for(let d=0;d<16;d++)for(let a=0;a<16;a++)for(let b=0;b<16;b++){
 const A=x=>a>>x&1,B=x=>b>>x&1,base=score(d,()=>0),va=score(d,A),vb=score(d,B),vab=score(d,x=>2*A(x)+B(x));
 const brute=Math.max(...Array.from({length:16},(_,p)=>X.filter(x=>(p>>(2*A(x)+B(x))&1)===(d>>x&1)).length));
 if(vab!==brute||vab<Math.max(va,vb)||vab>4)throw Error("fusion");checks++;
 const separated=X.every(x=>X.every(y=>(d>>x&1)===(d>>y&1)||A(x)!==A(y)||B(x)!==B(y)));
 if(separated!==(vab===4))throw Error("identification");checks++;
 cases++;synergy+=+(va===base&&vb===base&&vab>base);jointGain+=+(vab>Math.max(va,vb));perfectJoint+=+(vab===4);
}
let stockCases=0,localBoth=0,violations=0,serialViolations=0,quotaViolations=0,quotaLoss=0,stockChecks=0;
for(let s=0;s<=12;s++)for(let a=0;a<=12;a++)for(let b=0;b<=12;b++){
 const local=(a<=s?a:0)+(b<=s?b:0);localBoth+=+(a<=s&&b<=s);violations+=+(local>s);
 const first=a<=s?a:0,serial=first+(b<=s-first?b:0);
 const q=Math.floor(s/2),quota=(a<=q?a:0)+(b<=s-q?b:0);
 const opt=Math.max(0,a<=s?a:0,b<=s?b:0,a+b<=s?a+b:0);
 if(serial>s||quota>s||serial>opt||quota>opt)throw Error("guard");stockChecks++;
 serialViolations+=+(serial>s);quotaViolations+=+(quota>s);quotaLoss+=+(quota<opt);stockCases++;
}
const result={information:{cases,checks,synergy,jointGain,perfectJoint},coordination:{stockCases,localBoth,violations,serialViolations,quotaViolations,quotaLoss,stockChecks},totalChecks:checks+stockChecks};
console.log(JSON.stringify(result,null,2));
