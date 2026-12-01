#!/usr/bin/env python3
"""Metadata-only, reproducible first-pass co-change analysis (no code execution)."""
import argparse, collections, csv, datetime, itertools, json, pathlib, subprocess

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', required=True)
    ap.add_argument('--ref', default='HEAD', help='Pinned commit SHA or ref to analyze')
    ap.add_argument('--out', default=str(pathlib.Path(__file__).parent / 'data'))
    args = ap.parse_args()
    out = pathlib.Path(args.out); out.mkdir(parents=True, exist_ok=True)
    def git(*xs):
        return subprocess.check_output(['git', '-C', args.repo, *xs])
    sha = git('rev-parse', args.ref).decode().strip()
    headpaths=set(git('ls-tree','-r','--name-only',sha).decode().splitlines())
    raw = git('log', sha, '--no-merges', '--no-renames', '--format=%x1e%H%x00%aI%x00%cI%x00%s', '--name-status', '-z')
    commits=[]; changes=[]
    for block in raw.split(b'\x1e')[1:]:
        parts=block.decode('utf-8',errors='replace').split('\0')
        h, at, ct, msg = parts[:4]
        tokens=parts[4:]
        files=[]
        while tokens and not tokens[-1].strip(): tokens.pop()
        assert len(tokens)%2==0, (h, tokens[:5])
        for status, path in zip(tokens[::2], tokens[1::2]):
            files.append((status.strip(),path))
        commits.append(dict(commit_hash=h,author_time=at,timestamp=ct,message=msg,changed_file_count=len(set(p for _,p in files))))
        changes.extend(dict(commit_hash=h,timestamp=ct,file_path=p,directory=str(pathlib.PurePosixPath(p).parent),change_type=s) for s,p in files)
    ext={'.ts','.tsx','.js','.jsx','.mjs','.cjs','.py','.go','.rs','.c','.cpp','.h','.java','.kt','.proto','.graphql','.gql','.sql','.prisma','.sh','.vue','.svelte','.css','.scss','.yaml','.yml','.tf','.json'}
    def eligible(p):
        parts=pathlib.PurePosixPath(p).parts
        if any(x in {'node_modules','dist','build','.next','vendor','__generated__','generated','coverage'} for x in parts): return False
        if pathlib.PurePosixPath(p).name in {'pnpm-lock.yaml','package-lock.json','yarn.lock','bun.lockb'}: return False
        if p.endswith(('.min.js','.map','.d.ts')): return False
        return pathlib.PurePosixPath(p).suffix in ext
    def module(p):
        parts=p.split('/')
        return '/'.join(parts[:2]) if parts[0] in {'apps','infra','packages'} and len(parts)>2 else (parts[0] if len(parts)>1 else '(root)')
    def distance(a,b):
        aa=a.split('/')[:-1]; bb=b.split('/')[:-1]; common=0
        for x,y in zip(aa,bb):
            if x!=y: break
            common+=1
        return len(aa)+len(bb)-2*common
    bycommit=collections.defaultdict(set)
    file_events=collections.defaultdict(set)
    metadata={c['commit_hash']:c for c in commits}
    for x in changes:
        x['module']=module(x['file_path']); x['included']=int(eligible(x['file_path']))
        if x['included']: bycommit[x['commit_hash']].add(x['file_path'])
    small_pairs=collections.Counter()
    for h,fs in bycommit.items():
        for f in fs: file_events[f].add(h)
        if metadata[h]['changed_file_count'] < 30:
            small_pairs.update(itertools.combinations(sorted(fs),2))
    bulk={n:{c['commit_hash'] for c in commits if c['changed_file_count']>=n} for n in (20,30,50)}
    def timekey(h): return datetime.datetime.fromisoformat(metadata[h]['timestamp'])
    pairs=[]
    for (a,b),nsmall in small_pairs.items():
        ca=file_events[a]; cb=file_events[b]; both=ca&cb; union=ca|cb
        row=dict(file_a=a,file_b=b,module_a=module(a),module_b=module(b),module_pair=' | '.join(sorted([module(a),module(b)])),cross_module=int(module(a)!=module(b)),structural_distance=distance(a,b),cochange_count=len(both),count_a=len(ca),count_b=len(cb),jaccard=len(both)/len(union),bulk_ratio=len(both&bulk[30])/len(both),first_seen=min(metadata[h]['timestamp'] for h in both),last_seen=max(metadata[h]['timestamp'] for h in both))
        for threshold,excluded in bulk.items():
            aa=ca-excluded; bb=cb-excluded
            row[f'cochange_no_bulk_{threshold}']=len(aa&bb)
            row[f'jaccard_no_bulk_{threshold}']=len(aa&bb)/len(aa|bb) if aa|bb else None
        row['first_seen']=metadata[min(both,key=timekey)]['timestamp']
        row['last_seen']=metadata[max(both,key=timekey)]['timestamp']
        row['file_a_exists_at_head']=int(a in headpaths)
        row['file_b_exists_at_head']=int(b in headpaths)
        pairs.append(row)
    pairs.sort(key=lambda r:(-r['cross_module'],-r['cochange_no_bulk_30'],-r['jaccard_no_bulk_30'],r['file_a'],r['file_b']))
    for i,row in enumerate(pairs,1): row['pair_id']=f'P{i:06d}'
    def write(name,rows):
        with (out/name).open('w',newline='',encoding='utf-8-sig') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]) if rows else ['empty']); w.writeheader(); w.writerows(rows)
    write('commits.csv',commits); write('file_changes.csv',changes); write('file_pairs.csv',pairs)
    candidates=[r for r in pairs if r['cross_module'] and r['cochange_no_bulk_30']>=3 and r['jaccard_no_bulk_30']>=.15]
    # Prefer code-code examples rather than root config/CI-only examples.
    codeext={'.ts','.tsx','.js','.jsx','.py','.go','.rs','.java','.prisma','.graphql','.sql'}
    preferred=[r for r in candidates if pathlib.PurePosixPath(r['file_a']).suffix in codeext and pathlib.PurePosixPath(r['file_b']).suffix in codeext and '(root)' not in (r['module_a'],r['module_b'])]
    preferred.sort(key=lambda r:(-r['jaccard_no_bulk_30'],-r['cochange_no_bulk_30']))
    cases=[]; seen=set()
    for r in preferred:
        if r['module_pair'] in seen: continue
        seen.add(r['module_pair']); a=r['file_a']; b=r['file_b']
        hs=sorted(file_events[a]&file_events[b],key=lambda h:metadata[h]['timestamp'])
        cases.append(dict(pair=r,commits=[dict(metadata[h],bulk_30=h in bulk[30],files=sorted(bycommit[h]),url=f'https://github.com/skkuding/codedang/commit/{h}') for h in hs]))
        if len(cases)>=10: break
    quantiles={}
    sizes=sorted(c['changed_file_count'] for c in commits)
    for q in (.5,.9,.95,.99): quantiles[str(q)]=sizes[round((len(sizes)-1)*q)]
    stats=dict(repository='https://github.com/skkuding/codedang',branch=git('branch','--show-current').decode().strip(),head_sha=sha,extracted_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),total_reachable_commits=int(git('rev-list','--count',sha)),non_merge_commits=len(commits),merge_commits_excluded=int(git('rev-list','--count',sha))-len(commits),committer_date_min=min(c['timestamp'] for c in commits),committer_date_max=max(c['timestamp'] for c in commits),raw_commit_file_events=len(changes),raw_unique_paths=len({x['file_path'] for x in changes}),eligible_commit_file_events=sum(x['included'] for x in changes),eligible_unique_paths=len(file_events),candidate_file_pairs=len(pairs),cross_module_pairs=sum(r['cross_module'] for r in pairs),pairs_with_3_small_commit_cochanges=sum(r['cochange_no_bulk_30']>=3 for r in pairs),cross_module_pairs_with_3_small_commit_cochanges=sum(r['cross_module'] and r['cochange_no_bulk_30']>=3 for r in pairs),cross_module_candidates_min3_jaccard015=len(candidates),cross_module_candidates_both_paths_at_head=sum(r['file_a'] in headpaths and r['file_b'] in headpaths for r in candidates),commit_size_quantiles=quantiles,bulk_commits={str(k):len(v) for k,v in bulk.items()},modules=dict(collections.Counter(module(p) for p in file_events)),policy=dict(candidate_pairs='At least one co-change in a non-merge commit with <30 total changed paths; excludes bulk-only pairs.',counts='Full-history counts include bulk commits for candidate pairs. Filtered scores recompute intersection AND union after excluding bulk.',bulk='Threshold uses ALL changed paths in a commit before file-type filtering; >=N is bulk.',identity='Exact historical path; rename tracking disabled. Renames appear as delete/add. Directory moves can fragment identity.',time='Committer timestamp used; author timestamp also retained. No author names or emails exported.',additions_deletions='Not extracted in this metadata-only pass to avoid fetching file contents.',generated='Excluded selected generated/build/vendor directories, lockfiles, .d.ts, .min.js, .map; not a complete generated-file detector.',module='apps/infra/packages: first two path components; otherwise first directory; root files=(root). Historical layout remains distinct.',distance='Directory-only tree edge distance; same directory=0. Not source-code dependency distance.',causality='Observed co-change only; no evidence of bugs, causation, or missing code changes.'))
    stats['committer_date_min']=min(commits,key=lambda c:datetime.datetime.fromisoformat(c['timestamp']))['timestamp']
    stats['committer_date_max']=max(commits,key=lambda c:datetime.datetime.fromisoformat(c['timestamp']))['timestamp']
    (out/'metadata.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2))
    (out/'candidate_cases.json').write_text(json.dumps(cases,ensure_ascii=False,indent=2))
    write('candidate_pairs.csv',candidates)
    print(json.dumps(stats,ensure_ascii=False,indent=2))
    print('TOP CASES')
    for x in cases:
        print(json.dumps(x['pair'],ensure_ascii=False))
        for c in x['commits'][:4]: print(c['commit_hash'][:12],c['timestamp'],c['changed_file_count'],c['message'])

if __name__=='__main__': main()
