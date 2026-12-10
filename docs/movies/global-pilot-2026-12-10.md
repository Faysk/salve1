# Global movie catalog pilot — 2026-12-10
Issue #1; research branch only.

## Evidence
- ANCINE offline fixture suite: 6 tests passed in Python 3.13 (exit 0), pinned commit c7dcf39785e7403980e1d22002b3221127cdf0c1. Covers both release layouts, historical quoted titles/rank repeats, unknown audience, unexpected values, absent schema and certificate conflicts.
- WDQS direct film class Q11424, any truthy publication date P577 within calendar year, DISTINCT QID, LIMIT 1001. Two sequential live queries succeeded (total elapsed ~17.4s); both capped: 1921 and 1999 returned 1001 rows each. This is a lower bound for that query, not an eligible-film count, nor a complete or random sample. Subclasses, alternative release dates and missing date claims remain limitations.
- A joined runtime query for 1921 timed out at the 18-second network read timeout. No resulting count; do not infer missing films or retry aggressively.
- Raw responses not persisted in this turn. No global catalog rows committed.

## Revised ingestion design
1. Retrieve IDs only with simple bounded WDQS queries. Partition calendar ranges into months and, if capped, smaller intervals; use stable ordered/keyset pagination where practical, including separate handling for imprecise dates. Do not silently drop truncated partitions. A direct film class pass is a baseline; add explicit related classes or separately verified subclass closure, not an expensive global join. Record partition, query, timestamp, count, cap flag, status and response hash. WDQS user manual: https://www.mediawiki.org/wiki/Wikidata_Query_Service/User_Manual .
2. Fetch entity claims/labels in small bounded batches using official Wikidata APIs. Record QID, aliases (pt-br, pt, en, original where available), claim IDs, ranks, dates, precision, qualifiers, country, genre, director, duration and external IDs; preserve raw values and source. Cache successful snapshots, use descriptive User-Agent, respect Retry-After, stop on persistent errors. Avoid hitting query service with full multi-join extraction.
3. Derive candidate earliest public premiere from credible release claims, not necessarily the earliest date value. Flag conflicting dates, precision, festival vs public release, future release, missing dates. Brazil release year independent.
4. Duration: proposed feature-film screening rule >=40 minutes, not an automatic acceptance criterion. Known shorts excluded except explicit historical exceptions; unknown duration goes to review, not rejection. Verify documentary/animation/TV eligibility, reject series/episodes/trailers. Maintain exclusions with reasons.
5. Link ANCINE 7045 recognized certificate groups plus 27 unlinked rows and historical 534 observations. Use verified shared external identifiers first. Otherwise generate candidates based on normalized titles/aliases plus compatible year/director/country. Never merge by title or source rank alone. Keep incompatible and ambiguous candidates in review. Do not aggregate admissions across overlapping snapshots.
6. Build a deliberately diverse pilot set for years 1921, 1939, 1977, 1994, 1999, 2019, 2025, 2026. Compare known anchor films and Brazilian candidates. Coverage metrics: partitions complete/partial/failed, distinct QIDs, missing metadata, exclusions, matches, ambiguous links and review decisions. Historical years need different expectations; no forced ten films.
7. Only then derive percentile-based scoring with separate evidence confidence and selection policy; evaluate bias toward recent US franchises and Brazilian theater data availability.

## Next acceptance gates
- Demonstrate at least one complete bounded partition and entity enrichment with recorded data provenance.
- Synthetic tests for date precision, premiere year, duration units, remake collision, and stable dedupe.
- Historical table crosswalk report (no auto-merge ambiguous identities).
- Review licensing before publishing derived data; no posters or restricted assets copied.
- No main changes or production deploy in this phase.
