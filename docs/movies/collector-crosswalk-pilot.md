# Collector and historical crosswalk pilot — 2026-12-10
Research only. Issue #1.

## Wikidata
Collector: scripts/movies/collect_wikidata.py, commit 65e55db7cd4302592be6bf904d6ebe394d16f60b.
- Discovery: one-day partition 1921-02-01 through exclusive 1921-02-02, cap 200, network read timeout 22 s. No usable partition result. Do not mark complete or claim count.
- Enrichment: five QIDs from earlier capped 1999 query (Q15618, Q19355, Q19405, Q49021, Q50969), successful 5/5, bridge duration 3062 ms including code fetch. API response SHA256 74427deca85d0eb38fd55f65177fafa8d06620385af018634ffea24570c6efcb. All five returned P31/P577/P2047/P57/P495/P136/P1476/P345/P4947 statements. Statements not yet adjudicated. No raw metadata committed.
- Q19355 (Life Is Beautiful) exemplifies alternative release dates; do not infer original year from discovery date.
- Discovery only uses direct film class and truthy publication dates. Completeness limited to the exact query; no global coverage demonstrated.
- Next: use official dump/offline index or another licensed seed source if WDQS remains unreliable; do not hammer endpoint. Add explicit partial/failure checkpoint persistence, entity batch resume, fixture tests, and date precision/duration parsing before production-scale ingestion. No paid services authorized.

## ANCINE historical crosswalk
scripts/movies/link_ancine_history.py, commit 1031ba4e347f392d45141bbf9635ffdcfba36a3b.
Live run of all three sources: 534 historical observations, 9315 release observations. Exit 0.
- strong_candidate_review: 139
- director_conflict: 25
- director_unverified: 1
- no_exact_title_year: 368
- unrecognized_certificate: 1
Total 534. Exact normalized title + Brazil release year; strong requires one recognized certificate, no unlinked observations, consistent available director text. Not a global identity merge. Missing matches include earlier years outside overlapping coverage; spelling variants and co-directors can cause false negatives. Do not discard any observation or sum admissions.
Next: separate unmatched by coverage window; review conflicting directors and aliases; add test fixtures for remake/title collisions and ambiguous certificates. No public catalog or production changes.
