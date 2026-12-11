# Salve 1: coordinated production release

Every workstream prepares and tests a **combined stage** against the latest public
portal, music and Games manifests. Do not deploy a worktree or standalone category.
Use the canonical publisher from E:/Projects/salve1-home/scripts/publish_combined.py,
including from the Games, Anime and Movies workstreams.

1. Locate the exact current production stage; compare all three manifests.
2. Build an isolated candidate stage; run category and combined regressions.
3. Review the exact file delta. The publisher refuses deletions, unlisted edits,
   manifest hash failures and a stale baseline.
4. Run the publisher in check-only mode first; then use --publish with the same
   explicit --allow list, installed Wrangler JS CLI path and release message.
5. The OS file lock is held for validation, dry-run, deploy and remote verification.
   Record the deployed Worker version, source, stage and QA evidence. A failed remote hash check may be retried twice only while all candidate manifests match live; no repeat deployment or acceptance of persistent mismatch.
6. If lock acquisition fails, another publisher is active. Recheck production
   and rebuild on the new baseline. Never overwrite the lock file.
7. If remote verification fails, inspect the live release first. Do not blindly
   roll back somebody else's successful update.

The lock is local to the Windows user / PC. It does NOT block direct Wrangler
commands, another computer, or someone using a different release path. It is not
a global Cloudflare transaction. All workstreams need to adopt it, and shared
deploy credentials / centralized CI ownership remain a follow-up. No credentials,
billing, DNS or database changes are made by this procedure.

The current verifier expects the existing public-preview flags, music ranking,
and the pending Films navigation; adapt and test its rules before publishing a
new category or changing API availability. The publisher does not replace the
browser regression suites.
