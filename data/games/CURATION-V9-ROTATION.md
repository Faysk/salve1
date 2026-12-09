# Games v9: persistent fair rotation, historical artwork and release-review queue

2026-12-09; isolated Games review branch. No deployment, no D1 migration, no incremental cost.

## Rotation
The new nextRotation/restoreRotation/readRotation engine keeps an annual versioned queue in salve1:games:rotation:v1. Fixed games remain present; a saved rotating game takes one available slot. Rotating candidates are consumed from a shuffled queue before starting the next cycle, minimizing overlap with the previous round where possible. Reload restores the exact valid round and pending queue. Catalog version changes invalidate rotation state only, not saved choices. Reconstructed IDs are restricted to the loaded annual pool; malformed storage is rejected. This is a fair unweighted rotation, not an evidence-weighted or statistically balanced experiment. Concurrent tab writes to rotation state are not coordinated; browser-local storage may be unavailable, with session fallback. Existing sampleRound helper is retained for compatibility; application now uses nextRotation.

## Historical media
Six source pages individually reviewed (five VRT-confirmed original packages, one CC BY-SA 3.0 arcade photograph). Actual GET, Pillow decode, dimensions, SHA-256 and source revision checked by scripts/add_reviewed_historical_media.py:
- Gotcha (1973, Q4039627), https://commons.wikimedia.org/wiki/File:Vp4a_front.png, MikeAtari, CC BY-SA 3.0, historical photograph.
- Ulysses and the Golden Fleece (1981, Q4052351), https://commons.wikimedia.org/wiki/File:On-Line_Systems-04-Ulysses_and_the_Golden_Fleece.jpg, On-Line Systems, CC BY-SA 4.0.
- Ultima II (1982, Q2708024), https://commons.wikimedia.org/wiki/File:On-Line-Systems-Ultima2.jpg, On-Line Systems, CC BY-SA 4.0.
- Space Quest III (1989, Q3965806), https://commons.wikimedia.org/wiki/File:SierraOnLine-Box-SpaceQuest3.jpg, Sierra On-Line, CC BY-SA 4.0.
- Space Quest V (1993, Q1114596), https://commons.wikimedia.org/wiki/File:SierraOnLine-Box-SpaceQuest_5.jpg, Sierra On-Line, CC BY-SA 4.0.
- Lost Secret of the Rainforest (1993, Q930283), https://commons.wikimedia.org/wiki/File:SierraOnLine-Box-LostSecretoftheRainforest.jpg, Sierra On-Line, CC BY-SA 4.0.
Five additional raw catalog identities included as historical media leads, not popularity nominations. Jones in the Fast Lane not added because 1990/1991 release evidence differs. Exact source and attribution recorded, preview display only, no poster export, no local image binaries committed. 2082 candidates, 1547 scored, 301 editorial nominations, 20 reviewed preview images across 17 years. Commons live known-file inventory 689/689 checked: 610 license leads, 42 permission leads, 36 blocked, 1 unresolved. No automatic authorization. IGDB authentication remains unavailable. Minimum image planning gap 530, before final approvals/exceptions.

## Release-review queue
Deterministic 811-candidate review shortlist in data/games/curation/release-review across 55 years, 252 proposed fixed candidates, 70 records deferred for selected edition/release flags, 54 years have >=10 proposed candidates, 52 have >=15. 1973 still sparse; 9 shortlist candidates have preview media, 11 other reviewed images remain outside shortlist. 15/year target is planning, not mandatory release policy. Prioritize existing named classics, then platform-family coverage and independent evidence lanes; no automatic production approval or automatic replacement of existing fixed choices. This is not a curated final release list. Platform labels can include later ports, not original-platform proof. Additional flags, sales comparability, regional identity, historic source quality and 2026 releases remain to be reviewed. Not used by public catalog or release compiler.

## QA
PASS 150 pool/saved variants for fair cycle coverage, fixed/saved retention, persisted state validation and reconstruction. Browser 390x844 and 1440x900: all 37 candidates of 2004 seen across cycle, reload preserves exact state; all 55 years, backup merge/rejection, network retry, image fallback, no overflow. PASS existing 100 engine samples, deterministic compiler 2082 unique IDs, cultural evidence regression, deterministic shortlist and deferred flags, music API 20+ assertions, synthetic release gate. Full musical browser suite, real Cloudflare/D1 integration, final editorial/media approvals remain pending. Prototype index remains blocked; no production changes.

