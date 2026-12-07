// R07.F: robust two-step planning with partial observations.
const X=[0,1,2,3],states=m=>X.filter(x=>m&(1<<x));
let cases=0,checks=0,robust=0,open=0,full=0,adaptiveGain=0,infoGap=0,greedyLoss=0,oneStep=0;
for(let a=0;a<4;a++)for(let b=0;b<4;b++)for(let c=0;c<4;c++)for(let d=0;d<4;d++)for(let obs=0;obs<16;obs++){
 const T=[[a,b],[c,d],[2,2],[3,3]],O=x=>(obs>>x)&1;
 const image=(B,u)=>states(B).reduce((s,x)=>s|(1<<T[x][u]),0);
 const branches=(B,u)=>{const m=image(B,u);return [m&obs,m&(15^obs)].filter(Boolean);};
 const win=(B,h)=>{if(B&8)return false;if(B===4)return true;if(!h)return false;return [0,1].some(u=>branches(B,u).every(m=>win(m,h-1)));};
 for(const B of [1,2,3]){
 const dp=win(B,2),ol=[0,1].some(u=>[0,1].some(v=>image(image(B,u),v)===4));
 const brute=[0,1].some(u=>[0,1,2,3].some(p=>states(B).every(x=>{const y=T[x][u];return y!==3&&T[y][(p>>O(y))&1]===2;})));
 const fi=states(B).every(x=>[0,1].some(u=>[0,1].some(v=>T[T[x][u]][v]===2)));
 if(dp!==brute|| (ol&&!dp)||(dp&&!fi))throw Error("planning");checks++;
 const safe=[0,1].filter(u=>!(image(B,u)&8));
 const immediate=u=>states(B).filter(x=>T[x][u]===2).length;
 const greedy=safe.sort((u,v)=>immediate(v)-immediate(u)||u-v)[0];
 const g=greedy!==undefined&&branches(B,greedy).every(m=>win(m,1));
 if(g&&!dp)throw Error("greedy");checks++;
 cases++;robust+=+dp;open+=+ol;full+=+fi;adaptiveGain+=+(dp&&!ol);infoGap+=+(fi&&!dp);greedyLoss+=+(dp&&!g);oneStep+=+(safe.length>0&&!dp);
 }
}
const result={cases,checks,robust,open,full,adaptiveGain,infoGap,greedyLoss,oneStep};
console.log(JSON.stringify(result,null,2));
