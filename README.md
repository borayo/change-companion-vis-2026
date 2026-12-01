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
