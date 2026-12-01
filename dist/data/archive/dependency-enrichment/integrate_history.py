"""Join a pinned static module-reference graph to exact-path Git history."""
import collections,csv,datetime,hashlib,itertools,json,pathlib,math
ROOT=pathlib.Path(__file__).resolve().parent;D=ROOT/'data';H=ROOT.parent/'hidden-coupling'/'data'
files=json.loads((D/'files.json').read_text());refs=json.loads((D/'references.json').read_text());edges=json.loads((D/'edges.json').read_text());meta=json.loads((D/'metadata.json').read_text())
byfile={x['file_path']:x for x in files};byedge={(x['source_file'],x['target_file']):x for x in edges};byref={x['reference_id']:x for x in refs}
old=list(csv.DictReader((H/'file_pairs.csv').open(encoding='utf-8-sig')));oldby={(x['file_a'],x['file_b']):x for x in old}
commits={x['commit_hash']:x for x in csv.DictReader((H/'commits.csv').open(encoding='utf-8-sig'))}
changes=list(csv.DictReader((H/'file_changes.csv').open(encoding='utf-8-sig')))
events=collections.defaultdict(set)
for x in changes:events[x['file_path']].add(x['commit_hash'])
allowed={t:{h for h,c in commits.items() if int(c['changed_file_count'])<t} for t in [20,30,50]}
current_paths={x['path'] for x in json.loads((ROOT/'snapshot_manifest.json').read_text())}
# Directed graph reachability is structural only, not symbol-specific/runtime dependence.
adj=collections.defaultdict(set)
for e in edges:adj[e['source_file']].add(e['target_file'])
reach={}
for a in sorted(byfile):
 q=collections.deque([(a,0)]);dist={a:0}
 while q:
  s,n=q.popleft()
  for b in sorted(adj[s]):
   if b not in dist:dist[b]=n+1;q.append((b,n+1))
 reach[a]=dist

def static(a,b):
 ab=byedge.get((a,b));ba=byedge.get((b,a));af=byfile.get(a);bf=byfile.get(b)
 if af is None or bf is None:
  status='outside_analyzed_backend_ts'
 elif af['parse_error_count'] or bf['parse_error_count']:status='parse_incomplete'
 elif ab or ba:status='direct_module_reference_detected'
 elif not af['internal_resolution_complete'] or not bf['internal_resolution_complete']:status='no_direct_reference_detected_but_resolution_incomplete'
 else:status='no_direct_reference_detected_in_analyzed_scope'
 def flag(edge,kind,origin,target):
  if edge and edge[kind]:return True
  return False if origin and target and origin['internal_resolution_complete'] else None
 return dict(static_status=status,static_a_to_b=1 if ab else (0 if af and af['internal_resolution_complete'] and bf else None),static_b_to_a=1 if ba else (0 if bf and bf['internal_resolution_complete'] and af else None),a_imports_b=flag(ab,'has_import_declaration',af,bf),b_imports_a=flag(ba,'has_import_declaration',bf,af),a_reexports_b=flag(ab,'has_reexport',af,bf),b_reexports_a=flag(ba,'has_reexport',bf,af),static_edge_ids=';'.join(x['edge_id'] for x in [ab,ba] if x),a_reference_coverage='complete' if af and af['internal_resolution_complete'] else ('incomplete' if af else 'outside_scope'),b_reference_coverage='complete' if bf and bf['internal_resolution_complete'] else ('incomplete' if bf else 'outside_scope'),a_to_b_graph_hops=reach.get(a,{}).get(b),b_to_a_graph_hops=reach.get(b,{}).get(a))

def writecsv(name,rows):
 rows=list(rows);assert rows
 with (D/name).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader()
  for row in rows:w.writerow({k:json.dumps(v,ensure_ascii=False) if isinstance(v,(dict,list)) else v for k,v in row.items()})
 return len(rows)

counts={};enriched=[]
for row in old:
 a,b=row['file_a'],row['file_b'];x={**row,**static(a,b)};enriched.append(x)
counts['historical_pairs_enriched']=writecsv('historical_pairs_enriched.csv',enriched)
comparison=[];original_checks=0
for i,(a,b) in enumerate(itertools.combinations(sorted(byfile),2),1):
 A=events[a];B=events[b];both=A&B
 x=dict(comparison_id=f'S{i:06d}',file_a=a,file_b=b,submodule_a=byfile[a]['submodule'],submodule_b=byfile[b]['submodule'],original_pair_id=oldby.get((a,b),{}).get('pair_id',''),count_a=len(A),count_b=len(B),cochange_count=len(both),rate_b_given_a=len(both)/len(A) if A else None,rate_a_given_b=len(both)/len(B) if B else None,jaccard=len(both)/len(A|B) if A|B else None,**static(a,b))
 for t in [20,30,50]:
  af=A&allowed[t];bf=B&allowed[t];shared=af&bf
  x.update({f'count_a_lt{t}':len(af),f'count_b_lt{t}':len(bf),f'cochange_lt{t}':len(shared),f'rate_b_given_a_lt{t}':len(shared)/len(af) if af else None,f'rate_a_given_b_lt{t}':len(shared)/len(bf) if bf else None,f'jaccard_lt{t}':len(shared)/len(af|bf) if af|bf else None})
 if both:
  ordered=sorted(both,key=lambda h:datetime.datetime.fromisoformat(commits[h]['timestamp']));x['first_shared']=commits[ordered[0]]['timestamp'];x['last_shared']=commits[ordered[-1]]['timestamp']
 else:x['first_shared']='';x['last_shared']=''
 previous=oldby.get((a,b))
 if previous:
  assert int(previous['cochange_count'])==len(both)
  assert int(previous['count_a'])==len(A) and int(previous['count_b'])==len(B)
  assert math.isclose(float(previous['jaccard']),x['jaccard'],rel_tol=1e-7)
  for t in [20,30,50]:
   assert int(previous[f'cochange_no_bulk_{t}'])==x[f'cochange_lt{t}']
   p=previous[f'jaccard_no_bulk_{t}'];v=x[f'jaccard_lt{t}']
   assert (p=='' and v is None) or (p!='' and v is not None and math.isclose(float(p),v,rel_tol=1e-7))
  original_checks+=1
 comparison.append(x)
counts['backend_pair_comparison']=writecsv('backend_pair_comparison.csv',comparison)
counts['directed_edges']=writecsv('import_edges.csv',edges)
counts['references']=writecsv('import_references.csv',refs)
counts['file_coverage']=writecsv('file_coverage.csv',files)
writecsv('unresolved_references.csv',[r for r in refs if r['resolution_status']=='internal_unresolved'])
# Keep a sparse presentation-ready subset; the full comparison table prevents selection bias.
active=[x for x in comparison if x['static_edge_ids'] or x['cochange_count']]
counts['active_backend_pairs']=writecsv('active_backend_pairs.csv',active)
status_counts=collections.Counter(x['static_status'] for x in comparison)
quadrants=collections.Counter(('direct' if x['static_edge_ids'] else ('no_direct_detected' if x['static_status']=='no_direct_reference_detected_in_analyzed_scope' else 'unknown'))+('_with_cochange' if x['cochange_count'] else '_without_cochange') for x in comparison)
summary=dict(snapshot_sha=meta['snapshot_sha'],created_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),source_files=len(files),pair_universe='All unordered pairs among 337 current backend TypeScript files, including zero co-change pairs.',all_backend_pairs=len(comparison),pairs_with_observed_cochange=sum(bool(x['cochange_count']) for x in comparison),pairs_with_any_direct_module_reference=sum(bool(x['static_edge_ids']) for x in comparison),direct_import_declaration_edges=sum(x['has_import_declaration'] for x in edges),unique_directed_module_reference_edges=len(edges),original_pair_rows_recomputed_and_matched=original_checks,static_status_counts=dict(status_counts),quadrant_counts=dict(quadrants),output_row_counts=counts,source_history_sha256={name:hashlib.sha256((H/name).read_bytes()).hexdigest() for name in ['commits.csv','file_changes.csv','file_pairs.csv']},warning='No direct reference detected is not proof of no dependency. Current imports do not establish historical dependency or mandatory edits.')
(D/'integration_summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2))
# Candidate cases are exploratory examples, not automatically confirmed logical dependencies.
def key(x):return (x['cochange_lt30'],x['cochange_count'],x['jaccard'] or 0)
selections={
 'direct_with_repeated_cochange':sorted([x for x in active if x['static_edge_ids'] and x['cochange_lt30']>=3],key=key,reverse=True)[:8],
 'no_direct_reference_with_repeated_cochange':sorted([x for x in active if x['static_status']=='no_direct_reference_detected_in_analyzed_scope' and x['cochange_lt30']>=3],key=key,reverse=True)[:8],
 'direct_with_little_cochange':sorted([x for x in active if x['static_edge_ids'] and x['cochange_count']<=1],key=lambda x:(x['cochange_count'],x['file_a'],x['file_b']))[:8]}
examples=[]
for group,rs in selections.items():
 for x in rs:
  ev=events[x['file_a']]&events[x['file_b']];hs=sorted(ev,key=lambda h:datetime.datetime.fromisoformat(commits[h]['timestamp']))
  ids=[rid for pair in [(x['file_a'],x['file_b']),(x['file_b'],x['file_a'])] for rid in byedge.get(pair,{}).get('reference_ids',[])]
  examples.append(dict(category=group,pair=x,reference_evidence=[byref[i] for i in ids],shared_commits=[{**commits[h],'url':'https://github.com/skkuding/codedang/commit/'+h} for h in hs]))
(D/'candidate_examples.json').write_text(json.dumps(examples,ensure_ascii=False,indent=2))
print(json.dumps(summary,indent=2))
print('FIRST CANDIDATES')
for k,v in selections.items():
 for x in v[:2]:print(k,x['file_a'],x['file_b'],'shared',x['cochange_count'],'small',x['cochange_lt30'])
