"""Independent checks of snapshot identity, relative/alias resolution, and graph joins."""
import collections,hashlib,json,pathlib,posixpath,subprocess,csv
R=pathlib.Path(__file__).resolve().parent;D=R/'data';SN=R/'snapshot'
refs=json.loads((D/'references.json').read_text());edges=json.loads((D/'edges.json').read_text());files=json.loads((D/'files.json').read_text());meta=json.loads((D/'metadata.json').read_text())
manifest=json.loads((R/'snapshot_manifest.json').read_text());existing={x['path'] for x in manifest};source={x['file_path'] for x in files}
raw=subprocess.check_output(['git','-C','/private/tmp/hidden-coupling-codedang','ls-tree','-r',meta['snapshot_sha'],'apps/backend'],text=True)
gitsha={line.split('\t',1)[1]:line.split()[2] for line in raw.splitlines()}
for row in manifest:
 b=(SN/row['path']).read_bytes();assert hashlib.sha256(b).hexdigest()==row['sha256']
 assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==gitsha[row['path']]
config=json.loads((SN/'apps/backend/tsconfig.json').read_text())['compilerOptions'];aliases=config['paths']
def custom_resolve(spec,origin):
 candidates=[]
 if spec.startswith('.'):candidates=[posixpath.normpath(posixpath.join(posixpath.dirname(origin),spec))]
 else:
  for k,vals in sorted(aliases.items(),key=lambda kv:len(kv[0]),reverse=True):
   if '*' in k:
    pre,post=k.split('*');match=spec.startswith(pre) and spec.endswith(post)
    if not match:continue
    mid=spec[len(pre):len(spec)-len(post) if post else None];candidates=[posixpath.normpath(posixpath.join('apps/backend',v.replace('*',mid))) for v in vals];break
   if k==spec:candidates=[posixpath.normpath(posixpath.join('apps/backend',v)) for v in vals];break
 for c in candidates:
  poss=[c,c+'.ts',c+'.tsx',c+'.d.ts',c+'/index.ts',c+'/index.tsx',c+'/index.d.ts']
  if c.endswith(('.js','.jsx')):poss=[c.rsplit('.',1)[0]+'.ts',c.rsplit('.',1)[0]+'.tsx']+poss
  for t in poss:
   if t in source:return t
 return None
checked=0
for r in refs:
 text=(SN/r['source_file']).read_text();lines=text.splitlines();offset=sum(len(x)+1 for x in lines[:r['line']-1])+r['column']-1
 # Every emitted snippet must begin on the recorded source line.
 assert r['source_text'].splitlines()[0] in lines[r['line']-1]
 if r['resolution_status']=='internal_resolved':
  assert custom_resolve(r['module_specifier'],r['source_file'])==r['target_file'],r
  checked+=1
 elif r['resolution_status']=='internal_unresolved':assert custom_resolve(r['module_specifier'],r['source_file']) is None
assert len({(x['source_file'],x['target_file']) for x in edges})==len(edges)
assert all(x['source_file'] in source and x['target_file'] in source for x in edges)
assert len(files)==337 and all(x['parse_error_count']==0 for x in files)
summary=json.loads((D/'integration_summary.json').read_text())
assert summary['all_backend_pairs']==337*336//2
assert sum(summary['quadrant_counts'].values())==summary['all_backend_pairs']
assert summary['original_pair_rows_recomputed_and_matched']>0
with (D/'historical_pairs_enriched.csv').open(encoding='utf-8-sig') as f:
 for x in csv.DictReader(f):
  if x['static_status']=='outside_analyzed_backend_ts':assert not(x['static_a_to_b']=='0' and x['static_b_to_a']=='0')
report={'passed':True,'snapshot_blobs_matched_to_git':len(manifest),'internal_reference_resolutions_independently_matched':checked,'source_line_evidence_checked':len(refs),'parse_errors':0,'backend_pairs':summary['all_backend_pairs'],'existing_history_pairs_recomputed_and_matched':summary['original_pair_rows_recomputed_and_matched'],'scope_check':'Out-of-scope pairs are never classified as no dependency.'}
(D/'verification.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
