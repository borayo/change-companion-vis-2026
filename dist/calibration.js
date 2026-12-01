/* AI-assisted (Claude). Time-split calibration of the co-change rate.
 * Question: when the past shared/A rate of a pair is p, how often does B change with A in LATER commits?
 * Everything is computed in the browser from the pinned dataset; no new data is extracted.
 * Train = commits before the split quantile, test = the rest. A->B pairs are directional, as in the candidate list. */
import{wilson95}from'./candidate-policy.js';
const cache=new WeakMap();
export const CALIBRATION_BINS=5;

// Pool-adjacent-violators: monotone (isotonic) fit of observed future rate against past rate, weighted by test commits.
export function isotonic(points){
 const sorted=[...points].sort((p,q)=>p.x-q.x),blocks=[];
 for(const p of sorted){
  blocks.push({w:p.w,sy:p.y*p.w,sx:p.x*p.w});
  while(blocks.length>1){const b=blocks[blocks.length-1],a=blocks[blocks.length-2];if(a.sy/a.w<=b.sy/b.w)break;blocks.splice(blocks.length-2,2,{w:a.w+b.w,sy:a.sy+b.sy,sx:a.sx+b.sx});}
 }
 return blocks.map(b=>({x:b.sx/b.w,y:b.sy/b.w,w:b.w}));
}
export function interpolate(anchors,x){
 if(!anchors.length)return null;if(x<=anchors[0].x)return anchors[0].y;
 for(let i=1;i<anchors.length;i++){const p=anchors[i-1],q=anchors[i];if(x<=q.x)return q.x===p.x?q.y:p.y+(q.y-p.y)*(x-p.x)/(q.x-p.x);}
 return anchors[anchors.length-1].y;
}
export function calibrate(model,{size=30,split=.6,minShared=3,minTrainA=5,minTestA=3}={}){
 const key=`${size}|${split}`;let byKey=cache.get(model);if(!byKey){byKey=new Map();cache.set(model,byKey);}if(byKey.has(key))return byKey.get(key);
 const commits=model.commits,N=model.files.length,ok=i=>commits[i].size>0&&commits[i].size<size;
 const order=[];commits.forEach((c,i)=>{if(ok(i))order.push(i);});order.sort((x,y)=>commits[x].time<commits[y].time?-1:commits[x].time>commits[y].time?1:x-y);
 const cutoff=commits[order[Math.floor(order.length*split)]].time,train=new Set(),test=new Set();
 for(const i of order)(commits[i].time<cutoff?train:test).add(i);
 const trA=model.files.map(f=>f.commits.filter(i=>train.has(i))),teA=model.files.map(f=>new Set(f.commits.filter(i=>test.has(i))));
 const filesOf=new Map();trA.forEach((cs,fi)=>{for(const c of cs){if(!filesOf.has(c))filesOf.set(c,[]);filesOf.get(c).push(fi);}});
 const cooc=new Map();for(const fs of filesOf.values())for(const a of fs)for(const b of fs)if(a!==b){const k=a*N+b;cooc.set(k,(cooc.get(k)||0)+1);}
 const rows=[];
 for(const[k,s]of cooc){const a=Math.floor(k/N),b=k%N,nA=trA[a].length,tA=teA[a];if(s<minShared||nA<minTrainA||tA.size<minTestA)continue;let kt=0;for(const i of tA)if(teA[b].has(i))kt++;rows.push({a,b,pred:s/nA,shared:s,nA,kt,nt:tA.size});}
 const bins=Array.from({length:CALIBRATION_BINS},(_,i)=>({lo:i/CALIBRATION_BINS,hi:(i+1)/CALIBRATION_BINS,pairs:0,k:0,n:0}));
 for(const r of rows){const b=bins[Math.min(CALIBRATION_BINS-1,Math.floor(r.pred*CALIBRATION_BINS))];b.pairs++;b.k+=r.kt;b.n+=r.nt;}
 for(const b of bins){b.rate=b.n?b.k/b.n:null;b.ci=wilson95(b.k,b.n);}
 // Anchors come from the pooled bins (same numbers the reader sees), so sparse extremes cannot contradict the table.
 const sums=bins.map(()=>({sx:0,w:0}));for(const r of rows){const s=sums[Math.min(CALIBRATION_BINS-1,Math.floor(r.pred*CALIBRATION_BINS))];s.sx+=r.pred*r.nt;s.w+=r.nt;}
 const anchors=isotonic(bins.map((b,i)=>b.n?{x:sums[i].sx/sums[i].w,y:b.k/b.n,w:b.n}:null).filter(Boolean));
 const result={size,split,cutoff,trainCommits:train.size,testCommits:test.size,pairs:rows.length,bins,anchors,
  /* Expected later rate for a past/current rate p; null when the pair is outside the calibrated support. */
  expected:(p,n=Infinity,k=Infinity)=>p==null||n<minTrainA||k<minShared||!anchors.length?null:interpolate(anchors,p)};
 byKey.set(key,result);return result;
}
