# Hidden Coupling — data preparation package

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
