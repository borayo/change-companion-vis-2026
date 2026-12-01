"""Cache actual public Git commit diffs for all 448 relevant commits. Never infer missing code."""
import json,pathlib,concurrent.futures,subprocess,re,hashlib,datetime,time,sys,ast
R=pathlib.Path(__file__).resolve().parents[1];D=R/'dist/data';OUT=D/'diffs';OUT.mkdir(exist_ok=True);dataset=json.loads((D/'dataset.json').read_text());paths={x['path']:x['id'] for x in dataset['files']}
def convert(sha,text,origin):
 records={}
 for section in re.split(r'(?=^diff --git )',text,flags=re.M):
  if not section.startswith('diff --git '):continue
  first=section.splitlines()[0]
  tokens=re.findall(r'"(?:\\.|[^"\\])*"|[^\s]+',first[len('diff --git '):])
  if len(tokens)!=2:continue
  names=[ast.literal_eval(t) if t.startswith('"') else t for t in tokens]
  old,new=[t[2:] for t in names]
  for p in {old,new}:
   if p in paths:records[str(paths[p])]={'path':p,'patch':section.rstrip(),'oldPath':old,'newPath':new}
 if not records:raise ValueError('No current-scope file section in response')
 return {'sha':sha,'source':origin,'retrievedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'patchSha256':hashlib.sha256(text.encode()).hexdigest(),'files':records}
# Preserve already inspected evidence, including the proposal's two selected cases.
for folder in [D/'archive/dependency-enrichment/evidence',D/'archive/proposal-comparison']:
 for file in folder.glob('*.diff'):
  text=file.read_text();m=re.search(r'^commit ([0-9a-f]{40})$',text,re.M)
  if m:
   sha=m.group(1)
   try:(OUT/f'{sha}.json').write_text(json.dumps(convert(sha,text,'https://github.com/skkuding/codedang/commit/'+sha+'.diff'),ensure_ascii=False))
   except ValueError:pass
commits=[c for c in dataset['commits'] if c['files']]
def fetch(c):
 sha=c['sha'];out=OUT/f'{sha}.json'
 if out.exists():return sha,True,'cached'
 url='https://github.com/skkuding/codedang/commit/'+sha+'.diff'
 for attempt in range(3):
  proc=subprocess.run(['curl','-fsSL','--connect-timeout','10','--max-time','40',url],capture_output=True,text=True)
  if proc.returncode==0:
   try:
    result=convert(sha,proc.stdout,url);out.write_text(json.dumps(result,separators=(',',':'),ensure_ascii=False));return sha,True,'downloaded'
   except ValueError:pass
  time.sleep(1+attempt*2)
 return sha,False,proc.stderr[-180:]
results=[]
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
 for result in pool.map(fetch,commits):
  results.append(result)
  if len(results)%25==0:print('Diffs',len(results),'/',len(commits),'available',sum(x[1] for x in results),flush=True)
index={'available':[x[0] for x in results if x[1]],'failed':[{'sha':x[0],'reason':x[2]} for x in results if not x[1]],'scope':'All non-merge commits touching at least one of the 337 exact current backend TS paths.','total':len(commits)}
(D/'diff-index.json').write_text(json.dumps(index,indent=2));print('FINISHED',len(index['available']),'/',len(commits),flush=True)
