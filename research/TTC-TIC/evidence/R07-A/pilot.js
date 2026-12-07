// R07.A: controlled information-value fixture, exact enumeration.
// Two equally likely hidden states, binary signal with accuracy q/10.
// Reward 1 for correct action, 0 otherwise; abstention reward 0.
// Signal is useful only in declared cyclic tasks; acyclic signal independent.
const rows=[];let checks=0;
for(const cyclic of [false,true])for(const q of [5,6,7,8,9,10]){
 let sums={blind:0,signal:0,oracle:0,fullClassical:0},n=0;
 for(let truth=0;truth<2;truth++)for(let r=0;r<10;r++){
 const signal=r<(cyclic?q:5)?truth:1-truth;
 const policies={blind:0,signal:cyclic?signal:0,oracle:truth,fullClassical:cyclic?signal:0};
 for(const p in policies)sums[p]+=+(policies[p]===truth);n++;
 }
 if(sums.signal<sums.blind||sums.signal>sums.oracle||sums.signal!==sums.fullClassical)throw Error("comparison");checks++;
 rows.push({cyclic,q,n,sums});
}
const result={checks,rows};
console.log(JSON.stringify(result,null,2));
