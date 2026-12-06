// R04.J reconstructed checks for R04.B, and independent targeted regression checks.
// Not the original unarchived B script.
const counts={};function check(k,b){counts[k]=(counts[k]||0)+1;if(!b)throw Error(k);}
const D=[0,1,2],sets=Array.from({length:7},(_,i)=>D.filter((_,j)=>(i+1)&(1<<j))),dist=(x,S)=>Math.min(...S.map(y=>Math.abs(x-y)));
for(const S of sets)for(const x of D){check("B_zero",(dist(x,S)===0)===S.includes(x));for(const y of D)check("B_lipschitz",Math.abs(dist(x,S)-dist(y,S))<=Math.abs(x-y));for(const k of [1,2,5])check("B_units",dist(k*x,S.map(y=>k*y))===k*dist(x,S));}
const P=D.flatMap(x=>D.map(y=>[x,y])),le=(a,b)=>a.every((v,i)=>v<=b[i]);
for(const a of P)for(const b of P){check("B_antisymmetry",!(le(a,b)&&le(b,a))||a.every((v,i)=>v===b[i]));for(const c of P)check("B_transitivity",!(le(a,b)&&le(b,c))||le(a,c));}
// New regression: exact weight splitting under duplicate representation
for(const a of P)for(const w of [0,.25,.5,.75,1])check("G_split_weight",Math.abs(w*a[0]+(1-w)*a[1]-(w/2*a[0]+w/2*a[0]+(1-w)*a[1]))<1e-12);
// New regression: closed-form delay vs direct timeline enumeration
for(let r=1;r<=10;r++)for(let d=0;d<=5;d++)for(let h=1;h<=5;h++){let t=r;while(!(t>=r+d||t%h===0))t++;check("F_detection",t===Math.min(r+d,h*Math.ceil(r/h)));}
// New regression: projected backtracking actually rejects an oversized step on interior quadratic
let x=.75,h=1,rejections=0;const f=x=>8*(x-.5)**2;let y;while(true){y=Math.max(0,Math.min(1,x-h*16*(x-.5)));if(f(y)<=f(x)-(y-x)**2/(2*h))break;h/=2;rejections++;}
check("I_backtracking_rejects",rejections>0&&f(y)<f(x));
const result={counts,total:Object.values(counts).reduce((a,b)=>a+b,0),backtracking:{rejections,h,x,y,initial:f(x),final:f(y)}};
console.log(JSON.stringify(result,null,2));
