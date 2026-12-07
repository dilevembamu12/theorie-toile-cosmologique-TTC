// R07.E: signed Horn closure, deletion, and unsupported cycles.
const rules=[[1,2],[2,1],[2,4],[4,8],[8,4],[3,8],[16,32],[32,16]];
const close=(base,rs)=>{let s=base;for(;;){let n=s;for(const [a,b] of rs)if((s&a)===a)n|=b;if(n===s)return s;s=n;}};
let cases=0,checks=0,retractions=0,stale=0,conflicts=0,unsupported=0;
for(let m=0;m<256;m++){
 const rs=rules.filter((_,i)=>m>>i&1);
 for(let b=0;b<64;b++){
 const c=close(b,rs);
 const models=Array.from({length:64},(_,s)=>s).filter(s=>(s&b)===b&&rs.every(([a,h])=>(s&a)!==a||(s&h)===h));
 const meet=models.reduce((s,x)=>s&x,63);
 if(c!==meet||close(c,rs)!==c)throw Error("least closure");checks++;cases++;
 conflicts+=+((c&3)===3);
 if(!(b&48)&&(c&48))throw Error("ungrounded disconnected cycle");checks++;
 // Compare deletion recomputation with simply removing the base bit from cached closure.
 for(let i=0;i<6;i++)if(b&(1<<i)){
 const reduced=b&~(1<<i),actual=close(reduced,rs);
 if((actual&c)!==actual)throw Error("monotonicity");checks++;retractions++;
 stale+=+((c&~(1<<i))!==actual);
 }
 if(!b&&c)unsupported++;
 }
}
const result={cases,checks,retractions,stale,conflicts,unsupported};
console.log(JSON.stringify(result,null,2));
