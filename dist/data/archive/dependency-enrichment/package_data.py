import csv,json,pathlib,zipfile,hashlib,collections,shutil
R=pathlib.Path(__file__).resolve().parent;D=R/'data';H=R.parent/'hidden-coupling'/'data'
meta=json.loads((D/'metadata.json').read_text());s=json.loads((D/'integration_summary.json').read_text());v=json.loads((D/'verification.json').read_text())
assert v['passed']
refs=json.loads((D/'references.json').read_text());cases=json.loads((D/'inspected_cases.json').read_text())
report='''# 코드 직접 참조 + 공동 변경 데이터 추가 수집 결과

## 수집한 내용

기존 Codedang Git 데이터와 동일한 스냅샷 `2c853ab7da91d0dcfc70505e529eeb25a47ac0be`에서 백엔드 TypeScript 파일을 추가 분석했습니다. 저장소 코드는 실행하지 않고 TypeScript 5.9.3 Compiler API로 소스를 읽었습니다.

| 항목 | 결과 |
|---|---:|
| 분석한 백엔드 TypeScript 파일 | 337 |
| 구문 오류 없이 파싱한 파일 | 337 |
| import문으로 연결된 서로 다른 방향성 파일 관계 | 796 |
| 재내보내기·동적 import 등을 포함한 방향성 직접 모듈 참조 관계 | 857 |
| 원문 참조 구문 | 1,754 |
| 저장소 내부 파일로 해결한 참조 구문 | 858 |
| 외부 패키지 참조 구문 | 815 |
| Node 내장 모듈 참조 구문 | 20 |
| 대상이 없는 생성 코드 참조 구문 | 61 |
| 내부 참조 해결이 완전한 파일 | 281 |
| 생성 코드 참조 때문에 일부 미해결인 파일 | 56 |
| 백엔드의 전체 비교 파일 쌍 | 56,616 |
| 기존 36,381개 파일 쌍 중 수치를 재계산해 대조한 백엔드 쌍 | 1,876 |

337개 파일의 모든 서로 다른 쌍을 만들었기 때문에 공동 변경 0건인 쌍도 포함합니다. 이전 파일 쌍 데이터는 ‘30개 미만 경로 변경 커밋에서 한 번 이상 함께 등장’ 조건이 있었으므로 두 데이터의 모집단은 다릅니다. 비교표의 `original_pair_id`로 기존 데이터와의 교집합을 식별합니다.

## 제안서에 사용할 실제 사례

### 1. 현재 직접 참조가 있고 공동 변경도 반복된 관계

- `apps/backend/apps/admin/src/contest/contest.resolver.ts`
- `apps/backend/apps/admin/src/contest/contest.service.ts`
- resolver의 36번째 줄: `import { ContestService } from './contest.service'`
- 전체 공동 변경 36건, 변경 경로 30개 이상인 커밋 제외 후 31건.
- 단, 확인한 작은 커밋에는 주석 동시 보완이나 guard 변경과 로그 삭제가 섞인 사례도 있습니다. 직접 참조 및 공동 변경이 있다고 모든 사건이 필수 동반 수정인 것은 아닙니다.

### 2. 현재 직접 참조는 관측되지 않지만 공동 변경이 반복된 관계

- `apps/backend/apps/client/src/contest/contest.service.ts`
- `apps/backend/prisma/seed.ts`
- 현재 분석한 직접 참조 그래프에서 두 파일 사이의 직접 참조는 없습니다. 두 파일 모두 미해결 내부 참조가 없는 범위입니다.
- 전체 공동 변경 25건, 변경 경로 30개 이상인 커밋 제외 후 21건.
- `4c8ad33f14e2`는 이 두 파일만 변경한 커밋입니다. 서비스의 통계 쿼리에 대회 시작/종료 시각 필터를 추가했고, seed에서는 제출 생성 시각을 대회 기간에 맞추고 데이터를 보완했습니다.
- 해석: 코드에서 직접 연결되지 않은 파일도 같은 기능의 동작과 데이터 준비를 위해 함께 검토할 후보가 될 수 있습니다. 이 한 사례로 모든 공동 변경의 원인을 확정하거나 현재 수정 의무를 주장하지 않습니다.
- 원문: https://github.com/skkuding/codedang/commit/4c8ad33f14e2f0c1cb9f1278e67856a3e80a0451

### 3. 현재 직접 참조가 있지만 기록상 공동 변경은 없는 관계

- `apps/backend/apps/admin/src/announcement/announcement.service.spec.ts`
- `apps/backend/libs/prisma/src/index.ts`
- spec 파일의 4번째 줄에서 `@libs/prisma`를 import하며, tsconfig 별칭에 따라 위 index.ts로 해결됩니다.
- 관측한 정확한 경로 이력에서 공동 변경 0건.
- 해석: import와 공동 변경은 다른 정보를 제공합니다. index.ts는 재내보내기 파일이므로 실제 구현 파일까지의 간접 관계와 혼동하지 않아야 합니다. 현재 import가 과거 전체 기간에도 존재했는지는 분석하지 않았습니다.

## 이제 가능한 분석 질문

1. 선택한 파일이 현재 직접 참조하는 파일과 과거 공동 변경된 파일은 어떻게 겹치는가?
2. 직접 참조가 관측되지 않는 후보 중 대규모 커밋을 제외해도 공동 변경이 반복되는 것은 무엇인가?
3. 후보의 관계는 어떤 커밋과 변경 내용으로 설명할 수 있는가?
4. 직접 참조가 있어도 공동 변경이 드문 경우, import 경로·재내보내기·역사적 시점 차이를 어떻게 해석해야 하는가?

## 범위와 해석

- 이번 정적 분석은 **현재 스냅샷의 `apps/backend/**/*.ts`**에 한정됩니다. 프런트엔드, Go, Python, 서비스 간 통신 관계는 이 분석 범위 밖입니다. 기존 AMQP(TypeScript)–Plag(Go) 사례는 이 데이터만으로 ‘직접 의존성 없음’이라고 분류할 수 없습니다.
- 수집한 것은 **직접적인 구문상 모듈 참조**입니다. import문 796개 관계와 전체 직접 모듈 참조 857개 관계를 구분합니다. 재내보내기와 동적 import도 별도 유형으로 보존했습니다.
- 61개 미해결 참조는 모두 `@generated` 또는 `@admin/@generated`이며 대상 생성 코드가 고정 스냅샷에 없습니다. 생성 코드를 만들기 위해 빌드나 DB 명령을 실행하지 않았습니다.
- ‘직접 참조 미관측’은 ‘의존성 없음’이 아닙니다. 공통 DB, 메시지, 설정, 함수 호출, 서비스 간 규약은 완전 분석하지 않았습니다.
- 타입 전용 문법을 표시하지만, 일반 import 문법이 실제 런타임에 남는지는 판단하지 않습니다.
- graph_hops는 추출한 구문 참조 그래프의 최단 거리입니다. 재내보내기 파일의 모든 export가 특정 import에서 사용된다는 의미가 아니며 런타임 영향 범위를 보장하지 않습니다.
- 정적 그래프는 현재 시점, 공동 변경은 전체 과거 기록입니다. 과거 각 시점의 의존성을 재구축한 데이터가 아닙니다.
- 파일 이름 변경을 추적하지 않은 정확한 경로 기준입니다. 공동 변경·직접 참조가 미래의 필수 수정을 보장하지 않습니다.

## 파일 안내

| 파일 | 용도 |
|---|---|
| `data/import_edges.csv` | 방향이 있는 직접 모듈 참조 857개와 유형/근거 ID |
| `data/import_references.csv` | 외부·미해결을 포함한 원문 참조 1,754건, 원문 줄과 GitHub 링크 |
| `data/file_coverage.csv` | 파일 337개의 파싱·참조 해결 범위 |
| `data/unresolved_references.csv` | 해결하지 못한 생성 코드 참조 61건 |
| `data/backend_pair_comparison.csv` | 전체 백엔드 쌍 56,616개, 정적 관계 및 공동 변경·조건부 비율 |
| `data/active_backend_pairs.csv` | 직접 참조나 공동 변경이 하나라도 있는 15,330개 쌍 |
| `data/historical_pairs_enriched.csv` | 기존 36,381개 쌍에 정적 분석 상태 추가 |
| `data/inspected_cases.json` | 실제로 선택해 diff를 확보한 3가지 비교 사례 |
| `evidence/*.diff` | 선택한 커밋 4건의 원문 diff |
| `data/verification.json` | 파일·해결 경로·기존 수치의 검증 결과 |
| `DATA_DICTIONARY.md` | 열의 의미와 결측/범위 처리 |
| `PROPOSAL_UPDATE_EN_KR.md` | 제안서에 반영할 수 있는 영문·한국어 문구 |

## 검증

- 텍스트 파일 363개의 Git blob 해시가 고정 커밋의 트리와 일치했습니다.
- 내부 참조 구문 858건의 경로를 별도 상대 경로/별칭 해석기로 대조했습니다.
- 1,754건의 원문 참조가 기록한 줄에 존재함을 확인했습니다.
- 기존 데이터와 겹치는 1,876쌍의 건수·Jaccard·세 가지 필터 결과를 원시 커밋 사건에서 재계산하여 대조했습니다.
- 전체 56,616쌍의 분류 합계를 검증했습니다.

AI 사용: Codex가 수집·분석·검증·설명 작성 코드를 작성했습니다. 학생이 사례 해석과 제안서의 최종 표현을 검토해야 합니다.
'''
(R/'수집결과_한국어.md').write_text(report)
readme='''# Change Companion: dependency enrichment

Pinned repository: https://github.com/skkuding/codedang/tree/2c853ab7da91d0dcfc70505e529eeb25a47ac0be

Read `수집결과_한국어.md` for the findings and `DATA_DICTIONARY.md` for fields. Scope: 337 current backend TypeScript files. This is direct syntactic module-reference extraction plus an exact-path historical co-change join, not complete dependency or impact analysis.

## Reproduction

The ZIP includes the pinned text snapshot and a fixed TypeScript 5.9.3 parser with its license. No repository scripts need execution. Node.js and Python 3 standard library are sufficient.

1. `node collect_imports.cjs`
2. `python3 integrate_history.py`

For step 2, the script reads the previous history package from `../hidden-coupling/data`. In this ZIP those inputs are also included in `history_inputs/`. To rerun from the ZIP alone, change the `H=...` assignment in integrate_history.py to `H=ROOT/'history_inputs'`.

`verify_extraction.py` checks the extracted targets independently and compares original pair scores. Its blob-identity check expects the original Git clone at `/private/tmp/hidden-coupling-codedang`. This validation was executed during collection. `collect_case_evidence.py` likewise expects that clone and may fetch public historical blobs. Four inspected diffs are already included.

No repository module, tests, builds, generators or configuration scripts were executed. Only source text and static JSON configuration were read. Third-party compiler provenance is in `vendor/typescript_provenance.json`.

## Authoritative method references

- Microsoft TypeScript Compiler API: https://github.com/microsoft/TypeScript/wiki/Using-the-Compiler-API
- TypeScript module resolution and paths: https://www.typescriptlang.org/docs/handbook/modules/reference.html

AI disclosure: Codex wrote extraction, integration, validation and documentation. No user study or interface implementation is claimed.
'''
(R/'README.md').write_text(readme)
proposal='''# Proposal update after actual collection

## Problem (English)

When modifying a file, I repeatedly had to identify other files that might need coordinated updates. The starting file is known, but related changes can involve files without a direct import connection. Developers need to inspect both code references and historical changes to decide which files warrant attention.

## Goal (English)

Help developers explore direct module references alongside historical co-changes, compare how the historical evidence changes under filters, and inspect the underlying commits before deciding which files to review.

## What has actually been collected (English)

We parsed 337 backend TypeScript files at a pinned Codedang snapshot. The extraction identified 796 directed import-declaration relationships, or 857 directed module-reference relationships when reexports and dynamic imports are included. We joined this graph with Git history to compare all 56,616 unordered backend file pairs. Unresolved generated-code references and files outside the scope remain explicit unknowns.

## Suggested How adjustment (planned, not implemented)

The candidate view can distinguish a detected direct reference from historical co-change without a detected direct reference. Unknowns receive a separate mark. Candidate selection links to a filter comparison and commit evidence view. The system must preserve rates and support counts, and distinguish current static structure from historical evidence.

## 한국어

문제: 개발 중 하나의 파일을 수정할 때 함께 수정할 필요가 있는 다른 파일을 반복해서 찾아야 했다. 수정 시작점은 알고 있지만, 직접 import하지 않는 파일도 같은 작업과 관련될 수 있다. 개발자는 코드 참조와 과거 변경 기록을 함께 확인하여 검토할 파일을 판단할 필요가 있다.

목표: 직접 모듈 참조와 과거 공동 변경을 함께 탐색하고, 필터에 따른 근거의 변화를 비교하며, 실제 커밋을 확인해 검토 대상을 판단하도록 돕는다.

실제 수집: 백엔드 TypeScript 337개 파일, 방향성 import 관계 796개, 재내보내기·동적 import 등을 포함한 방향성 모듈 참조 관계 857개를 추출했다. Git 기록과 결합한 전체 백엔드 파일 쌍 56,616개를 비교할 수 있다. 생성 코드 미해결 및 범위 밖 파일은 알 수 없음으로 남긴다.

How 수정안은 설계 계획이다. 후보를 현재 직접 참조와 과거 공동 변경 여부에 따라 구분하고, 미해결·범위 밖을 별도 표시한다. 선택한 후보의 필터 비교와 커밋 근거를 연동한다. 현재 구조와 과거 이력을 같은 시점의 증거로 혼동하지 않는다.
'''
(R/'PROPOSAL_UPDATE_EN_KR.md').write_text(proposal)
# Machine-readable file schemas, including actual finite nominal levels.
schemas={};md=['# Data dictionary','',
'Current snapshot: 2c853ab7da91d0dcfc70505e529eeb25a47ac0be. Paths use repository-relative forward slashes. A directed edge points from the importing/reexporting file to the literal resolved module file. Pair A/B are lexicographically ordered, never a causal ordering.','',
'Blank CSV cells mean unknown/not applicable or no original pair ID, depending on field. They never mean numerical zero. Booleans are True/False, unknown is blank. JSON uses native booleans/null.','',
'## Static statuses','',
'- direct_module_reference_detected: at least one direction has a resolved direct syntax reference. Other unresolved references may still exist.',
'- no_direct_reference_detected_in_analyzed_scope: both files parsed and all internal module references resolved, but no direct edge between them.',
'- no_direct_reference_detected_but_resolution_incomplete: no direct edge detected, but generated or unresolved internal references prevent a complete negative conclusion.',
'- outside_analyzed_backend_ts: one or both exact paths are outside the current analyzed TS files. This includes historical paths no longer at the pinned HEAD.',
'- parse_incomplete: reserved for syntax errors; zero such files in this extraction.','',
'## Core semantics','',
'| Field or family | Meaning |','|---|---|',
'| source_file, target_file | Directional reference source and resolved target. Nominal path identifiers, unordered. |',
'| file_a, file_b | Lexicographically ordered pair, composite key. |',
'| reference_id, edge_id, comparison_id | Extraction-local nominal keys. |',
'| module_specifier | Literal source module string, such as ./contest.service or @libs/prisma. |',
'| syntax_kind | import_declaration / reexport_declaration / dynamic_import etc. |',
'| type_only, all_type_only | Explicit type-only syntax. False does not prove runtime emission. |',
'| has_import_declaration, has_reexport, has_dynamic_import | Which source syntax categories form an edge. |',
'| source_text, line, column, source_url | Original syntax with 1-based source coordinates and pinned GitHub link. |',
'| target_is_barrel | Filename index.ts. A useful structural hint, not proof of reexport contents. |',
'| internal_resolution_complete | No parse error or unresolved internal/computed reference in this source. External packages remain outside the file graph. |',
'| static_a_to_b, static_b_to_a | 1 detected, 0 absent within complete analyzed source coverage, blank unknown/outside. |',
'| a_imports_b, b_imports_a | Specifically import_declaration detected, excluding pure reexport edges. Unknown remains blank. |',
'| a_reexports_b, b_reexports_a | Specifically reexport_declaration detected. |',
'| a_to_b_graph_hops, b_to_a_graph_hops | Shortest directed path in extracted syntax graph. Blank means no observed path or outside scope, not no semantic dependency. |',
'| count_a, count_b, cochange_count | Historical counts from exact paths. Ratio scale, increasing. |',
'| rate_b_given_a, rate_a_given_b | Shared/A and shared/B counts under identical settings. [0,1], ratio, increasing. Empty denominator is blank. |',
'| *_lt20, *_lt30, *_lt50 | Recompute numerator AND denominator after retaining commits with fewer than 20/30/50 ALL changed paths. |',
'| jaccard* | Shared/union under the corresponding setting, [0,1]. Empty union is blank. |',
'| first_shared, last_shared | First/last shared committer timestamp. Temporal interval, chronological. No shared event is blank. |',
'| original_pair_id | ID in prior threshold-selected 36,381-pair universe. Blank means not in that prior universe. |',
'| submodule_a, submodule_b | Two path components below apps/backend, e.g. apps/client, apps/admin, libs/amqp. |','',
'Counts and graph distances use ratio scales with increasing order. IDs, paths, statuses, flags and syntax kinds are nominal and unordered. Generated lists in schema_levels.json give exhaustive observed nominal levels and numerical ranges. Historical columns retained in historical_pairs_enriched.csv use the definitions in history_inputs/DATA_DICTIONARY.md.','',
'## Scope of the comparison universe','',
'backend_pair_comparison.csv contains all 337 choose 2=56,616 current backend pairs. Historical evidence is derived from the prior raw event export (2,640 commits), including pairs that co-occur only in bulk commits. The prior threshold-selected universe differs. active_backend_pairs.csv is a convenience subset with at least one direct reference or at least one historical co-change.','',
'Current references plus historical co-change do not reconstruct historical dependencies or predict mandatory edits. Full program call graphs, symbol-specific barrel expansion, runtime message channels and database dependencies are not extracted.']
for name in ['import_edges.csv','import_references.csv','file_coverage.csv','backend_pair_comparison.csv','historical_pairs_enriched.csv']:
 rows=list(csv.DictReader((D/name).open(encoding='utf-8-sig')));schema={}
 for k in rows[0]:
  vals={x[k] for x in rows};nonempty=vals-{''};nums=[]
  nominal=k in {'line','column','static_a_to_b','static_b_to_a','cross_module','file_a_exists_at_head','file_b_exists_at_head'} or not nonempty
  if not nominal:
   try:nums=[float(x) for x in nonempty]
   except ValueError:nominal=True
  if nominal:schema[k]={'type':'nominal' if k not in {'line','column'} else 'quantitative_identifier_coordinate','ordering':'none' if k not in {'line','column'} else 'increasing','observed_levels':sorted(nonempty),'has_blank':'' in vals}
  else:schema[k]={'type':'quantitative_ratio','ordering':'increasing','observed_min':min(nums),'observed_max':max(nums),'has_blank':'' in vals}
  if k in {'first_shared','last_shared','first_seen','last_seen'}:schema[k]={'type':'temporal_interval','ordering':'chronological','observed_levels':sorted(nonempty),'has_blank':'' in vals}
 schemas[name]={'rows':len(rows),'attributes':len(rows[0]),'columns':schema}
(D/'schema_levels.json').write_text(json.dumps(schemas,ensure_ascii=False,indent=2))
(R/'DATA_DICTIONARY.md').write_text('\n'.join(md))
# Portable package: snapshot + parser + original history inputs for reproducibility.
HI=R/'history_inputs';HI.mkdir(exist_ok=True)
for name in ['commits.csv','file_changes.csv','file_pairs.csv','metadata.json']:shutil.copy2(H/name,HI/name)
shutil.copy2(H.parent/'DATA_DICTIONARY.md',HI/'DATA_DICTIONARY.md')
# Record the analytical interpretation of the selected diff without auto-generating a causal label.
case_note={'commit':'4c8ad33f14e2f0c1cb9f1278e67856a3e80a0451','observations':['ContestService passes contest.startTime/endTime into getProblemDistribution.','getProblemDistribution filters submission.createTime by those bounds.','seed.ts adds/changes createTime values and seed submissions.'],'interpretation':'This supplies an inspectable example of coordinated service/data changes without a current direct module reference. Relevance to a new edit requires human judgment.'}
(D/'case_interpretation.json').write_text(json.dumps(case_note,indent=2))
# Adjust scripts in a separate portable folder rather than changing the executed analysis sources.
portable=R/'portable_scripts';portable.mkdir(exist_ok=True)
for name in ['collect_imports.cjs','integrate_history.py','collect_case_evidence.py','verify_extraction.py']:
 txt=(R/name).read_text()
 if name=='integrate_history.py':txt=txt.replace("H=ROOT.parent/'hidden-coupling'/'data'","H=ROOT/'history_inputs'")
 (portable/name).write_text(txt)
readme=(R/'README.md').read_text().replace("For step 2, the script reads the previous history package from `../hidden-coupling/data`. In this ZIP those inputs are also included in `history_inputs/`. To rerun from the ZIP alone, change the `H=...` assignment in integrate_history.py to `H=ROOT/'history_inputs'`.","The ZIP copy of integrate_history.py reads the included original history from history_inputs/. The executed workspace copy retains the original sibling-package path.")
(R/'README.md').write_text(readme)
zip_path=R.parent/'Change_Companion_Dependency_Data.zip'
with zipfile.ZipFile(zip_path,'w',zipfile.ZIP_DEFLATED) as z:
 for base in ['data','evidence','snapshot','vendor','history_inputs']:
  for p in sorted((R/base).rglob('*')):
   if p.is_file():z.write(p,str(p.relative_to(R)))
 for name in ['README.md','수집결과_한국어.md','DATA_DICTIONARY.md','PROPOSAL_UPDATE_EN_KR.md','snapshot_manifest.json','CODEDANG_LICENSE.txt']:z.write(R/name,name)
 for p in portable.iterdir():z.write(p,p.name)
with zipfile.ZipFile(zip_path) as z:assert z.testzip() is None
print('Package',zip_path,'bytes',zip_path.stat().st_size)
print('Comparison attributes',schemas['backend_pair_comparison.csv']['attributes'])
