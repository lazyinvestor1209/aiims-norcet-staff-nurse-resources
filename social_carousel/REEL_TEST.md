# One-time owner-authorized Reel test (2026-12-28)

This is not a recurring publishing schedule. The five existing daily carousel
slots and their recovery issue, renderer, ledger IDs and bootstrap remain
unchanged.

The PR preview runs on unprivileged read-only checkout and produces a local
1080×1920 MP4, JPEG cover, source evidence and caption. It contains an original soft tonal bed with distinct quiz ticks and reveal,
no licensed music or stock footage, and one verified Easy nursing practice
question. The approved answer reveal begins after 12 seconds, with a total
24-second video. CI has no Meta token or publishing ability.

The only live trigger is a newly-created, unedited, exact dated owner command
on the dedicated locked issue #812 on this repository's default main branch.
The command must be less than ten minutes old and is rejected on a rerun,
fork, PR, other issue, wrong actor, date or paused publish state. Do not
schedule or repeat this test. The maintainer verifies the actual CI preview and acts on the owner's explicit
request to publish one test Reel when ready. This is not authorization for
recurring Reels or a new schedule. The gate is rechecked after
rendering and before the only live publish call.

The publisher verifies the current main checkout and existing Instagram
bootstrap, exact connected account @sarkaripe.nursing, quota and the pinned
question source. It rejects prior exact IDs/stems or near-duplicates, and
any ambiguous prior publish. It writes a distinct non-nominal test entry
to the shared ledger before hosting the exact MP4/JPEG on a new short-lived
orphan ref and verifies the public bytes. The Reel container uses the official
Meta REELS standard upload and custom cover. A durable write-ahead intent
precedes one media_publish request. The test remains occupied in every
state, including failure; no automatic retry or replacement question.
Only an exact Reel video ID/account and valid Reel permalink readback
permits verified success and exact-ref cleanup. An uncertain outcome or
unverified permalink keeps the media ref for manual reconciliation. A known
failure after successful reservation and before attempting the durable publish
intent is recorded as failed_before_publish, never as published or ambiguous;
the ID and slot remain occupied. If that state write is uncertain, retain the
original reservation and reconcile manually. Never relabel any outcome after
attempting the durable publish-intent write.
The carousel's existing verified test_slot is never changed.

Official API reference:
- https://developers.facebook.com/documentation/instagram-platform/instagram-graph-api/reference/ig-user/media
- https://developers.facebook.com/documentation/instagram-platform/reference/instagram-media

Existing secrets stay in the authorized publish job. No new paid service,
token, cron or external scheduler is required.
