# SarkariPe Nursing daily Reels

One original nursing quiz Reel every day at **20:15 IST (14:45 UTC)**, first
eligible day **29 December 2026**. The first one-time Reel has already been
published and remains a separate historical post. No new test is scheduled.
The five existing carousel slots (06, 11, 14, 18, 22) and their recovery issue,
bootstrap, renderer and saved identities are unchanged.

The separate workflow uses GitHub Actions cron `45 14 * * *`, with a
90-minute nominal delivery window until 21:45 IST. A locked owner-controlled
recovery issue #820 accepts only a newly created, unchanged exact dated
`reel-recover YYYY-MM-DD` command from the repository owner (validated repo,
owner IDs, main branch, attempt 1, local day and ten-minute command freshness).
Both routes resolve to the same `reel-YYYY-MM-DD` ledger slot, separate from
the five carousel slots. No PR, push, old test issue or workflow_dispatch live
route. Today's (Dec28) daily slot is prohibited. The existing global pause
`IG_PUBLISH_ENABLED=false` also pauses Reels; `IG_REEL_PUBLISH_ENABLED=false`
can pause only the daily Reel. Empty or true permits the user-authorized job.

## Delivery and recovery

GitHub's schedule is best effort and may be delayed. The independent Dot
monitor should check at/after 20:17 IST and assess Actions/ledger before
recovery. If the native run is absent (not queued, pending, running or
recently published), check pause and the current nominal slot, then issue
one authorized owner recovery comment if the slot is still absent, in the
delivery window. If a native run is active, wait instead: both use the same
`sarkaripe-instagram-publisher` concurrency group, where GitHub may cancel
an extra pending run. Never send repeated commands, create a second scheduler
or retry an occupied slot. Verify the ledger exact media ID, Reel permalink
and `permalink_verified=true`; report one actual publication or a blocker.
At 21:45 IST the slot closes; don't publish late or substitute a new date.

An occupied slot with status `reserved`, `failed_before_publish`,
`publishing`, or published but unverified remains occupied. No automatic
retry, reset or duplicate. Shared ledger records the source and used ID/stem
before hosting, exact public MP4/JPEG bytes and a durable write-ahead intent
before the only Instagram media_publish call. Known pre-intent failures
record `failed_before_publish` only if the reservation was successfully
saved and the publish-intent write was not attempted. Uncertain intent or
publish outcomes retain their evidence for manual reconciliation. Confirmed
Reel ID, exact verified account and /reel/ permalink are required before
verified success and exact-ref cleanup.

## Content format

Every daily Reel is **27 seconds**: read and choose for 15 seconds before
the first answer reveal, then seven seconds of plain-English answer and
five seconds of generic promotion. Approved sky-blue 1080×1920 portrait
layout, compact difficulty label and independent custom JPEG cover; H.264
progressive 30fps and original soft tonal mallet/piano accompaniment with
clean ticks and short reveal. No licensed music, copied audio or guessed
historical claims. The source and key must match the current reviewed
`verified_facts.tsv` canonical Question (official NIH/CDC source map),
Easy or Medium, stable fact ID, exact source Git blob and plain-English
explanation. The wrapper independently rejects all previously reserved
or published IDs/stems and near-duplicates across carousel and Reel posts,
and protects reserved authenticated PYQs. Fresh content is selected offline
from the verified fact pool. There is no unchecked AI generation or reuse
if the reserve is insufficient. Monitor `DAILY_REEL_RESERVE_LOW` fewer
than seven eligible facts after selection and replenish before exhaustion.
This is an exact/lexical safeguard, not a perfect semantic duplicate detector.

PR CI is read-only and checks owner/event and durable state behavior without
any Meta credentials, renders the actual preview and verifies exact codecs,
source metadata, 15-second answer reveal/27-second total and custom cover.
The previous one-time Reel and carousel bootstrap must remain verified.
No separate paid service or new secrets: only the authorized publish job
uses the existing configured Instagram account credentials.

Official references:
- https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule
- https://developers.facebook.com/documentation/instagram-platform/instagram-graph-api/reference/ig-user/media
- https://developers.facebook.com/documentation/instagram-platform/reference/instagram-media
