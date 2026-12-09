# Games catalog review v2 — delivery checkpoint

Date: 2026-12-09. Branch data/games-catalog-v1. No deployment.

## Scope and reproducibility
- python scripts/build_games_curation.py PATH_TO_PINNED_ZIP
- python scripts/compile_games_catalog.py
- python scripts/discover_games_igdb_media.py (dry-run only)
- python scripts/test_games_curation.py
- node scripts/test_games_engine.mjs
- python scripts/test_games_prototype.py
- python scripts/test_games_all_years.py

55/55 years have review candidates; 2045 unique IDs, 1529 with calculated quality scores; 281 editorial nominations matched to same-year titles/aliases after overrides. 20 remaining unresolved nominations are explicitly queued. 1882 candidates have an IGDB reference (1878 unique slugs, 2 ambiguous slug groups); 578 have Commons image/logo leads. Early years through 1979 preserve their sparse entire inventory. Later years combine editorial nominations, critic scores, Steam reach, Steam quality, recent Wikipedia attention and retro references. These lanes are discovery signals, not comparable popularity estimates or final rankings; no automatic release approval. Source dates and original rating files are unchanged.

Release overlay: Minecraft 2009 -> 2011 (official full release), Hades 2018 -> 2020, Baldur's Gate 3 2020 -> 2023, with publisher evidence in release-overrides.json. Each appears once in the review index. Tetris 1984 creation vs recorded 1985 release remains unresolved: https://tetris.com/news/the-history-of-tetris. Diablo nominated for 1996 based on official anniversary/release date https://news.blizzard.com/en-us/article/22887361/diablo-now-available-on-gog-com; other Blizzard marketing says 1997, so this is not final editorial approval.

## Media
The first actual preview image is a photo of Pong's arcade cabinet, not a box cover. Source: https://commons.wikimedia.org/wiki/File:Signed_Pong_Cabinet.jpg ; author Chris Rand, CC BY-SA 3.0, unmodified thumbnail, HTTP HEAD returned 200 image/jpeg. Source and license in collapsible UI credits; sharing adaptations disabled. Remaining candidate assets have no display approval. Three cover leads reviewed at file-page level (Doom, Quake, Witcher 3), but source-video rights/review and trademark questions remain; do not approve based on file-page tag alone. Sources: https://commons.wikimedia.org/wiki/File:Doom_classic_box_art.png ; https://commons.wikimedia.org/wiki/File:Quake_cover.png ; https://commons.wikimedia.org/wiki/File:The_Witcher_3_-_Standard_Edition_Unboxing_(Official_Trailer)_cover.jpg . Commons metadata snapshot from FocalNull; metadata-derived factual fields only, upstream Commons metadata attribution: Wikimedia Commons contributors, source https://github.com/focalnull/focalnull-data/tree/2722c64937e61714c37da550c0456ced1722e12b/sources/commons (CC BY-SA 4.0).
IGDB discovery script uses official endpoint with local credentials only; no secrets committed. Dry-run passed, actual authenticated calls NOT tested because credentials not configured. See https://api-docs.igdb.com/ and applicable Twitch agreement; API access is not a blanket copyright grant. No image downloads or new services.

## Production gate
compile_games_catalog.py defaults to review-only, prototype true. Explicit production approval file must verify identity, release, evidence, reference, tier, image dimensions, source, rights evidence, license and credit. It refuses to generate production directly in public/games and requires every year represented. That is a minimal gate, not evidence that every year has a final sufficient pool. Existing release_check.py refuses prototype; Wrangler bypass still possible, do not deploy manually. Production approval records not created. Do not publish this branch as-is. The preview loads 2045 candidate IDs but only one reviewed image; all others display neutral artwork. User should not infer those candidates have been manually curated.

## QA
PASS deterministic compiler, all 2045 unique IDs, 55 years, fail-closed synthetic approval cases. PASS 100 randomized engine rounds. PASS five viewport regression (320,390,768,1280,1440 widths). PASS all 55 rounds on 390x844 and 1440x900, backup merge/rejection, no overflow or media embeds, image credit UI, catalog failure/retry and image fallback. Wikimedia image intercepted in browser tests; separate HEAD on actual asset returned HTTP 200. No complete accessibility audit, poster sharing, community ranking, music regression suite or release deployment.

## Next
Resolve the 20 unresolved nominations and all other edition/date flags; add historical sources for early years and Brazilian relevance; authenticate IGDB discovery via approved local credentials, review image and references, build real approved pools. Add collection posters with licensed imagery/credit or original art fallback, compare, isolated community ranking, accessibility and full regression; only then integrate production.

