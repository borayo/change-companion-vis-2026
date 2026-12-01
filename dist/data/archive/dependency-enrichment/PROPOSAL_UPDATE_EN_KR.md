# Proposal update after actual collection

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
