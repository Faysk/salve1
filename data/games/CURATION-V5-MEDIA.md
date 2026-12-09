# Games v5: media discovery, historical intake, production gate

2026-12-09; isolated data/games-catalog-v1 branch, no production deployment or database migration.

## Media
Five preview media approvals across five years (four game covers/key art and one historical photo). Added three actual thumbnails and verified HTTP GET, image MIME, byte cap and Pillow decode/dimensions:
- Celeste (Q28451532), 330x529, 264749 bytes: Maddy Makes Games, CC BY-SA 4.0, VRT 2018012910000491. https://commons.wikimedia.org/wiki/File:Celeste_box_art_full.png
- Gravity Bone (Q608746), 250x303, 119661 bytes: BlendoGames, CC BY-SA 2.0, original Flickr studio upload and Commons license review. https://commons.wikimedia.org/wiki/File:Gravity_Bone_cover.png
- Rocket League (Q20031743), 500x500, 57605 bytes: Psyonix, CC BY-SA 4.0, VRT 2015061110025557. https://commons.wikimedia.org/wiki/File:Rocket_League_coverart.jpg
Use for identification only, no endorsement, no image modifications or poster export; trademark rights are distinct from copyright. Credits and license links in existing UI. These approvals are preview-only, not production release authorization. No local image binaries committed. Plants vs. Zombies candidate is a small extracted trailer image (116x211), not promoted. IGDB credentials still not configured.

Deterministic queue: scripts/build_games_media_queue.py -> media-work-queue.json/.csv and media-work-summary.json. All 2052 unique candidates: 297 P0 editorial, 346 P1 multi-signal, 1409 P2. Mutually exclusive discovery lanes: 5 approved, 10 cover-like Commons leads, 152 other Commons image leads, 418 logo-only Commons leads, 1326 IGDB, 37 Steam, 104 manual. A filename or external ID is not a permission claim. Priority is a review order, not a popularity rank. CSV title formula prefixes escaped. Commons factual metadata source retained from original snapshot. Steam asset documentation describes store/marketing image formats, not blanket permission for third-party reuse: https://partner.steamgames.com/doc/store/assets/standard.

## Historical intake
historical-intake.json: four researched unresolved titles. Zork 1977 mainframe exact MobyGames 30162 (Wikidata Q55452760 lead), Dragon's Lair 1983 arcade MobyGames 1503 (Wikidata Q1255182 currently conflates topics), EarthBound 1994 original Japan MobyGames 6676, Tetris official 1984 playable debut vs source year 1985. Original MobyGames IDs 30162/1503/6676 not present in annual raw inventory; evidence queue is not an ingestion or approval. No invented IDs, no new dates applied. Need reconcile original entities/ports and stable identity before ingestion.

## Release gate
scripts/verify_games_release.py: verifies actual approved pool against compile_year and production approval manifest SHA-256; requires 55 years, minimum ten games per regular year, five fixed games or all if fewer than five; explicit documented exception for short early years only. Rejects unknown approval IDs, duplicates, mismatching files, review/obsolete versions in staged public tree, logos alone and historical photos outside early years without further policy. Production compiler stages only, rejects preview version labels, calls verifier, sets ranking off. Existing release_check.py invokes gate when a Games index exists; music-only release remains unchanged. Current prototype remains intentionally blocked. No production-approvals.json created. Gate is a structural check, not a legal review or proof of quality; release process can still be bypassed by direct Wrangler invocation, do not deploy branch.

## QA
PASS media GET/decode for three new assets; deterministic compiler 2052 unique IDs / 55 years; synthetic 550-game production gate (test fixtures only) and rejection tests; 100 engine random rounds; existing music API 20+ assertions; all 55 rounds on 390x844 and 1440x900, backup, network retry, fallback, no overflow/embeds; poster PNG and comparison/guest isolation on both viewports. No actual mobile device, complete axe audit, full music browser regression, integrated Cloudflare test or exposure metrics implemented. Browser tests intercept remote image requests; actual assets independently checked by GET. Full approval and visual coverage are the main blockers. No extra cost.

