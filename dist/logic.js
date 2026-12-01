/* AI-assisted implementation: Codex. All results are computed from the pinned dataset. */
export const STATES=['D','N','?'];
export const stateText={D:'Direct reference found',N:'No direct reference detected','?':'Resolution incomplete'};
export function shortPath(p){return p.replace(/^apps\/backend\//,'').replace(/^apps\//,'').replace('/src/','/');}
export function pct(x){return x==null?'N/A':`${(100*x).toFixed(1)}%`;}
export class EvidenceModel{
 constructor(data){this.data=data;this.files=data.files;this.commits=data.commits;this.byPath=new Map(data.files.map(f=>[f.path,f]));this.bySha=new Map(data.commits.map((c,i)=>[c.sha,i]));this.hist=data.files.map(f=>new Set(f.commits));this.neighbors=data.files.map(()=>[]);for(const p of data.pairs){this.neighbors[p[0]].push(p);this.neighbors[p[1]].push(p);}this.pairMap=new Map(data.pairs.map(p=>[`${p[0]}:${p[1]}`,p]));this.filter({size:30,support:3,from:'2022-03-06',to:'2026-10-27',excluded:new Set()});}
 filter(f){this.settings={...f,excluded:new Set(f.excluded||[])};this.active=new Set();this.commits.forEach((c,i)=>{if(c.size<Number(f.size)&&c.time.slice(0,10)>=f.from&&c.time.slice(0,10)<=f.to&&!this.settings.excluded.has(c.sha))this.active.add(i);});this.activeCounts=this.files.map(file=>file.commits.filter(i=>this.active.has(i)).length);this.overviewCache=null;}
 pair(a,b){return this.pairMap.get(`${Math.min(a,b)}:${Math.max(a,b)}`);}
 shared(a,b,activeOnly=false){const aa=this.files[a].commits,bb=this.hist[b];return aa.filter(i=>bb.has(i)&&(!activeOnly||this.active.has(i)));}
 metrics(a,b){const p=this.pair(a,b),shared=this.shared(a,b),kept=shared.filter(i=>this.active.has(i));const n=this.activeCounts[a],nb=this.activeCounts[b],baseN=this.files[a].commits.length,baseNb=this.files[b].commits.length;return{a,b,state:p[2],directions:a===p[0]?[p[3],p[4]]:[p[4],p[3]],shared,kept,sharedN:kept.length,n,nb,baseShared:shared.length,baseN,baseNb,rate:n?kept.length/n:null,baseline:baseN?shared.length/baseN:null,jaccard:n+nb-kept.length?kept.length/(n+nb-kept.length):null};}
 candidates(a,{state='all',includeDirect=true}={}){return this.neighbors[a].map(p=>this.metrics(a,p[0]===a?p[1]:p[0])).filter(m=>(m.sharedN>=this.settings.support||(includeDirect&&m.state==='D'))&&(state==='all'||m.state===state)).sort((a,b)=>b.sharedN-a.sharedN||(a.state==='N'?-1:1)-(b.state==='N'?-1:1)||a.b-b.b);}
 overview(){if(this.overviewCache)return this.overviewCache;const rows=this.files.map(f=>({file:f,D:0,N:0,'?':0,n:this.activeCounts[f.id],baseN:f.commits.length}));for(const p of this.data.pairs){if(this.shared(p[0],p[1],true).length>=this.settings.support){rows[p[0]][p[2]]++;rows[p[1]][p[2]]++;}}return this.overviewCache=rows.sort((a,b)=>b.N-a.N||b.D-a.D||b.n-a.n||a.file.id-b.file.id);}
 events(a,b){return this.files[a].commits.map(i=>({i,...this.commits[i],shared:this.hist[b].has(i),active:this.active.has(i)}));}
 composition(a,b){const e=this.events(a,b);return{sharedKept:e.filter(x=>x.shared&&x.active).length,sharedExcluded:e.filter(x=>x.shared&&!x.active).length,onlyKept:e.filter(x=>!x.shared&&x.active).length,onlyExcluded:e.filter(x=>!x.shared&&!x.active).length};}
 references(a,b){return this.data.refs.filter(r=>(r.a===a&&r.b===b)||(r.a===b&&r.b===a));}
}
