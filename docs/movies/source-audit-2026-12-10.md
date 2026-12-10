# Movies source audit — 2026-12-10

Issue #1. Research branch only; no changes to production.

Official source: https://www.gov.br/ancine/pt-br/oca/publicacoes-2/mercado-audiovisual-brasileiro/cinema (tables dated 2026-06-03).

## Measured snapshots
All three downloaded and decoded as UTF-8-sig with standard Python csv (semicolon). Source content inspected in memory; no raw CSV or film data published.

| Dataset | Bytes | Count | SHA-256 |
| --- | ---: | --- | --- |
| Brazilian films >500k, 1970–2025 | 600752 | 534 valid ranked records, 0 rejects | 6729b78450c0709bd351a26712e657a37538f48d48eacf60d5cf65d55a57d15b |
| Brazilian releases 1995–2025 | 435864 | 2835 CSV records including headers/notes | 4457a768ad58cff201c3f9dcb178c31ca9a2a56a1f7522b4b2d871af1fa91a92 |
| Brazilian and foreign releases 2009–2025 | 7437304 | 6571 CSV records including headers/notes | 1ae8c9b2cb44a337dd4a2fc55f5683b45e4a462447e7f84beca013f552ef2122 |

The first source parser in scripts/movies/profile_ancine.py was tested against the live response, Python 3.13: 534 accepted, 0 rejected. No identity matching yet. Other counts are raw parsed rows, not unique films or validated works; overlap expected. Do not sum as unique films.

Decade counts in first source: 1970s 244; 1980s 118; 1990s 17; 2000s 55; 2010s 87; 2020–25 13. Missing years 1992, 1993, 1994, 2020 are not evidence of zero releases or zero popular works.

## Schema findings
- Ranked historical source: rank, title, direction, release year in Brazil, accumulated admissions; no CPB. Source rank is not a permanent film ID.
- Brazilian releases: release year, CPB, title, director, genre, producer, distribution, maximum screens, audience and revenue. ND values need nullable handling.
- All releases: release year, title, CPB/ROE, genre, production countries, nationality, Brazil release date, distributor, release/max screens, accumulated audience and revenue.
- Brazilian release year is not necessarily the original release year. Multiple reports may reference the same admissions; never sum overlapping snapshots. Match exact CPB/ROE when available; resolve title/year/director ambiguity explicitly. Use candidate crosswalk to Wikidata QID before publishing.
- Preserve CPB/ROE as strings, including leading zeroes; store original source text and data provenance; audience and revenue fields use pt-BR separators.

## Licensing / coverage
Wikidata structured data CC0: https://www.wikidata.org/wiki/Wikidata:Licensing. WDQS rate limits and timeout: https://www.mediawiki.org/wiki/Wikidata_Query_Service/User_Manual. TMDB non-commercial API requires attribution: https://developer.themoviedb.org/docs/faq. Check ANCINE dataset-specific reuse conditions before publication; only measured aggregate counts and importer code committed here. No images or restricted IMDb datasets imported.

## Next
1. Add schema-aware profilers for remaining 2 CSVs; validate rows and identity conflicts.
2. Build Wikidata pilot for diverse eras and verify original dates; film class alone is an incomplete filter.
3. Link identities across sources, report ambiguous and unmatched records and missing years.
4. Derive normalized audience metrics by era and confidence; no final ranking until cross-source review.
5. Keep review outputs outside public/ and run regression tests before release.
