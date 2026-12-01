"""Read selected public commit diffs; never execute repository code."""
import argparse, collections, csv, datetime, json, pathlib, subprocess
ROOT=pathlib.Path(__file__).parent
DATA=ROOT/'data'
ap=argparse.ArgumentParser(); ap.add_argument('--repo',default='/private/tmp/hidden-coupling-codedang'); args=ap.parse_args()
REPO=args.repo
rows=list(csv.DictReader((DATA/'file_pairs.csv').open(encoding='utf-8-sig')))
commits={x['commit_hash']:x for x in csv.DictReader((DATA/'commits.csv').open(encoding='utf-8-sig'))}
events=collections.defaultdict(set)
for x in csv.DictReader((DATA/'file_changes.csv').open(encoding='utf-8-sig')):
    events[x['file_path']].add(x['commit_hash'])
selected=[
 ('monitoring','apps/backend/apps/admin/src/metric.ts','apps/iris/src/observability/metric.go'),
 ('judge_contract','apps/backend/apps/client/src/submission/class/judger-response.dto.ts','apps/iris/src/handler/judge-handler.go'),
 ('bulk_sensitive','apps/backend/libs/amqp/src/amqp.module.ts','apps/plag/src/connector/rabbitmq/producer.go')
]
evidence_dir=ROOT/'evidence'; evidence_dir.mkdir(exist_ok=True)
results=[]
for name,a,b in selected:
    row=next(r for r in rows if (r['file_a'],r['file_b'])==tuple(sorted((a,b))))
    hs=sorted(events[a]&events[b],key=lambda h:datetime.datetime.fromisoformat(commits[h]['timestamp']))
    entries=[]
    for i,h in enumerate(hs):
        c=dict(commits[h]); c['url']='https://github.com/skkuding/codedang/commit/'+h
        c['bulk_30']=int(c['changed_file_count'])>=30
        # Monitoring: inspect all three small events. Contract: inspect first three.
        # Bulk-sensitive: inspect up to two small and two bulk events.
        inspect=(name=='monitoring' and not c['bulk_30']) or (name=='judge_contract' and i<3) or (name=='bulk_sensitive' and (i<2 or not c['bulk_30']))
        if inspect:
            diff=subprocess.check_output(['git','-C',REPO,'show','--no-ext-diff','--no-renames','--format=commit %H%nCommitter-date: %cI%nSubject: %s',h,'--',a,b],text=True)
            target=evidence_dir/f'{name}_{h[:12]}.diff'
            target.write_text(diff,encoding='utf-8')
            c['diff_file']=str(target.relative_to(ROOT))
        entries.append(c)
    results.append(dict(case=name,pair=row,commits=entries))
(DATA/'verified_case_evidence.json').write_text(json.dumps(results,ensure_ascii=False,indent=2))
for r in results:
    print(r['case'],r['pair']['file_a'],r['pair']['file_b'])
    for c in r['commits']: print(c['commit_hash'][:12],c['changed_file_count'],c['message'],c.get('diff_file','(metadata only)'))
