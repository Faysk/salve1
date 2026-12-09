# Games catalog v1 — raw inventory

Snapshot: 2026-12-09; CC0 Wikidata structured facts, via [FocalNull](https://github.com/focalnull/focalnull-data/tree/2722c64937e61714c37da550c0456ced1722e12b/sources/wikidata-details). Archive URL: https://codeload.github.com/focalnull/focalnull-data/zip/2722c64937e61714c37da550c0456ced1722e12b . SHA-256 and exact counts are in catalog/manifest.json. Thanks to Wikidata contributors. No cover art, copyrighted descriptions, or third-party rating data imported.

## Reproduce

From repository root, run `python scripts/build_games_catalog.py PATH_TO_PINNED_ZIP` and `python scripts/verify_games_catalog.py`. No dependencies beyond Python standard library. The source commit and reference date are fixed.

## Meaning

One row per Wikidata entity ID, not per verified unique commercial game. Annual CSVs 1972–2026 contain provisional historical candidates, based on the earliest recorded non-deprecated date. Date precision is preserved (9 year, 10 month, 11 day); release evidence includes platform, region, type and statement identifiers. Pre-1972, future, undated and non-game entities are quarantined separately. Same-year normalized title collisions are flagged, not automatically merged. Different-year editions and aliases remain to be reviewed. 2026 incomplete; dates of low precision may not represent a released game.

The current list is inventory, NOT a ranked or release-approved catalog. Early access, demos, remakes, ports, bundles, editions, date inconsistencies, Brazil relevance and missing games still need cross-source validation. No product UI or music files changed.

## Next steps

1. Cross-check retro arcade, console, PC and mobile coverage against independent permitted sources, particularly early years.
2. Resolve edition and release-type flags; merge only with evidence, preserving IDs and aliases.
3. Establish an explicit release-year policy and identify essential games by year with reliable popularity and historical signals.
4. Curate rotation pools only after completeness and quality reports; no previews or covers until source rights are checked.

