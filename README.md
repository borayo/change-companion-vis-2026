# Change Companion

D3.js visual analytics for inspecting historically related files before a code change.

- Interactive demo: https://borayo.github.io/change-companion-vis-2026/
- Static evidence/review page: https://borayo.github.io/change-companion-vis-2026/review.html
- Theme: VIS + X / Software Engineering

## Run locally

```sh
python3 run.py
# or: node server.mjs
```

No npm install required. The entire app and all code, diffs, PR text, and prior extracted data are bundled under `dist/`. Open through an HTTP server, not file://.

## Deploy

The `Deploy reviewed app to GitHub Pages` workflow is manual (`workflow_dispatch`). This keeps later source pushes from publishing unreviewed UI changes automatically. It publishes `dist/` using GitHub's official Pages actions. The demo does not depend on the author's computer or a runtime GitHub API.

## Evidence and scope

337 current backend TS files;56,616 current-file pairs;2,640 repository commits;21,946 file-change records. Pinned SHA2c853ab7da91d0dcfc70505e529eeb25a47ac0be; history ends2026-10-27. All original extracted packages are preserved under `dist/data/archive/`; the archive inventory lists hashes. The main reference comparison is restricted to the current backend files, not every historical repository path.

D / N / ? distinguish detected direct references, complete negative observations, and incomplete resolution. Co-change frequencies support inspection and do not establish mandatory edits or causal relationships. Exact first-parent and post-commit ASTs support method attribution; method names are not tracked through renames. PR text is original source material, not an AI causal explanation.

## Verification and research data

`npm test` runs data/metric checks. `scripts/research_metrics.mjs` produces descriptive JSON/CSV in `docs/research/`. UI validation of the public release is reported separately; older UI screenshots and obsolete browser reports are deliberately excluded. No participant study is claimed; the proposed4–6-person evaluation has not been performed.

## AI and third-party disclosure

Codex assisted extraction, processing, implementation, design revisions, debugging, verification, deployment setup and documentation. Original code, diffs and PR descriptions are archived public Codedang evidence. Source files and scripts mark AI assistance. Codedang MIT license is in `CODEDANG_LICENSE.txt`; D3 and TypeScript licenses are included with their vendor files. The former proposal used ImageGen-generated fictional portraits; this app does not use those portraits.


## Final polish attribution — 2026-12-01

Codex wrote/edited `dist/candidate-policy.js`, the targeted selection/rendering blocks in `dist/app.js`, folder de-emphasis in `dist/source-picker.js`, shortlist grouping/labels in `dist/landscape.js`, and the corresponding English landing/guide and responsive CSS in `dist/index.html` / `dist/styles.css`. The diamond/circle/connector comparison from the proposal, metrics, original evidence, URL-restored explicit cases and manual exclusions remain in place.

A selection now automatically opens a non-obvious N/? companion when available. If none exists, it falls back to another non-obvious candidate, then an expected companion. No retained A history or no eligible candidate produces a one-line recovery notice with Show all sizes. Automatic cases use the most recent retained shared/A-only event; an explicitly selected or URL-restored excluded case remains inspectable. Clear selection still clears B without immediately overriding that user action; the URL records this intentional cleared state.

Candidate rows show the most recent retained shared PR title, or its commit message; if only excluded shared history exists, the row explicitly says All history. Naming-based spec/test and sibling matches are folded by default while a selected B stays pinned outside the fold. Repository shortlists prioritize N pairs and offer an N-only toggle. Point labels are limited to three supported non-obvious relationships. Axes describe the fixed A and varying B candidates; an axis is not misleadingly renamed after one B while plotting other Bs.

No new per-candidate method aggregates were collected or inferred. Those summaries were not precomputed as A–B row data, so the optional row-level method feature was skipped. The existing historical Methods tab remains authoritative. Small method counts describe the observed archive, not necessary future edits. The proposed 4–6-person user evaluation has not been conducted; these checks are automated acceptance checks, not a human usability study.

Verification: 17 data/policy unit tests pass. An anonymous 1920×1080 browser run against generic static hosting checked root landing, view=repository without overview=1, search, Browse, point entry, folding, URL restoration, manual exclude/reset, no-history recovery, and unchanged 244/919,25/75→21/71,Methods3/0·3/0·1/4 results. No screenshots were taken. Backtest remains future work because a historical cutoff requires historical reference graphs, rather than the later snapshot graph.


## Final phased review — AI attribution

Work is on `codex/final-phased-review`. Tags `backup/deployed-2cd389c` and `backup/pre-phases-d22e43c` retain the requested original deployment and the latest pre-change deployment. Metrics and archived data are frozen.

Phase 1: Codex clarified deterministic default-B preference: first non-obvious N, otherwise first non-obvious ?, otherwise the first ranked candidate. This intentionally updates the selection-policy assertion; archived-count and method tests are unchanged. Automatic case selection uses latest retained commits, while explicit URL cases remain restorable. All entry points, empty-history recovery, sparse Browse styling, repository deep links and N-only filtering are regression checked.

### Final Phase 2 — candidate support cues (Codex-assisted)
Candidate rows retain the proposal's baseline diamond/current circle. A secondary thin line shows a Wilson 95% interval for current shared/A; it is descriptive, since commits are not independent Bernoulli trials. Shared <5 receives a low-support chip and reduced landscape opacity. PR titles and collapsed expected-companion grouping use existing archived data. No data were re-extracted. Modified: app.js, candidate-policy.js, landscape.js, styles.css.

### Final Phase 3 — method × candidate alternative (Codex-assisted)
The default remains List (DEFAULT_CANDIDATE_VIEW). Matrix replaces it in the same panel, using only archived methods and commit-file membership. Rows use retained commit sets, not summed hunk counts: top 10 methods by retained frequency, an expandable deduplicated Others union, and Unassigned/top-level (including uncovered events). A commit may contribute to multiple method rows. All changes retains baseline/current comparison. Below 8 retained A commits the view falls back to List. Cell selection pins B and matching cases, highlights its shared cohort in composition/timeline, and scrolls each local A diff to exact attributed changed lines. No method rename tracking or causal interpretation is claimed. Changed app.js/index.html/styles.css; added method-matrix.js.

### Final Phase 4 — filter rank sensitivity (Codex-assisted)
Filter impact switches between the existing Composition and a D3 Rank change view; no extra panel. The top ten candidates under the current filter (including the selected B) are ranked at <20/<30/<50/All, keeping period, support and manual exclusions fixed. Ranking includes expected companions, matching the existing V1 metric and archived RQ2. A separate EvidenceModel prevents mutation of the live filter. Lazy results are cached per A/settings/B. A missing eligible candidate produces a gap, not a fabricated rank. Added rank-change.js; updated app.js/index.html/styles.css.

Final Phase 4 validation: all entry-path and linked-view checks passed against the static dist server, with zero browser errors/404s. Seed ranks are 2 at <20 and 3 at <30; method cells reproduce 3/0, 3/0 and 1/4. New views reuse panel space; at 1920×1080 the timeline remains within the first viewport. List remains the default. No participant evaluation was conducted.

### Final Phase 5 — density and reading checks (Codex-assisted)
The existing 1920×1080 compact layout is retained; matrix/rank toggles do not add panels. The matrix temporarily widens the candidate column while keeping code visible. Scatter tooltips name both endpoints in each observed conditional-rate sentence; three supported non-obvious pairs are labelled. The default candidate view constant is DEFAULT_CANDIDATE_VIEW in method-matrix.js; insufficient-history fallback is always List even if this default is later changed.

Validation record: [docs/validation/final-phases.json](docs/validation/final-phases.json). Backup tags: `backup/deployed-2cd389c` (requested deployment) and `backup/pre-phases-d22e43c` (latest pre-change deployment). Work was isolated on `codex/final-phased-review`, with a passing checkpoint before advancing each phase.

## Calibration and declutter pass — AI attribution (Claude, 2026-12-01)

Claude wrote `dist/calibration.js` (time-split calibration of the shared/A rate: commits before the 60 % quantile give the past rate, later commits give the observed rate; isotonic fit over five pooled bins; browser-only, no new data), its two tests in `tests/evidence.test.mjs`, the "≈ expected later" cues in the candidate list and Matrix, the calibration chart/table in *Data & method*, and the layout layer appended to `dist/styles.css` (one-screen grid, overflow menu, Filter impact moved beside the timeline, Matrix as the default candidate view). Codex-authored metrics, data and evidence code are unchanged; the 25/75 → 21/71 case and the 919 / 244 pair counts are still asserted by the test suite.

Finding recorded in the interface: the ranking by past rate holds, but high past rates overstate later co-change (past 80–100 % → later ≈ 54 % at the <30-path filter; 211 directional pairs, split 2025-03-19). One repository, dependent commits: descriptive only.
