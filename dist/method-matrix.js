/* AI-assisted: Codex. Browser-only cohorts from the existing historical AST archive.
 * A commit can touch multiple rows. Names are identities, not rename tracking. */
export const DEFAULT_CANDIDATE_VIEW='matrix';
export function methodCohorts(model,a,data,b=null){
 const retained=model.files[a].commits.filter(i=>model.active.has(i)),allowed=new Set(retained),map=new Map(),unassigned=new Set(),recorded=new Set();
 for(const event of data?.events||[]){const i=model.bySha.get(event.sha);if(!allowed.has(i))continue;recorded.add(i);if(event.unmappedChangedLines||!event.methods.length)unassigned.add(i);for(const m of event.methods){if(!map.has(m.name))map.set(m.name,new Set());map.get(m.name).add(i);}}
 for(const i of retained)if(!recorded.has(i))unassigned.add(i);
 const methods=[...map].map(([name,set])=>({key:name,name,names:[name],indices:[...set]})).sort((a,b)=>b.indices.length-a.indices.length||a.name.localeCompare(b.name));
 const first=methods.slice(0,10);let extra=[];if(b!=null){extra=methods.slice(10).map(r=>{const k=r.indices.filter(i=>model.hist[b].has(i)).length;return{r,k,rate:k/r.indices.length};}).filter(x=>x.k>=3).sort((x,y)=>y.k-x.k||y.rate-x.rate).slice(0,6).map(x=>x.r);}
 const shown=[...first,...extra].sort((x,y)=>y.indices.length-x.indices.length||x.name.localeCompare(y.name)),shownSet=new Set(shown),rest=methods.filter(r=>!shownSet.has(r)),others={key:'__others',name:`Others (${rest.length})`,names:rest.flatMap(r=>r.names),indices:[...new Set(rest.flatMap(r=>r.indices))]};
 return{all:{key:'__all',name:'All changes',names:[],indices:retained},top:shown,rest,others,unassigned:{key:'__unassigned',name:'Unassigned / top-level',names:[],indices:[...unassigned]}};
}
export function methodCell(model,row,b){const shared=row.indices.filter(i=>model.hist[b].has(i)),only=row.indices.filter(i=>!model.hist[b].has(i));return{shared,only,n:row.indices.length,k:shared.length,rate:row.indices.length?shared.length/row.indices.length:null};}
