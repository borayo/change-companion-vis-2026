import csv,datetime,json,pathlib,subprocess
R=pathlib.Path(__file__).resolve().parent;D=R/'data';E=R/'evidence';E.mkdir(exist_ok=True)
examples=json.loads((D/'candidate_examples.json').read_text())
cases=[]
for category in ['direct_with_repeated_cochange','no_direct_reference_with_repeated_cochange','direct_with_little_cochange']:
 e=next(x for x in examples if x['category']==category)
 p=e['pair'];small=[c for c in e['shared_commits'] if int(c['changed_file_count'])<30]
 chosen=sorted(small,key=lambda c:(int(c['changed_file_count']),c['timestamp']))[:2]
 e['inspected_diffs']=[]
 for c in chosen:
  sha=c['commit_hash'];b=subprocess.check_output(['git','-C','/private/tmp/hidden-coupling-codedang','show','--no-ext-diff','--no-renames','--format=commit %H%nCommitter-date: %cI%nSubject: %s',sha,'--',p['file_a'],p['file_b']])
  name=category+'_'+sha[:12]+'.diff';(E/name).write_bytes(b)
  e['inspected_diffs'].append({'commit_hash':sha,'file':'evidence/'+name,'changed_paths':int(c['changed_file_count'])})
 cases.append(e)
(D/'inspected_cases.json').write_text(json.dumps(cases,ensure_ascii=False,indent=2))
for c in cases:print(c['category'],c['pair']['cochange_count'],c['pair']['cochange_lt30'],c['inspected_diffs'])
