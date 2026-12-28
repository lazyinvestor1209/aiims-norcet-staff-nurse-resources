# SarkariPe Nursing — permanent Instagram publishing rules

Publish only to verified @sarkaripe.nursing via official Meta Graph API. No paid model, scheduler or service.

| IST | Format | UTC |
| --- | --- | --- |
| 06:00 | Five concept teaching cards + promo; reserve distinct 07 quiz | 00:30 |
| 07:00 | Paired 15-second MCQ Reel on verified 06 topic | 01:30 |
| 13:00 | Five original visual teaching cards + promo | 07:30 |
| 18:00 | Five detailed revision cards + promo | 12:30 |
| 20:00 | Original source-reviewed Easy/Medium nursing MCQ Reel | 14:30 |
| 22:00 | Animated concept Reel, original gentle focus instrumental | 16:30 |

Asia/Kolkata daily. The six-slot schedule supersedes the historical 06/11/14/18/22 carousel routine and single 20:15 Reel proposal. No backfill or extra tests. Historical ledger entries and approved inventories stay intact. The 06 and 07 windows are 45 minutes; other slots 90 minutes. Native cron best effort; owner-locked #800 carousel recover YYYY-MM-DD HH and #820 reel-recover YYYY-MM-DD HH only for current eligible slot, fresh <=10 min; no occupied-slot replay. Preserve shared sarkaripe-instagram-publisher lock, pause variables, verified bootstrap, exact account/quota, immutable shared used IDs/stems, durable write-ahead publishing intent, single API publish, exact permalink and no blind retry.

## Content and artwork
- Three carousels: 06 clear concept, 13 original clinical diagram-led concept, 18 detailed revision with application and takeaway. Five teaching cards + sixth promotional card. Approved 1080x1350 sky-blue theme, original logo, Inter, footer and handle. No posting time, copied illustrations, invented provenance or generic substitution. Include exact official/primary sources, easy plain English; use authenticated independently adapted past-question material when relevant and only with official question paper and final key. Related practice is never called a verified PYQ.
- Three Reels: 07 linked to the same-day successfully published 06 concept; distinct reviewed question reserved before carousel publish; never substitute unrelated question. 20 original Easy/Medium theory or image-based question; 15 seconds to answer, reveal with rationale, 27 seconds total. 22 distinct animated source-reviewed concept, five 6s teaching steps + 5s promotion, 35s total. 1080x1920 H264/AAC, original soft tonal accompaniment, clear ticks on quiz only, no sampled/borrowed music. Custom branded cover. Never disclose answer before reveal.
- Promo: free mocks, daily streak, save/share/follow, link in bio, sarkaripe.pages.dev and t.me/sarkaripenursing. Counts only from fresh verified metrics. No copyrighted competitor assets.
- Preserve all previous question and lesson IDs. Exact and near-duplicate stem guard across all published/reserved question content, including paired reservations. Lesson IDs unique across educational formats. Never rewrite evidence or recycle exhausted material. Monitor reserve warnings below three eligible slots; replenish with independent source checks before exhaustion. Prior 20 concepts, 20 original diagrams and 37 verified PYQ adaptations retained for reviewed future uses, not silently published in old slots.
- No production secrets in previews. Validate exact code, real artifacts, all CI; no PR/push preview publication. Temporary media refs separate from main, [CF-Pages-Skip], no forced Git updates. A confirmed pre-intent failure is still occupied and is never automatically retried. Ambiguous intent or unverified permalink requires inspection, never another publish.
