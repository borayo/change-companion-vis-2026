"""Verify extracted data and assemble human-readable proposal preparation files."""
import collections,csv,datetime,json,math,pathlib,random,zipfile
ROOT=pathlib.Path(__file__).parent; D=ROOT/'data'
def read(name): return list(csv.DictReader((D/name).open(encoding='utf-8-sig')))
cs=read('commits.csv'); events=read('file_changes.csv'); ps=read('file_pairs.csv')
m=json.loads((D/'metadata.json').read_text()); cases=json.loads((D/'verified_case_evidence.json').read_text())
cmap={c['commit_hash']:c for c in cs}; counts=collections.defaultdict(set); fe=collections.defaultdict(set)
for e in events:
    assert e['commit_hash'] in cmap
    counts[e['commit_hash']].add(e['file_path'])
    if e['included']=='1': fe[e['file_path']].add(e['commit_hash'])
for c in cs: assert len(counts[c['commit_hash']])==int(c['changed_file_count'])
assert len(ps)==m['candidate_file_pairs'] and len(cs)==m['non_merge_commits']
assert len({(p['file_a'],p['file_b']) for p in ps})==len(ps)
assert all(p['file_a']<p['file_b'] for p in ps)
for p in ps:
    a,b=fe[p['file_a']],fe[p['file_b']]
    assert len(a&b)==int(p['cochange_count'])
    assert math.isclose(len(a&b)/len(a|b),float(p['jaccard']))
    for n in (20,30,50):
        aa={h for h in a if int(cmap[h]['changed_file_count'])<n}
        bb={h for h in b if int(cmap[h]['changed_file_count'])<n}
        assert len(aa&bb)==int(p[f'cochange_no_bulk_{n}'])
        expected=len(aa&bb)/len(aa|bb) if aa|bb else None
        actual=float(p[f'jaccard_no_bulk_{n}']) if p[f'jaccard_no_bulk_{n}'] else None
        assert (expected is None and actual is None) or (expected is not None and actual is not None and math.isclose(expected,actual))
    assert int(p['cochange_no_bulk_30'])>=1
evidence_count=sum('diff_file' in c for case in cases for c in case['commits'])
for case in cases:
    for c in case['commits']:
        if 'diff_file' in c:
            content=(ROOT/c['diff_file']).read_text()
            assert case['pair']['file_a'] in content and case['pair']['file_b'] in content
            assert c['commit_hash'] in content
verification=dict(status='PASS',pairs_recomputed=len(ps),commit_file_counts_checked=len(cs),thresholds_checked=[20,30,50],diff_files_checked=evidence_count,checks=['Unique unordered pair identity','Event-to-commit integrity','Raw intersection and union','Filtered intersections and unions at all thresholds','All exported pairs have non-bulk evidence','Selected saved diffs contain both paths and exact commit SHA'])
(D/'verification.json').write_text(json.dumps(verification,indent=2))
numeric=['structural_distance','cochange_count','count_a','count_b','jaccard','bulk_ratio']+[f'{prefix}_{n}' for n in (20,30,50) for prefix in ('cochange_no_bulk','jaccard_no_bulk')]
dictionary=['# 데이터 사전 / Data abstraction','',f'Primary items: {len(ps):,} unordered historical file-path pairs. File-pair table: {len(ps[0])} attributes.','Dataset type: temporal multivariate network; files are nodes, observed co-change pairs are edges, commits are events.','','| Attribute | Key/value | Type | Meaning / observed range |','|---|---|---|---|']
levels={}
descriptions={'structural_distance':'Directory tree edge distance; larger = farther; not dependency distance','cochange_count':'Number of commits changing both paths','count_a':'Number of commits changing A','count_b':'Number of commits changing B','jaccard':'Intersection / union of commit sets','bulk_ratio':'Fraction of shared commits with >=30 changed paths'}
for key in ps[0]:
    vals=[r[key] for r in ps]
    if key in numeric:
        vs=[float(x) for x in vals if x!='']; desc=descriptions.get(key,'Recomputed after dropping commits with >=N total changed paths')
        dictionary.append(f'| {key} | Value | Quantitative, ratio | {desc}; observed [{min(vs):.6g}, {max(vs):.6g}]; increasing numeric order |')
    elif key in ('first_seen','last_seen'):
        vs=sorted(vals,key=datetime.datetime.fromisoformat)
        dictionary.append(f'| {key} | Value | Temporal, interval | Earliest/latest shared commit (committer time); {vs[0]} to {vs[-1]}; chronological |')
    else:
        levels[key]=sorted(set(vals)); kind='Key' if key=='pair_id' else ('Key component' if key in ('file_a','file_b') else 'Value')
        desc='No intrinsic order; complete levels in attribute_levels.json'
        if key in ('cross_module','file_a_exists_at_head','file_b_exists_at_head'): desc='Nominal binary flag: 0=false, 1=true; no intrinsic order'
        dictionary.append(f'| {key} | {kind} | Nominal | {desc}; {len(levels[key]):,} levels |')
dictionary+=['','`file_a` and `file_b` form an unordered composite key (stored lexicographically); `pair_id` is a convenience identifier within this frozen export, not a stable ID across snapshots.','`commit_hash` is the key of commits.csv; (commit_hash, file_path) is the composite key of file_changes.csv.','commits.csv: timestamp/author_time are temporal; changed_file_count is quantitative ratio; commit_hash/message are nominal.','file_changes.csv: file_path/directory/module/change_type are nominal; included is nominal binary; timestamp is temporal. Additions/deletions were not collected in this pass.','No ordinal fields are used. Complete nominal levels for pair attributes are in attribute_levels.json. Ratios near 1 with low support should not be interpreted as strong evidence.']
(ROOT/'DATA_DICTIONARY.md').write_text('\n'.join(dictionary),encoding='utf-8')
(D/'attribute_levels.json').write_text(json.dumps(levels,ensure_ascii=False,indent=2))
judge=next(x for x in cases if x['case']=='judge_contract')['pair']
monitor=next(x for x in cases if x['case']=='monitoring')['pair']
bulk=next(x for x in cases if x['case']=='bulk_sensitive')['pair']
def case_block(case):
    r=case['pair']; text=[f'### {case["case"]}',f'- A: `{r["file_a"]}`',f'- B: `{r["file_b"]}`',f'- Raw: {r["cochange_count"]} shared commits; Jaccard {float(r["jaccard"]):.3f}.',f'- Excluding commits with >=30 changed paths: {r["cochange_no_bulk_30"]} shared commits; Jaccard {float(r["jaccard_no_bulk_30"]):.3f}.',f'- Directory distance: {r["structural_distance"]}.','']
    text += [f'- [{c["commit_hash"][:12]}]({c["url"]}): {c["message"]} ({c["changed_file_count"]} paths; '+('bulk' if c['bulk_30'] else 'non-bulk')+')' for c in case['commits']]
    return '\n'.join(text)
report=f'''# Hidden Coupling — C 단계 데이터 확보 및 예비 분석 결과

## 판단

실제 Git 데이터로 주제를 진행할 근거를 확보했다. 최소 100 items / 6 attributes를 만족하며, 서로 다른 모듈의 반복 공동 변경 사례와 대량 커밋에 민감한 사례를 모두 찾았다. 이것은 데이터 실현성 확인이며 시각화의 참신성이나 학회 수준의 기여를 검증한 결과는 아니다.

## C1. 저장소 및 범위

- Repository: https://github.com/skkuding/codedang
- Branch: `{m['branch']}`; pinned HEAD: `{m['head_sha']}`
- Extraction: {m['extracted_at_utc']} (UTC; 2026-10-28 KST)
- Reachable commits: {m['total_reachable_commits']:,}; non-merge: {m['non_merge_commits']:,}; excluded merge commits: {m['merge_commits_excluded']}.
- Committer date range: {m['committer_date_min']} to {m['committer_date_max']}.
- Raw commit–file events: {m['raw_commit_file_events']:,}; distinct historical paths: {m['raw_unique_paths']:,}.
- Included events: {m['eligible_commit_file_events']:,}; included historical paths: {m['eligible_unique_paths']:,}.

## C2. 정형화된 결과

| File | Items | Notes |
|---|---:|---|
| commits.csv | {len(cs):,} | Commit metadata, no author names/emails |
| file_changes.csv | {len(events):,} | Raw path events with inclusion flag |
| file_pairs.csv | {len(ps):,} | Primary analysis items; {len(ps[0])} attributes |
| candidate_pairs.csv | {m['cross_module_candidates_min3_jaccard015']} | Cross-module; >=3 non-bulk co-changes and filtered Jaccard >=0.15 |

**36,381 is not the number of all possible file combinations.** It is the number of eligible pairs observed together at least once in a commit changing fewer than 30 total paths. Bulk-only pairs are intentionally not exported. Raw pair scores are then calculated over all observed commits for these candidate pairs. The primary item is a historical path pair, not a commit and not a unique logical file across renames.

## C3. 지표와 전처리

- Co-change count = size of intersection of A/B commit sets.
- Jaccard = intersection / union. Filtered scores recompute BOTH numerator and denominator.
- Structural distance = directory-tree edge count; same directory=0. It is a navigation proxy, not semantic unexpectedness or actual dependency.
- Bulk threshold: >=30 ALL changed paths before extension filtering. Commit size median=3, p90=16, p95=24, p99=81. Threshold 30 excludes 98/2640 commits (3.71%); it is a provisional exploration threshold, not a proven optimal cutoff.
- Sensitivity variants: >=20 excludes 197 commits; >=50 excludes 50 commits. All three sets of pair scores are exported.
- File inclusion: source/config extensions explicitly listed in analyze.py; selected lockfiles, generated/build/vendor directories, declaration/minified/map files excluded. The generated-file detector is incomplete; configs remain included.
- Modules: apps/infra/packages use the first two path components; other paths use first directory; root files form '(root)'. Historical layouts are not reconciled.
- A/M/D and other changes all count as events. File creation, deletion, bulk moves, and reverts can create apparent coupling; retain statuses and inspect evidence.
- Rename handling: **not performed**. Exact paths are identities. --no-renames avoids blob-heavy history processing in this first pass. Treat moves as different historical paths. Do not write '-M tracking completed' in the proposal.
- Additions/deletions: **not collected**. Metadata-only history plus selected public diffs is sufficient for the current attributes; collect line counts only if the visual design needs them.

## C4. 예비 결과와 실제 근거

- Cross-module pairs: {m['cross_module_pairs']:,}.
- Pairs with >=3 non-bulk co-changes: {m['pairs_with_3_small_commit_cochanges']:,}; cross-module subset: {m['cross_module_pairs_with_3_small_commit_cochanges']}.
- Cross-module pairs additionally meeting filtered Jaccard >=0.15: {m['cross_module_candidates_min3_jaccard015']}; both paths still present at HEAD: {m['cross_module_candidates_both_paths_at_head']}.
- The counts above are descriptive counts, not statistical significance or bug/dependency counts.

{case_block(next(x for x in cases if x['case']=='judge_contract'))}

**사람이 읽은 diff의 관찰:** 2024-10-04의 d85d1e4e60dd에서 TypeScript 응답 DTO에 `output?: string`이 추가되고, Go 결과 구조체에 `json:"output"` 필드와 결과값 할당이 함께 추가되었다. 2024-08-20의 2e8aff62408a에서는 Go의 결과 코드 추가와 TypeScript 허용 범위 변경이 동반되었다. 서로 다른 언어/모듈의 응답 계약을 같이 변경한 사례로 해석할 수 있다. 누락된 수정이나 버그 발생을 입증한 것은 아니다. 5개 공동 변경 중 첫 3개 diff를 저장·검토했고 나머지 2개는 경로/메시지 메타데이터 확인 수준이다.

{case_block(next(x for x in cases if x['case']=='monitoring'))}

**diff 관찰:** 세 개의 비대량 커밋에서 모니터링 도입, 공통 환경변수명 변경, 인스턴스 식별자 추가가 두 언어에서 함께 나타났다. 3월~4월의 작업 집중과 2025년 대규모 아키텍처 변경을 구분할 수 있어 타임라인 시나리오에 적합하다. 정상적인 공통 운영 요구사항일 수 있으며 곧바로 설계 결함이라고 해석하지 않는다.

{case_block(next(x for x in cases if x['case']=='bulk_sensitive'))}

**해석:** 이 쌍은 raw Jaccard 0.800이지만 >=30-path 커밋을 제외하면 0.500으로 내려간다. 공유 커밋 8개 중 6개(75%)가 대량 커밋이며 기능 도입/되돌리기, 인프라 마이그레이션/되돌리기가 포함된다. 남은 2개 중 TLS 변경의 실제 diff에서도 두 구현의 동반 변경을 확인했다. 따라서 '거짓 관계'라고 단정하는 대신 '집계 정책과 되돌리기에 민감하며 검토할 관계'라고 표현한다. >=20을 제외하면 공유 사건이 0개가 되므로 임계값에 특히 민감하다.

## 제안서에 반영할 분석 흐름

1. 모듈 필터로 Backend–Iris를 선택한다.
2. 결과 응답 DTO–Go handler 쌍을 선택하고, 5개의 비대량 공동 변경을 확인한다.
3. 커밋 상세에서 output 필드의 양쪽 변경을 검토한다.
4. Backend–Plag의 AMQP 쌍으로 바꿔 raw/filtered 점수와 20/30/50 임계값 민감도를 비교한다.
5. 모니터링 쌍의 타임라인에서 특정 시기 집중을 확인한다.

이 셋은 데이터 기반 예비 관찰이다. 개발자가 직접 평가한 결과나 최종 인터페이스 사례 연구가 아니다. '숨겨진 실제 의존성 발견', '버그 예방 입증', '인과관계'는 주장하지 않는다.

## 남은 결정

- 경로 이동을 역사적 별개 항목으로 명시할지, 파일 identity를 추적할지 결정. 당장은 exact-path 범위로 제한하는 것이 단순하다.
- 앱 내부 모듈을 더 세분화할지 결정. 현재 module_a/module_b는 거친 운영 단위다.
- 소스/설정/테스트/생성 파일 구분을 화면 필터로 확장할지 결정.
- 최소 support, 기간, 대량 커밋 필터가 모든 시각화에 동일하게 적용되도록 설계.
- What 슬라이드에서는 실제 규모와 후보 쌍 선별 규칙을 함께 명시. 전체 수치를 그대로 화면에 모두 그릴 필요는 없다.
- 영어 7쪽 슬라이드, 두 페르소나, Task 3개, 상호작용 스케치는 별도 작성 필요.

## 검증 및 AI 사용

All {len(ps):,} pair intersections/unions and 20/30/50-threshold scores were recomputed from exported events; all {len(cs):,} commit path counts checked. {evidence_count} saved diff files checked for both paths and SHA. Details: data/verification.json.

AI assistance: Codex generated extraction/analysis/reporting code, executed it against a public Git snapshot, and inspected selected diffs to draft the observations. No synthetic observations were added. Student review of methodology, claims, and selected evidence is still required. No repository code was executed or modified.
'''
(ROOT/'C_분석결과.md').write_text(report,encoding='utf-8')
proposal=f'''# Verified facts for proposal slides

## Source and data abstraction

Theme: VIS + X (Software Engineering).
Source: https://github.com/skkuding/codedang ; branch main; snapshot `{m['head_sha']}`.
We extracted 2,640 reachable non-merge commits (2022-03-06 to 2026-10-27), yielding 21,946 commit–file events and 5,907 historical paths. After source/config filtering, 17,782 events and 4,321 paths remain. The primary table contains 36,381 unordered historical file-path pairs and {len(ps[0])} attributes. Each exported pair co-occurs at least once in a commit changing fewer than 30 paths; bulk-only pairs are excluded.

Dataset type: temporal multivariate network. Key: unordered (file_a, file_b), plus snapshot-local pair_id. Values: co-change count, Jaccard similarity, directory distance, bulk ratio, timestamps, and filtered scores. Exact paths are used; renames are not linked.

## Preliminary example

Backend TypeScript response DTO and Iris Go judge handler co-changed in 5 non-bulk commits (filtered Jaccard={float(judge['jaccard_no_bulk_30']):.3f}). In commit d85d1e4e60dd, both sides added the run-output field. This is observed cross-module coordination, not proof of an undiscovered dependency or defect.

## Motivation for evidence comparison

A Backend AMQP module and a Go producer have 8 shared commits and raw Jaccard=0.800. Excluding >=30-path commits leaves 2 shared commits and Jaccard=0.500. Six shared events are bulk commits, including feature introduction/revert and infrastructure migration/revert events. This motivates inspecting evidence under alternative filters rather than equating a high score with a strong dependency.

## Proposed research question

Which cross-module file pairs repeatedly change together, and how sensitive are these observed relationships to bulk-commit filters and time-window selection?

## AI disclosure draft

Codex assisted with Git metadata extraction, analysis scripting, selected-diff inspection, and drafting preliminary descriptions. All reported counts were computed from a pinned public repository snapshot. The final methodology and interpretations will be reviewed by the student.

These are proposal ingredients, not the final seven-slide PDF. Sources: pinned Git history; exact supporting SHAs in data/verified_case_evidence.json and saved diff excerpts in evidence/.
'''
(ROOT/'PROPOSAL_FACTS_EN.md').write_text(proposal,encoding='utf-8')
readme='''# Hidden Coupling — data preparation package

Start with **C_분석결과.md** (Korean results), then **PROPOSAL_FACTS_EN.md** (slide-ready facts) and **DATA_DICTIONARY.md**.

- data/commits.csv, file_changes.csv, file_pairs.csv: actual extracted dataset.
- data/candidate_pairs.csv: illustrative filtered shortlist, not the full primary dataset.
- data/metadata.json: frozen source SHA, extraction scope, counts and limitations.
- data/verified_case_evidence.json and evidence/*.diff: exact selected commit evidence.
- data/attribute_levels.json: complete observed nominal levels in primary table.
- data/verification.json: arithmetic/integrity verification results.
- analyze.py: standard-library Python extraction script; no repository code is executed.
- collect_evidence.py: saves selected public diffs (--repo selects your local clone).
- package_results.py: verifies tables and regenerates the summaries.

## Reproduce

```sh
git clone --filter=blob:none --no-checkout --single-branch --branch main https://github.com/skkuding/codedang.git codedang-history
python3 analyze.py --repo codedang-history --ref 2c853ab7da91d0dcfc70505e529eeb25a47ac0be
python3 collect_evidence.py --repo codedang-history
python3 package_results.py
```

The extraction command reads metadata without checking out source files. Evidence collection downloads only the selected file blobs as needed. This export used a clone whose main HEAD equaled the pinned SHA. The exact pinned commit must remain available in the clone. For a future snapshot, record its SHA and do not expect identical counts. Full history must be available (no shallow clone).

Current limitations: no rename identity tracking, no additions/deletions, no full PR discussion context, heuristic module labels and generated-file filtering. Add/delete/revert events count as changes. Stored diffs are public source excerpts for provenance; original repository licensing applies. This package is not a completed visualization or final report. AI assistance must be disclosed in the submitted project.
'''
(ROOT/'README.md').write_text(readme,encoding='utf-8')
zip_path=ROOT.parent/'Hidden_Coupling_C_Data_Package.zip'
with zipfile.ZipFile(zip_path,'w',zipfile.ZIP_DEFLATED) as z:
    for f in sorted(ROOT.rglob('*')):
        if f.is_file() and '__pycache__' not in f.parts:
            z.write(f,'hidden-coupling/'+str(f.relative_to(ROOT)))
print(json.dumps(verification,indent=2)); print('Report:',ROOT/'C_분석결과.md');print('ZIP:',zip_path,zip_path.stat().st_size,'bytes')
