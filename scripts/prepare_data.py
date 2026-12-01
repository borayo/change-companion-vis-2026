"""Build browser data from pinned, independently extracted repository records. AI-assisted: Codex."""
import csv,json,pathlib,collections,hashlib,shutil,sys,datetime
ROOT=pathlib.Path(__file__).resolve().parents[1]
ORIGINAL=pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'dist/data/archive/dependency-enrichment'
OUT=ROOT/'dist/data';OUT.mkdir(parents=True,exist_ok=True)
def csvrows(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
# External original data folder or portable submission layout.
hist=ORIGINAL/'history_inputs';data=ORIGINAL/'data';snapshot=ORIGINAL/'snapshot'
coverage=csvrows(data/'file_coverage.csv');paths=sorted(x['file_path'] for x in coverage);idx={p:i for i,p in enumerate(paths)};cov={x['file_path']:x for x in coverage}
rawcommits=csvrows(hist/'commits.csv')
for x in rawcommits:x['timestamp']=datetime.datetime.fromisoformat(x['timestamp'].replace('Z','+00:00')).astimezone(datetime.timezone.utc).isoformat().replace('+00:00','Z')
rawcommits.sort(key=lambda x:x['timestamp'][:19]);commits=[];ci={}
for x in rawcommits:
 ci[x['commit_hash']]=len(commits);commits.append({'sha':x['commit_hash'],'time':x['timestamp'],'subject':x['message'],'size':int(x['changed_file_count']),'files':[]})
changes=csvrows(hist/'file_changes.csv');filecommits=collections.defaultdict(list)
for x in changes:
 if x['file_path'] in idx:
  i=idx[x['file_path']];j=ci[x['commit_hash']];commits[j]['files'].append(i);filecommits[i].append(j)
files=[]
for i,p in enumerate(paths):
 code=(snapshot/p).read_text();assert hashlib.sha256(code.encode()).hexdigest()==cov[p]['source_sha256']
 files.append({'id':i,'path':p,'name':p.rsplit('/',1)[-1],'module':cov[p]['submodule'],'complete':cov[p]['internal_resolution_complete']=='True','unresolved':int(cov[p]['uncertain_reference_count']),'commits':sorted(set(filecommits[i])),'lines':code.count('\n')+1})
 codepath=OUT/'code'/f'{i}.json';codepath.parent.mkdir(exist_ok=True);codepath.write_text(json.dumps({'path':p,'snapshot':'2c853ab7da91d0dcfc70505e529eeb25a47ac0be','code':code},ensure_ascii=False))
pairs=[];states={'direct_module_reference_detected':'D','no_direct_reference_detected_in_analyzed_scope':'N','no_direct_reference_detected_but_resolution_incomplete':'?'}
for x in csvrows(data/'backend_pair_comparison.csv'):
 def bit(k):return None if x[k]=='' else int(x[k])
 pairs.append([idx[x['file_a']],idx[x['file_b']],states[x['static_status']],bit('static_a_to_b'),bit('static_b_to_a')])
refs=[]
for x in csvrows(data/'import_references.csv'):
 if x['resolution_status']=='internal_resolved' and x['source_file'] in idx and x['target_file'] in idx:refs.append({'a':idx[x['source_file']],'b':idx[x['target_file']],'line':int(x['line']),'kind':x['syntax_kind'],'text':x['source_text'],'typeOnly':x['type_only']=='True','specifier':x['module_specifier']})
meta={'repository':'https://github.com/skkuding/codedang','snapshot':'2c853ab7da91d0dcfc70505e529eeb25a47ac0be','sourceFiles':len(files),'pairs':len(pairs),'historicalCommits':len(commits),'historicalChanges':len(changes),'relevantCommits':sum(bool(c['files']) for c in commits),'period':['2022-03-06','2026-10-27'],'method':'Exact repository paths, non-merge commits. Static direct module references at the pinned snapshot. No rename tracking.','ai':'Codex assisted data preparation, implementation, verification, case-study execution, and report drafting.'}
result={'meta':meta,'files':files,'commits':commits,'pairs':pairs,'refs':refs}
(OUT/'dataset.json').write_text(json.dumps(result,separators=(',',':'),ensure_ascii=False))
(OUT/'method.json').write_text(json.dumps({'scope':meta,'pairColumns':['file_a','file_b','state','a_to_b','b_to_a'],'states':{'D':'At least one directed module reference detected.','N':'No direct reference in either direction with complete internal resolution in both source files.','?':'No direct reference found but internal reference resolution is incomplete.'},'filters':{'commitSize':'Keep commits whose repository-wide changed path count is strictly below the threshold.','period':'Inclusive UTC calendar dates.','exclusions':'Explicit commit SHA exclusions apply globally to all views and both rate denominators.','support':'Minimum retained shared-commit count; default 3. A descriptive exploration threshold, not statistical significance.'},'metrics':{'rate':'shared / source-file commits under the same filter','baseline':'all historical commits in the exact-path universe','overview':'number of distinct eligible partners by reference state, computed with the current support and history filters','zeroDenominator':'N/A, never zero','sparseHistory':'Display source support n and raw counts beside all rates.'},'limits':['Current static references do not reconstruct historical references.','No direct reference does not mean no runtime or semantic dependency.','Co-change is not proof of required edits, causality, bugs, or missed changes.','A-only means A changed and B did not in that commit; other files may have changed.','Function and line-level code is evidence for human inspection, not an automatically inferred causal explanation.']},indent=2))
assert len(files)==337 and len(pairs)==56616 and len(commits)==2640
print(json.dumps(meta,ensure_ascii=False,indent=2));print('Browser dataset bytes',(OUT/'dataset.json').stat().st_size)
