# ANCINE reconciliation — 2026-12-10

Issue #1. Research only. Run `python scripts/movies/profile_ancine_releases.py` or pass local source snapshots with --br and --all. Optional --out writes an exclusive review file outside public/. No raw datasets committed. Python 3.13 live test exit 0 after handling source #VALOR! as null and preserving original field.

## Final observed counts
| Metric | BR releases 1995–2025 | All releases 2009–2025 |
|---|---:|---:|
| Accepted | 2783 | 6532 |
| Rejected | 0 | 0 |
| Nondata rows (excludes header) | 51 | 38 |
| Missing audience (#VALOR!) | 22 | 16 |
| Valid certificate groups | 2766 | 6521 |

Same source hashes as source-audit-2026-12-10.md. Combined accepted 9315. Prior historical source adds 534 observations, total 9849, not unique films.
- 7045 distinct recognized certificate groups; 2242 cross-source groups; 2243 repeated certificate rows; 27 rows without recognized certificate.
- 15 groups with normalized title variation, 1 with Brazil release year variation, 1 with known audience variation.
- 7072 provisional certificate groups plus unlinked rows (not a unique film count; missing IDs may overlap).
- Never sum admissions from duplicate reports. Certificate grouping is provisional. Store individual observations and require evidence before global ID merge.
- #VALOR! is unknown, not 0; never discard a film because attendance is absent.

## Next-stage design: identity crosswalk
1. Compare historical rank table against release tables using normalized title + Brazil release year + director where available. Exact composite match is a review candidate only; ambiguous matches remain isolated. Preserve historical ranks as source observations, not IDs.
2. Collect Wikidata film candidates in bounded annual batches. Use film classes and subclasses, original release date claims with precision, labels in pt/pt-br/en, original title, director, country, genre, duration and external IDs where available. Keep raw date statements; reject future or unverified releases; no assumption that earliest unsourced claim is correct. Search-based recovery for missing labels/classes/dates.
3. WDQS access guidelines: https://www.wikidata.org/wiki/Wikidata:Data_access and https://www.mediawiki.org/wiki/Wikidata_Query_Service/User_Manual . Sequential queries, meaningful User-Agent, respect Retry-After, cache successful batches; do not retry indefinitely. Start pilot years 1921, 1939, 1977, 1994, 1999, 2019, 2025, 2026. A limited or timed-out result is not coverage evidence.
4. Match hierarchy: verified shared external ID; otherwise title/alternate title + original/Brazil date + director/country; mark uncertain, conflicting and unmatched. Never merge titles alone. Keep source record IDs separate from immutable public movie IDs.
5. Curate by year of original public premiere; Brazil release year separate. Preserve animated features, documentary and significant Brazilian films. Audit remakes, reissues, miniseries and streaming release dates.
6. Score each signal by within-era percentile and separate evidence coverage. No missing-to-zero conversion, no automatic promotion from one weak signal. Keep candidate and rank evidence. Require diverse pilot years, coverage report, source licensing review, and manual adjudication before public export.

## Acceptance gates
- Same inputs yield identical parsed observations and reports.
- Known missing source values preserved, unexpected numeric formats rejected; leading zeroes retained in certificates.
- Conflicts and unlinked observations reviewable; no unexplained disappearing records.
- Add fixture tests for both CSV layouts, certificate conflict, missing audience and title collision before expanding.
- No changes to main, deployment, music or games.
