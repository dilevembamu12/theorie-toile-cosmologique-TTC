// R09.A smoke fixture only: set-based line metrics and budget packing.
const pop=n=>{let k=0;while(n){k+=n&1;n>>>=1;}return k;};
function metrics(g,r){const tp=pop(g&r),ng=pop(g),nr=pop(r);return {precision:nr?tp/nr:0,recall:ng?tp/ng:0,f1:ng+nr?2*tp/(ng+nr):0};}
let checks=0,sets=0;
for(let g=1;g<64;g++)for(let r=0;r<64;r++){const m=metrics(g,r);const p=m.precision,q=m.recall;const expected=p+q?2*p*q/(p+q):0;if(Math.abs(expected-m.f1)>1e-12||m.f1<0||m.f1>1||(m.f1===1)!==(g===r))throw Error("metric");checks++;sets++;}
function pack(order,costs,b){let used=0,out=[];for(const i of order){if(!out.includes(i)&&used+costs[i]<=b){out.push(i);used+=costs[i];}}return {out,used};}
let packing=0;for(let a=1;a<=4;a++)for(let b=1;b<=4;b++)for(let c=1;c<=4;c++)for(let cap=0;cap<=12;cap++){const costs=[a,b,c];for(const order of [[0,1,2],[2,1,0],[1,0,2],[0,0,1,2]]){const r=pack(order,costs,cap);if(r.used>cap||r.used!==r.out.reduce((s,i)=>s+costs[i],0)||new Set(r.out).size!==r.out.length)throw Error("budget");packing++;checks++;}}
const result={sets,packing,checks};
console.log(JSON.stringify(result,null,2));
