// R05.J complementary numerical and robust-control regression.
const convergence=[];
function integrate(f,x0,h,T,method){let x=x0;for(let i=0;i<Math.round(T/h);i++){let a=f(x);if(method==="Euler")x+=h*a;else{let b=f(x+h*a/2),c=f(x+h*b/2),d=f(x+h*c);x+=h*(a+2*b+2*c+d)/6;}}return x;}
for(const c of [{d:.5,K:1},{d:1,K:.5},{d:2,K:.25}]){
 const f=x=>c.d-2*c.K*Math.sin(x),ref=integrate(f,-.5,.000625,10,"RK4");
 const errors=[.04,.02,.01,.005].map(h=>({h,error:Math.abs(integrate(f,-.5,h,10,"RK4")-ref)}));
 convergence.push({family:"G",...c,ref,errors});
}
// H: invariant antisymmetric subspace of three-node path with negative closing edge.
for(const a of [.2,.5,.8]){
 const f=x=>-Math.sin(x)+a*Math.sin(2*x),ref=integrate(f,.1,.000625,5,"RK4");
 const errors=[.04,.02,.01,.005].map(h=>({h,error:Math.abs(integrate(f,.1,h,5,"Euler")-ref)}));
 convergence.push({family:"H",a,ref,errors});
}
let robustChecks=0,robustPass=0,nominalPass=0,nominalNotRobust=0;
for(let lo=0;lo<=4;lo++)for(let hi=lo;hi<=6;hi++)for(let kl=1;kl<=3;kl++)for(let kh=kl;kh<=4;kh++)for(let u=0;u<=lo;u++)for(let v=0;v<=2;v++){
 const pred=hi-u<=kl+v;let brute=true;
 for(let d=lo;d<=hi;d++)for(let k=kl;k<=kh;k++)brute=brute&&d-u<=k+v;
 if(pred!==brute)throw Error("robust");
 robustChecks++;robustPass+=+pred;
 const nominal=(lo+hi)/2-u<=(kl+kh)/2+v;nominalPass+=+nominal;nominalNotRobust+=+(nominal&&!pred);
}
let forcedChecks=0,maxExcess=-Infinity;
// exact forced scalar relative mode, piecewise constant forcing bounded eta
for(const lambda of [.1,.5,1,2])for(const eta of [.01,.1,.5])for(const x0 of [-1,0,1]){
 let x=x0;const h=.1;
 for(let i=1;i<=200;i++){const p=(i%7<3?1:-1)*eta,e=Math.exp(-lambda*h);x=e*x+p/lambda*(1-e);
 const bound=Math.abs(x0)*Math.exp(-lambda*i*h)+eta/lambda*(1-Math.exp(-lambda*i*h));
 const excess=Math.abs(x)-bound;maxExcess=Math.max(maxExcess,excess);if(excess>1e-12)throw Error("forced bound");forcedChecks++;}
}
const result={convergence,robust:{checks:robustChecks,robustPass,nominalPass,nominalNotRobust},forced:{checks:forcedChecks,maxExcess}};
console.log(JSON.stringify(result,null,2));
