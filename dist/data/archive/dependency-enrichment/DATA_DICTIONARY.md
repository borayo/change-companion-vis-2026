# Data dictionary

Current snapshot: 2c853ab7da91d0dcfc70505e529eeb25a47ac0be. Paths use repository-relative forward slashes. A directed edge points from the importing/reexporting file to the literal resolved module file. Pair A/B are lexicographically ordered, never a causal ordering.

Blank CSV cells mean unknown/not applicable or no original pair ID, depending on field. They never mean numerical zero. Booleans are True/False, unknown is blank. JSON uses native booleans/null.

## Static statuses

- direct_module_reference_detected: at least one direction has a resolved direct syntax reference. Other unresolved references may still exist.
- no_direct_reference_detected_in_analyzed_scope: both files parsed and all internal module references resolved, but no direct edge between them.
- no_direct_reference_detected_but_resolution_incomplete: no direct edge detected, but generated or unresolved internal references prevent a complete negative conclusion.
- outside_analyzed_backend_ts: one or both exact paths are outside the current analyzed TS files. This includes historical paths no longer at the pinned HEAD.
- parse_incomplete: reserved for syntax errors; zero such files in this extraction.

## Core semantics

| Field or family | Meaning |
|---|---|
| source_file, target_file | Directional reference source and resolved target. Nominal path identifiers, unordered. |
| file_a, file_b | Lexicographically ordered pair, composite key. |
| reference_id, edge_id, comparison_id | Extraction-local nominal keys. |
| module_specifier | Literal source module string, such as ./contest.service or @libs/prisma. |
| syntax_kind | import_declaration / reexport_declaration / dynamic_import etc. |
| type_only, all_type_only | Explicit type-only syntax. False does not prove runtime emission. |
| has_import_declaration, has_reexport, has_dynamic_import | Which source syntax categories form an edge. |
| source_text, line, column, source_url | Original syntax with 1-based source coordinates and pinned GitHub link. |
| target_is_barrel | Filename index.ts. A useful structural hint, not proof of reexport contents. |
| internal_resolution_complete | No parse error or unresolved internal/computed reference in this source. External packages remain outside the file graph. |
| static_a_to_b, static_b_to_a | 1 detected, 0 absent within complete analyzed source coverage, blank unknown/outside. |
| a_imports_b, b_imports_a | Specifically import_declaration detected, excluding pure reexport edges. Unknown remains blank. |
| a_reexports_b, b_reexports_a | Specifically reexport_declaration detected. |
| a_to_b_graph_hops, b_to_a_graph_hops | Shortest directed path in extracted syntax graph. Blank means no observed path or outside scope, not no semantic dependency. |
| count_a, count_b, cochange_count | Historical counts from exact paths. Ratio scale, increasing. |
| rate_b_given_a, rate_a_given_b | Shared/A and shared/B counts under identical settings. [0,1], ratio, increasing. Empty denominator is blank. |
| *_lt20, *_lt30, *_lt50 | Recompute numerator AND denominator after retaining commits with fewer than 20/30/50 ALL changed paths. |
| jaccard* | Shared/union under the corresponding setting, [0,1]. Empty union is blank. |
| first_shared, last_shared | First/last shared committer timestamp. Temporal interval, chronological. No shared event is blank. |
| original_pair_id | ID in prior threshold-selected 36,381-pair universe. Blank means not in that prior universe. |
| submodule_a, submodule_b | Two path components below apps/backend, e.g. apps/client, apps/admin, libs/amqp. |

Counts and graph distances use ratio scales with increasing order. IDs, paths, statuses, flags and syntax kinds are nominal and unordered. Generated lists in schema_levels.json give exhaustive observed nominal levels and numerical ranges. Historical columns retained in historical_pairs_enriched.csv use the definitions in history_inputs/DATA_DICTIONARY.md.

## Scope of the comparison universe

backend_pair_comparison.csv contains all 337 choose 2=56,616 current backend pairs. Historical evidence is derived from the prior raw event export (2,640 commits), including pairs that co-occur only in bulk commits. The prior threshold-selected universe differs. active_backend_pairs.csv is a convenience subset with at least one direct reference or at least one historical co-change.

Current references plus historical co-change do not reconstruct historical dependencies or predict mandatory edits. Full program call graphs, symbol-specific barrel expansion, runtime message channels and database dependencies are not extracted.