/* AI-assisted: Codex. Deterministic UI selection/grouping only; no metric changes. */
import{expectedCompanion,siblingPair}from'./landscape.js';
export function isExpected(model,a,b){return expectedCompanion(model.files[a].path,model.files[b].path)||siblingPair(model.files[a].path,model.files[b].path);}
export function chooseDefaultPartner(model,a){if(!model.activeCounts[a])return null;const rows=model.candidates(a),other=rows.filter(r=>!isExpected(model,a,r.b));return(other.find(r=>r.state==='N')||other.find(r=>r.state==='?')||rows[0])?.b??null;}
export function groupCandidates(model,a,rows,selectedB=null){return{pinned:rows.filter(r=>r.b===selectedB),main:rows.filter(r=>r.b!==selectedB&&!isExpected(model,a,r.b)),expected:rows.filter(r=>r.b!==selectedB&&isExpected(model,a,r.b))};}

// AI-assisted: descriptive binomial interval, not independence or significance evidence.
export function wilson95(k,n){if(!n)return null;const z=1.959963984540054,p=k/n,d=1+z*z/n,c=(p+z*z/(2*n))/d,h=z*Math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d;return[Math.max(0,c-h),Math.min(1,c+h)];}

// AI-assisted (Claude): most readable shared commit = fewest changed paths, ties -> latest.
export function bestCommit(model,indices){let best=null;for(const i of indices){const c=model.commits[i];if(best==null){best=i;continue;}const b=model.commits[best];if(c.size<b.size||(c.size===b.size&&c.time>b.time))best=i;}return best;}
export function representativeShared(model,m){return bestCommit(model,m.kept.length?m.kept:m.shared);}
