# 데이터 사전 / Data abstraction

Primary items: 36,381 unordered historical file-path pairs. File-pair table: 23 attributes.
Dataset type: temporal multivariate network; files are nodes, observed co-change pairs are edges, commits are events.

| Attribute | Key/value | Type | Meaning / observed range |
|---|---|---|---|
| file_a | Key component | Nominal | No intrinsic order; complete levels in attribute_levels.json; 3,037 levels |
| file_b | Key component | Nominal | No intrinsic order; complete levels in attribute_levels.json; 3,006 levels |
| module_a | Value | Nominal | No intrinsic order; complete levels in attribute_levels.json; 32 levels |
| module_b | Value | Nominal | No intrinsic order; complete levels in attribute_levels.json; 32 levels |
| module_pair | Value | Nominal | No intrinsic order; complete levels in attribute_levels.json; 168 levels |
| cross_module | Value | Nominal | Nominal binary flag: 0=false, 1=true; no intrinsic order; 2 levels |
| structural_distance | Value | Quantitative, ratio | Directory tree edge distance; larger = farther; not dependency distance; observed [0, 21]; increasing numeric order |
| cochange_count | Value | Quantitative, ratio | Number of commits changing both paths; observed [1, 75]; increasing numeric order |
| count_a | Value | Quantitative, ratio | Number of commits changing A; observed [1, 145]; increasing numeric order |
| count_b | Value | Quantitative, ratio | Number of commits changing B; observed [1, 145]; increasing numeric order |
| jaccard | Value | Quantitative, ratio | Intersection / union of commit sets; observed [0.0052356, 1]; increasing numeric order |
| bulk_ratio | Value | Quantitative, ratio | Fraction of shared commits with >=30 changed paths; observed [0, 0.875]; increasing numeric order |
| first_seen | Value | Temporal, interval | Earliest/latest shared commit (committer time); 2022-03-10T15:09:47+09:00 to 2026-10-27T11:40:51Z; chronological |
| last_seen | Value | Temporal, interval | Earliest/latest shared commit (committer time); 2022-03-10T15:09:47+09:00 to 2026-10-27T11:40:51Z; chronological |
| cochange_no_bulk_20 | Value | Quantitative, ratio | Recomputed after dropping commits with >=N total changed paths; observed [0, 71]; increasing numeric order |
| jaccard_no_bulk_20 | Value | Quantitative, ratio | Recomputed after dropping commits with >=N total changed paths; observed [0, 1]; increasing numeric order |
| cochange_no_bulk_30 | Value | Quantitative, ratio | Recomputed after dropping commits with >=N total changed paths; observed [1, 73]; increasing numeric order |
| jaccard_no_bulk_30 | Value | Quantitative, ratio | Recomputed after dropping commits with >=N total changed paths; observed [0.00534759, 1]; increasing numeric order |
| cochange_no_bulk_50 | Value | Quantitative, ratio | Recomputed after dropping commits with >=N total changed paths; observed [1, 74]; increasing numeric order |
| jaccard_no_bulk_50 | Value | Quantitative, ratio | Recomputed after dropping commits with >=N total changed paths; observed [0.0052356, 1]; increasing numeric order |
| file_a_exists_at_head | Value | Nominal | Nominal binary flag: 0=false, 1=true; no intrinsic order; 2 levels |
| file_b_exists_at_head | Value | Nominal | Nominal binary flag: 0=false, 1=true; no intrinsic order; 2 levels |
| pair_id | Key | Nominal | No intrinsic order; complete levels in attribute_levels.json; 36,381 levels |

`file_a` and `file_b` form an unordered composite key (stored lexicographically); `pair_id` is a convenience identifier within this frozen export, not a stable ID across snapshots.
`commit_hash` is the key of commits.csv; (commit_hash, file_path) is the composite key of file_changes.csv.
commits.csv: timestamp/author_time are temporal; changed_file_count is quantitative ratio; commit_hash/message are nominal.
file_changes.csv: file_path/directory/module/change_type are nominal; included is nominal binary; timestamp is temporal. Additions/deletions were not collected in this pass.
No ordinal fields are used. Complete nominal levels for pair attributes are in attribute_levels.json. Ratios near 1 with low support should not be interpreted as strong evidence.