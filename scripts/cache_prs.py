"""Archive actual public PR titles/bodies, matched to explicit (#N) commit subjects.
Uses paginated public REST responses; no generated summaries and no invented links.
"""
import json,pathlib,re,subprocess,datetime,time
R=pathlib.Path(__file__).resolve().parents[1];D=R/'dist/data';dataset=json.loads((D/'dataset.json').read_text());wanted={}
for c in dataset['commits']:
 if c['files']:
  m=re.search(r'\(#(\d+)\)',c['subject'])
  if m:wanted.setdefault(int(m[1]),[]).append(c['sha'])
out=D/'pull-requests.json';found={};pages=0;failures=[]
if out.exists():found=json.loads(out.read_text()).get('prs',{})
for page in range(1,46):
 if all(str(n) in found for n in wanted):break
 url=f'https://api.github.com/repos/skkuding/codedang/pulls?state=closed&sort=created&direction=desc&per_page=100&page={page}'
 p=subprocess.run(['curl','-fsSL','--connect-timeout','10','--max-time','35',url],capture_output=True,text=True)
 if p.returncode:failures.append({'page':page,'reason':p.stderr[-160:]});break
 prs=json.loads(p.stdout);pages+=1
 if not prs:break
 for pr in prs:
  n=pr['number']
  if n not in wanted:continue
  found[str(n)]={'number':n,'title':pr['title'],'body':pr['body'] or '', 'url':pr['html_url'],'state':pr['state'],'mergedAt':pr['merged_at'],'createdAt':pr['created_at'],'updatedAt':pr['updated_at'],'baseRepository':pr['base']['repo']['full_name'],'mergeCommitSha':pr['merge_commit_sha'],'associatedCommitShas':wanted[n],'association':'Explicit PR number in the archived commit subject; merge SHA match recorded separately.','mergeShaMatches':pr['merge_commit_sha'] in wanted[n]}
 result={'retrievedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source':'GitHub REST API /repos/skkuding/codedang/pulls','prs':found,'expected':len(wanted),'available':len(found),'missing':sorted(n for n in wanted if str(n) not in found),'failures':failures,'pages':pages}
 out.write_text(json.dumps(result,ensure_ascii=False,separators=(',',':')));print('PR pages',page,'cached',len(found),'/',len(wanted),flush=True)
 if min(pr['number'] for pr in prs)<min(wanted):break
 time.sleep(.12)
print('FINISHED',len(found),'/',len(wanted),flush=True)
