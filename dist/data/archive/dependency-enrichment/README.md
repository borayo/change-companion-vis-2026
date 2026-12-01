# Change Companion: dependency enrichment

Pinned repository: https://github.com/skkuding/codedang/tree/2c853ab7da91d0dcfc70505e529eeb25a47ac0be

Read `수집결과_한국어.md` for the findings and `DATA_DICTIONARY.md` for fields. Scope: 337 current backend TypeScript files. This is direct syntactic module-reference extraction plus an exact-path historical co-change join, not complete dependency or impact analysis.

## Reproduction

The ZIP includes the pinned text snapshot and a fixed TypeScript 5.9.3 parser with its license. No repository scripts need execution. Node.js and Python 3 standard library are sufficient.

1. `node collect_imports.cjs`
2. `python3 integrate_history.py`

The ZIP copy of integrate_history.py reads the included original history from history_inputs/. The executed workspace copy retains the original sibling-package path.

`verify_extraction.py` checks the extracted targets independently and compares original pair scores. Its blob-identity check expects the original Git clone at `/private/tmp/hidden-coupling-codedang`. This validation was executed during collection. `collect_case_evidence.py` likewise expects that clone and may fetch public historical blobs. Four inspected diffs are already included.

No repository module, tests, builds, generators or configuration scripts were executed. Only source text and static JSON configuration were read. Third-party compiler provenance is in `vendor/typescript_provenance.json`.

## Authoritative method references

- Microsoft TypeScript Compiler API: https://github.com/microsoft/TypeScript/wiki/Using-the-Compiler-API
- TypeScript module resolution and paths: https://www.typescriptlang.org/docs/handbook/modules/reference.html

AI disclosure: Codex wrote extraction, integration, validation and documentation. No user study or interface implementation is claimed.
