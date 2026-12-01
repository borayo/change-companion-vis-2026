# Verified facts for proposal slides

## Source and data abstraction

Theme: VIS + X (Software Engineering).
Source: https://github.com/skkuding/codedang ; branch main; snapshot `2c853ab7da91d0dcfc70505e529eeb25a47ac0be`.
We extracted 2,640 reachable non-merge commits (2022-03-06 to 2026-10-27), yielding 21,946 commit–file events and 5,907 historical paths. After source/config filtering, 17,782 events and 4,321 paths remain. The primary table contains 36,381 unordered historical file-path pairs and 23 attributes. Each exported pair co-occurs at least once in a commit changing fewer than 30 paths; bulk-only pairs are excluded.

Dataset type: temporal multivariate network. Key: unordered (file_a, file_b), plus snapshot-local pair_id. Values: co-change count, Jaccard similarity, directory distance, bulk ratio, timestamps, and filtered scores. Exact paths are used; renames are not linked.

## Preliminary example

Backend TypeScript response DTO and Iris Go judge handler co-changed in 5 non-bulk commits (filtered Jaccard=0.238). In commit d85d1e4e60dd, both sides added the run-output field. This is observed cross-module coordination, not proof of an undiscovered dependency or defect.

## Motivation for evidence comparison

A Backend AMQP module and a Go producer have 8 shared commits and raw Jaccard=0.800. Excluding >=30-path commits leaves 2 shared commits and Jaccard=0.500. Six shared events are bulk commits, including feature introduction/revert and infrastructure migration/revert events. This motivates inspecting evidence under alternative filters rather than equating a high score with a strong dependency.

## Proposed research question

Which cross-module file pairs repeatedly change together, and how sensitive are these observed relationships to bulk-commit filters and time-window selection?

## AI disclosure draft

Codex assisted with Git metadata extraction, analysis scripting, selected-diff inspection, and drafting preliminary descriptions. All reported counts were computed from a pinned public repository snapshot. The final methodology and interpretations will be reviewed by the student.

These are proposal ingredients, not the final seven-slide PDF. Sources: pinned Git history; exact supporting SHAs in data/verified_case_evidence.json and saved diff excerpts in evidence/.
