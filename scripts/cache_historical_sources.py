"""AI-assisted: Codex. Archive exact before/after TypeScript for method attribution.
Reads public pinned history; never executes repository code. 404 is accepted only
for an explicitly added/deleted path. Every retained source has a SHA-256 hash.
"""
import pathlib,json,re,ast,subprocess,concurrent.futures,datetime,time,urllib.parse
R=pathlib.Path(__file__).resolve().parents[1];D=R/'dist/data';data=json.loads((D/'dataset.json').read_text());dest=D/'historical-source';dest.mkdir(exist_ok=True);parentsPath=D/'commit-parents.json';parents=json.loads(parentsPath.read_text()) if parentsPath.exists() else {};needed={c['sha'] for c in data['commits'] if c['files']}
def request(url):
 for attempt in range(3):
  p=subprocess.run(['curl','-sSL','--connect-timeout','10','--max-time','35','-w','\n%{http_code}',url],capture_output=True,text=True)
  body,_,status=p.stdout.rpartition('\n')
  if p.returncode==0 and status in ['200','404']:return int(status),body
  time.sleep(attempt+1)
 return int(status or 0),p.stderr[-120:]
for page in range(1,29):
 if needed.issubset(parents):break
 url=f'https://api.github.com/repos/skkuding/codedang/commits?sha={data["meta"]["snapshot"]}&per_page=100&page={page}'
 status,body=request(url)
 if status!=200:print('Parent metadata unavailable',status,body[:150],flush=True);break
 rows=json.loads(body)
 for c in rows:parents[c['sha']]=[p['sha'] for p in c['parents']]
 parentsPath.write_text(json.dumps(parents));print('Parents',page,'matched',len(needed.intersection(parents)),'/',len(needed),flush=True)
 if not rows:break
jobs=[]
for c in data['commits']:
 if not c['files'] or c['sha'] not in parents:continue
 diff=json.loads((D/'diffs'/f'{c["sha"]}.json').read_text())
 for fileid in c['files']:
  rec=diff['files'][str(fileid)];patch=rec['patch'];first=patch.splitlines()[0];tokens=re.findall(r'"(?:\\.|[^"\\])*"|[^\s]+',first[len('diff --git '):])
  names=[ast.literal_eval(t) if t.startswith('"') else t for t in tokens];old,new=[t[2:] for t in names]
  for side,sha,path,absent in [('after',c['sha'],new,'deleted file mode' in patch),('before',(parents[c['sha']] or [None])[0],old,'new file mode' in patch)]:
   jobs.append({'commit':c['sha'],'file':fileid,'side':side,'sha':sha,'path':path,'absent':absent or sha is None})
def fetch(j):
 out=dest/f'{j["commit"]}-{j["file"]}-{j["side"]}.json'
 if out.exists():return json.loads(out.read_text())['status']
 rec={**j,'retrievedAt':datetime.datetime.now(datetime.timezone.utc).isoformat()}
 if j['absent']:rec.update(status='absent',code=None)
 else:
  url=f'https://raw.githubusercontent.com/skkuding/codedang/{j["sha"]}/'+urllib.parse.quote(j['path'],safe='/');status,code=request(url);rec['url']=url
  if status!=200:return 'failed'
  import hashlib
  rec.update(status='available',code=code,sha256=hashlib.sha256(code.encode()).hexdigest())
 out.write_text(json.dumps(rec,ensure_ascii=False,separators=(',',':')));return rec['status']
counts={}
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
 for i,status in enumerate(pool.map(fetch,jobs),1):
  counts[status]=counts.get(status,0)+1
  if i%100==0:print('Sources',i,'/',len(jobs),counts,flush=True)
(D/'historical-source-index.json').write_text(json.dumps({'jobs':len(jobs),'counts':counts,'neededCommits':len(needed),'parentMetadataCommits':len(needed.intersection(parents)),'scope':'Exact parent and commit versions for changed paths in the 337-current-file analysis scope.'},indent=2));print('FINISHED',counts,flush=True)
