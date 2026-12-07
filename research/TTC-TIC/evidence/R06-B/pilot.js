// R06.B: fixed-registry coverage and representation invariance.
const pop=x=>{let n=0;while(x){n+=x&1;x>>=1;}return n;};
const classify=(s,b)=>!b?"empty":(s&b)===b?"robust":!(s&b)?"incompatible":"mixed";
let transport=0,monotone=0,refinement=0;
const perm=[2,0,3,1],move=m=>perm.reduce((r,j,i)=>r|((m>>i&1)<<j),0);
for(let s=0;s<16;s++)for(let b=0;b<16;b++){
 if(classify(s,b)!==classify(move(s),move(b)))throw Error("transport");transport++;
 for(let t=0;t<16;t++)if((t&s)===t){
 if(b&&classify(s,b)==="incompatible"&&classify(t,b)!=="incompatible")throw Error("constraint");
 if(b&&classify(t,b)==="robust"&&classify(s,b)!=="robust")throw Error("constraint");monotone++;
 }
 for(let c=1;c<16;c++)if((c&b)===c){
 const k=classify(s,b);if((k==="robust"||k==="incompatible")&&classify(s,c)!==k)throw Error("refinement");refinement++;
 }
}
let cases=0,naiveImproves=0,naivePerfect=0,guardedImproves=0,checks=0;
for(let truth=0;truth<256;truth++)for(let kept=1;kept<256;kept++){
 const p=pop(truth),k=pop(kept),pass=pop(truth&kept),unknown=8-k;
 // all eight requirements fixed; removed evidence is unknown, not pass.
 const lower=pass/8,upper=(pass+unknown)/8,baseline=p/8;
 if(lower>baseline||upper<baseline||lower>upper)throw Error("coverage interval");checks++;
 cases++;naiveImproves+=+(pass*8>p*k);naivePerfect+=+(pass===k&&p<8);
 guardedImproves+=+(lower>baseline);
}
const result={transport,monotone,refinement,coverage:{cases,naiveImproves,naivePerfect,guardedImproves,checks},total:transport+monotone+refinement+checks};
console.log(JSON.stringify(result,null,2));
