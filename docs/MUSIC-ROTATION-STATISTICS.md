# Music rotation statistics - offline evidence and experiment

## Scope and reproducibility
The reference stage was verified against production home-22-anime-complete-years, music 0.36, Games v20-review (142 asset hashes). No player events collected. Run:
- node scripts/audit_music_rotation.mjs <verified-stage> docs/music-rotation-simulation.json baseline
- node scripts/audit_music_rotation.mjs <verified-stage> docs/music-rotation-explore4-simulation.json explore4
- python scripts/test_music_round_aggregate.py

The actual deployed rotation.js is evaluated in a Node VM with deterministic PRNG, local catalog files and minimal DOM stubs. The alternative changes only the threshold for priority slots from 7 to 6 in the simulation. No deployment, runtime collection, or live sampler edit. All 77 years, 250 rounds per year per scenario, continuous and independent fresh visits; 38,500 measured rounds per policy, 77,000 total, 770,000 card presentations. Both cover 7,059 eligible non-fixed annual entries in each scenario, exclude 159 ineligible non-fixed entries, preserve 385 fixed annual entries and check explicit saved/requested ineligible choices remain reachable. 2026 retains the complete ten-track list. Coverage is observed for this seed, not a universal guarantee. Evidence available before sampling; no browser timing, playback or actual visibility simulated.

## Results
Average per-entry probability of appearing in an organic round for its year:
- Fixed: 100% in both.
- Priority (1,134 eligible): 13.4039% baseline versus 6.7019% explore4.
- Exploration (5,920 eligible): 3.8514% baseline versus 5.1351% explore4.
- Priority/exploration ratio: about 3.48 versus 1.31. Exploration presentations increase 33.33%.
- In fresh visits, exploration entries with compatible metadata and documentary match average 4.0265% baseline, 5.3313% alternative; others 3.6445% and 4.9035%. Evidence slot still favors matched entries. These are grouped averages, not guaranteed per-song odds.
- Both policies retain 100% measured coverage and eligibility/uniqueness checks. The experiment is not a conclusion about player preferences or a promotion recommendation. The fixed slots remain position-confounded.

## Offline future closed-round analysis
aggregate_music_rounds.py defines a prospective export format, not a collector. Inputs require year, catalogue version, policy, opaque hashed browser identifier, UUID round, timestamp, mode, ordered candidates with IDs/positions/tiers, and chosen ID or null. Only organic rounds included in candidate statistics; saved and explicitly requested rounds counted separately. Thirty-day window; malformed and conflicting records rejected, exact duplicates deduplicated. Minimum 30 distinct browser identifiers per candidate and position; raw rates and equal-browser-weighted rates reported separately. Synthetic test: one participant adds 70 selected rounds; raw selection rate 85%, equal-browser rate 50%. No causal correction for position or opponents, no confidence intervals assuming independent rounds, no claim of representativeness or unique people. No raw identifiers in report, but aggregation is not guaranteed anonymity. Catalogue membership validation must be added at the collector; never trust arbitrary exports as production evidence. No real input exists for this format. Raw exports, if ever approved, must remain restricted and local; no repository storage. No new collection, endpoints, consent changes, D1 writes or automatic promotions.

## Release gate
Before telemetry activation, design explicit consent, deletion, retention, visibility/closed-round definitions, cross-tab deduplication, abuse limits, catalogue validation, operational quotas and privacy notice. Use the existing Games opt-in implementation as a reference, not automatic permission. Compare policies through controlled, versioned and consented evaluation with sufficient distinct browsers; keep editorial fixed selections, fair exploration and stable IDs. Real preference adjustment, admin dashboard and production experiment remain pending. Only offline tools and synthetic reports are delivered here.