// R05.A phase identifiability fixture. Node.js, no dependencies.
// Cycle of 12 ticks; observation channels deliberately lossy.
const N=12, states=Array.from({length:36},(_,t)=>({t,phase:t%N,cycle:Math.floor(t/N)}));
const channels={fullPhase:s=>String(s.phase),quadrant:s=>String(Math.floor(s.phase/3)),cosineSymmetry:s=>String(Math.min(s.phase,N-s.phase)),phaseAndCycle:s=>s.phase+":"+s.cycle,constant:s=>"same"};
const rows=[];
for(const [channel,observe] of Object.entries(channels)){
 for(const s of states){
  const candidates=states.filter(x=>observe(x)===observe(s));
  const phases=[...new Set(candidates.map(x=>x.phase))];
  const cycles=[...new Set(candidates.map(x=>x.cycle))];
  const admissible=p=>p>=3&&p<6;
  const decisions=[...new Set(phases.map(admissible))];
  rows.push({channel,t:s.t,phases,cycles,phaseIdentified:phases.length===1,cycleIdentified:cycles.length===1,gateIdentified:decisions.length===1,robustAllow:phases.every(admissible),actualAllow:admissible(s.phase)});
 }
}
const summary=Object.keys(channels).map(channel=>{const r=rows.filter(x=>x.channel===channel);return {channel,cases:r.length,phaseIdentified:r.filter(x=>x.phaseIdentified).length,cycleIdentified:r.filter(x=>x.cycleIdentified).length,gateIdentified:r.filter(x=>x.gateIdentified).length,unsafe:r.filter(x=>x.robustAllow&&!x.actualAllow).length,blockedValid:r.filter(x=>!x.robustAllow&&x.actualAllow).length};});
if(summary.some(x=>x.unsafe))throw Error("robust phase gate");
const result={summary,rows};
console.log(JSON.stringify(result,null,2));
