# Hidden Coupling — C 단계 데이터 확보 및 예비 분석 결과

## 판단

실제 Git 데이터로 주제를 진행할 근거를 확보했다. 최소 100 items / 6 attributes를 만족하며, 서로 다른 모듈의 반복 공동 변경 사례와 대량 커밋에 민감한 사례를 모두 찾았다. 이것은 데이터 실현성 확인이며 시각화의 참신성이나 학회 수준의 기여를 검증한 결과는 아니다.

## C1. 저장소 및 범위

- Repository: https://github.com/skkuding/codedang
- Branch: `main`; pinned HEAD: `2c853ab7da91d0dcfc70505e529eeb25a47ac0be`
- Extraction: 2026-10-27T15:20:57.815283+00:00 (UTC; 2026-10-28 KST)
- Reachable commits: 2,640; non-merge: 2,640; excluded merge commits: 0.
- Committer date range: 2022-03-06T13:52:14+09:00 to 2026-10-27T11:40:51Z.
- Raw commit–file events: 21,946; distinct historical paths: 5,907.
- Included events: 17,782; included historical paths: 4,321.

## C2. 정형화된 결과

| File | Items | Notes |
|---|---:|---|
| commits.csv | 2,640 | Commit metadata, no author names/emails |
| file_changes.csv | 21,946 | Raw path events with inclusion flag |
| file_pairs.csv | 36,381 | Primary analysis items; 23 attributes |
| candidate_pairs.csv | 65 | Cross-module; >=3 non-bulk co-changes and filtered Jaccard >=0.15 |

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

- Cross-module pairs: 5,206.
- Pairs with >=3 non-bulk co-changes: 1,961; cross-module subset: 174.
- Cross-module pairs additionally meeting filtered Jaccard >=0.15: 65; both paths still present at HEAD: 28.
- The counts above are descriptive counts, not statistical significance or bug/dependency counts.

### judge_contract
- A: `apps/backend/apps/client/src/submission/class/judger-response.dto.ts`
- B: `apps/iris/src/handler/judge-handler.go`
- Raw: 5 shared commits; Jaccard 0.185.
- Excluding commits with >=30 changed paths: 5 shared commits; Jaccard 0.238.
- Directory distance: 9.

- [2e8aff62408a](https://github.com/skkuding/codedang/commit/2e8aff62408a228f7b16dccc6ce57190f484c7cc): fix(iris): handle-runtime-error-when-realtime-exceeded (9 paths; non-bulk)
- [4042b1ffd853](https://github.com/skkuding/codedang/commit/4042b1ffd853b8a97e4b7865e4a82fa0dec7bc1a): fix(iris): apply postgres loader (#2017) (29 paths; non-bulk)
- [d85d1e4e60dd](https://github.com/skkuding/codedang/commit/d85d1e4e60dd5ca05ed042d047e4cd68bfadd5af): feat(iris): pass run output when test submission (#2137) (5 paths; non-bulk)
- [4f5130c85d1a](https://github.com/skkuding/codedang/commit/4f5130c85d1a7ad84dff6e50ac95bfd373534712): feat(iris): improve judge result handling (#2294) (8 paths; non-bulk)
- [8fe5d3426819](https://github.com/skkuding/codedang/commit/8fe5d34268190a468b47806772cd069621d3649a): feat(be): add feature to stop(cancel) judging once submission not accepted on a testcase (#2739) (14 paths; non-bulk)

**사람이 읽은 diff의 관찰:** 2024-10-04의 d85d1e4e60dd에서 TypeScript 응답 DTO에 `output?: string`이 추가되고, Go 결과 구조체에 `json:"output"` 필드와 결과값 할당이 함께 추가되었다. 2024-08-20의 2e8aff62408a에서는 Go의 결과 코드 추가와 TypeScript 허용 범위 변경이 동반되었다. 서로 다른 언어/모듈의 응답 계약을 같이 변경한 사례로 해석할 수 있다. 누락된 수정이나 버그 발생을 입증한 것은 아니다. 5개 공동 변경 중 첫 3개 diff를 저장·검토했고 나머지 2개는 경로/메시지 메타데이터 확인 수준이다.

### monitoring
- A: `apps/backend/apps/admin/src/metric.ts`
- B: `apps/iris/src/observability/metric.go`
- Raw: 4 shared commits; Jaccard 0.571.
- Excluding commits with >=30 changed paths: 3 shared commits; Jaccard 0.500.
- Directory distance: 7.

- [4a586dd1f453](https://github.com/skkuding/codedang/commit/4a586dd1f45355f6434e9068f759b8a444ba5aac): feat(infra): add opentelemetry metric instrumentation (#1375) (10 paths; non-bulk)
- [3cde213231a4](https://github.com/skkuding/codedang/commit/3cde213231a405fbb5d7b914091415da3e9217bf): fix(infra): change otel_endpoint env name (#1574) (12 paths; non-bulk)
- [fbd90b662683](https://github.com/skkuding/codedang/commit/fbd90b662683f268371b5d2e2e36cb9698f49605): feat(infra): get ec2 instance id and send to monitoring system by using label (#1631) (5 paths; non-bulk)
- [0aa282dba05f](https://github.com/skkuding/codedang/commit/0aa282dba05f2d922e6dbf0239a067e1492c26fb): feat(infra): upgrade monitoring architecture (#2705) (50 paths; bulk)

**diff 관찰:** 세 개의 비대량 커밋에서 모니터링 도입, 공통 환경변수명 변경, 인스턴스 식별자 추가가 두 언어에서 함께 나타났다. 3월~4월의 작업 집중과 2025년 대규모 아키텍처 변경을 구분할 수 있어 타임라인 시나리오에 적합하다. 정상적인 공통 운영 요구사항일 수 있으며 곧바로 설계 결함이라고 해석하지 않는다.

### bulk_sensitive
- A: `apps/backend/libs/amqp/src/amqp.module.ts`
- B: `apps/plag/src/connector/rabbitmq/producer.go`
- Raw: 8 shared commits; Jaccard 0.800.
- Excluding commits with >=30 changed paths: 2 shared commits; Jaccard 0.500.
- Directory distance: 8.

- [e78e53f86d72](https://github.com/skkuding/codedang/commit/e78e53f86d729972446939bafa20a2b9ec927f4b): feat(be): create plagiarism check api (#2952) (77 paths; bulk)
- [a57efafeddc5](https://github.com/skkuding/codedang/commit/a57efafeddc5ed859c9a5d095a8df3eaec5d533a): revert(be): create plagiarism check api (#3263) (77 paths; bulk)
- [4a2eb92f3150](https://github.com/skkuding/codedang/commit/4a2eb92f3150237e9617a8f43d1a27f904ef67c0): feat(be): implement plagiarism check  (#3265) (77 paths; bulk)
- [59fb9516ec3a](https://github.com/skkuding/codedang/commit/59fb9516ec3ae974031d83c7cf016b4f2c847aab): feat(infra): add TLS encryption for RabbitMQ AMQP communication (#3445) (24 paths; non-bulk)
- [20ab054d2fa3](https://github.com/skkuding/codedang/commit/20ab054d2fa32acf011f97c07372f7f35d20504e): fix(infra): rabbitmq-tls-unify-insecure-skip-verify (#3595) (20 paths; non-bulk)
- [8472f0c38775](https://github.com/skkuding/codedang/commit/8472f0c38775a0d1ce016267c543b400fe7d9dc3): refactor(infra): migrate services ingress to gateway (#3695) (72 paths; bulk)
- [1a0580416502](https://github.com/skkuding/codedang/commit/1a0580416502037bb3934adcf54abb79e214da3d): revert: this reverts commit #3695 (#3714) (72 paths; bulk)
- [8f3974bbaa3a](https://github.com/skkuding/codedang/commit/8f3974bbaa3a6c45137d7a65ab9a459b9bd9fdd3): refactor(infra): migrate k8s ingress to gateway and config rabbitmq sync wave (#3744) (97 paths; bulk)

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

All 36,381 pair intersections/unions and 20/30/50-threshold scores were recomputed from exported events; all 2,640 commit path counts checked. 10 saved diff files checked for both paths and SHA. Details: data/verification.json.

AI assistance: Codex generated extraction/analysis/reporting code, executed it against a public Git snapshot, and inspected selected diffs to draft the observations. No synthetic observations were added. Student review of methodology, claims, and selected evidence is still required. No repository code was executed or modified.
