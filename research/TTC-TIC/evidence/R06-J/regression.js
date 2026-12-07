// R06.J: independent finite-horizon strategy-tree enumeration, weighted allocation, causal cuts.
let bellman=0,finite=0,adaptiveBetter=0;
const sets=[1,2,3,4,5,6,7]; // states 0,1 safe; 2 terminal
const succ=m=>[0,1,2].filter(x=>m&(1<<x));
for(const a of sets)for(const b of sets)for(const c of sets)for(const d of sets){
 const T=[[a,b],[c,d]],cost=(x,u,y)=>1+2*u+x+y;
 let V=[Infinity,Infinity,0];
 for(let n=1;n<=3;n++){
 const old=V;V=[0,1].map(x=>Math.min(...[0,1].map(u=>Math.max(...succ(T[x][u]).map(y=>cost(x,u,y)+old[y]))))).concat(0);
 // Enumerate all time-dependent state-feedback policies for n steps.
 for(let x=0;x<2;x++){
 let best=Infinity;
 function run(s,t,p){if(s===2)return 0;if(t===n)return Infinity;const u=p>>(2*t+s)&1;return Math.max(...succ(T[s][u]).map(y=>cost(s,u,y)+run(y,t+1,p)));}
 for(let p=0;p<(1<<(2*n));p++)best=Math.min(best,run(x,0,p));
 if(best!==V[x])throw Error("Bellman");bellman++;finite+=+Number.isFinite(best);
 let stationary=Infinity;for(let p=0;p<4;p++){let q=0;for(let t=0;t<n;t++)q|=p<<(2*t);stationary=Math.min(stationary,run(x,0,q));}
 adaptiveBetter+=+(best<stationary);
 }
 }
}
let allocation=0,naiveDifferent=0;
for(let mask=0;mask<8;mask++)for(let a=1;a<=4;a++)for(let b=1;b<=4;b++)for(let c=1;c<=4;c++){
 const w=[a,b,c],v=w.map((_,i)=>mask>>i&1),W=a+b+c,N=w.reduce((s,x,i)=>s+x*v[i],0);
 for(let i=0;i<=a;i++)for(let j=0;j<=b;j++)for(let k=0;k<=c;k++){
 const p=[i,j,k],q=w.map((x,l)=>x-p[l]),A=i+j+k,B=W-A;if(!A||!B)continue;
 const na=p.reduce((s,x,l)=>s+x*v[l],0),nb=q.reduce((s,x,l)=>s+x*v[l],0);
 if(na+nb!==N)throw Error("allocation");allocation++;
 naiveDifferent+=+((na*B+nb*A)*W!==2*N*A*B);
 }
}
let cuts=0,orders=0;
const pairs=[[0,1],[0,2],[0,3],[1,2],[1,3],[2,3]];
function perms(a){return a.length===0?[[]]:a.flatMap((x,i)=>perms(a.filter((_,j)=>i!==j)).map(p=>[x,...p]));}
for(let m=0;m<64;m++){
 const edges=pairs.filter((_,i)=>m>>i&1),prefix=new Set();
 for(const p of perms([0,1,2,3]))if(edges.every(([a,b])=>p.indexOf(a)<p.indexOf(b))){orders++;let s=0;prefix.add(s);for(const x of p){s|=1<<x;prefix.add(s);}}
 for(let s=0;s<16;s++){const ideal=edges.every(([a,b])=>!(s&(1<<b))||!!(s&(1<<a)));if(ideal!==prefix.has(s))throw Error("cut");cuts++;}
}
const result={bellman,finite,adaptiveBetter,allocation,naiveDifferent,cuts,orders,total:bellman+allocation+cuts};
console.log(JSON.stringify(result,null,2));
