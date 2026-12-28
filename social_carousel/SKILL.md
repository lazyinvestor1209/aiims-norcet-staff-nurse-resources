# SarkariPe Nursing Instagram skill

Project-local guide. Read [PUBLISHER_RULES.md](PUBLISHER_RULES.md) and [README.md](README.md), not a system-installed skill.

| IST | Format | UTC |
| --- | --- | --- |
| 06:00 | Five concept teaching cards + promo; reserve distinct 07 quiz | 00:30 |
| 07:00 | Paired 15-second MCQ Reel on verified 06 topic | 01:30 |
| 13:00 | Five original visual teaching cards + promo | 07:30 |
| 18:00 | Five detailed revision cards + promo | 12:30 |
| 20:00 | Original source-reviewed Easy nursing MCQ Reel | 14:30 |
| 22:00 | Animated concept Reel, original gentle focus instrumental | 16:30 |

Asia/Kolkata daily. The six-slot schedule supersedes the historical 06/11/14/18/22 carousel routine and single 20:15 Reel proposal. No backfill or extra tests; live test dispatch removed, legacy CLI hard-fails. Existing verified bootstrap only. Historical ledger entries and approved inventories stay intact. The 06 and 07 windows are 45 minutes; other slots 90 minutes. Native cron best effort; owner-locked #800 carousel recover YYYY-MM-DD HH and #820 reel-recover YYYY-MM-DD HH only for current eligible slot, fresh <=10 min; no occupied-slot replay. Preserve shared sarkaripe-instagram-publisher lock, pause variables, verified bootstrap, exact account/quota, immutable shared used IDs/stems, durable write-ahead publishing intent, single API publish, exact permalink and no blind retry.

## Content and artwork
- Three carousels: 06 clear concept, 13 original clinical diagram-led concept, 18 detailed revision with application and takeaway. Five teaching cards + sixth promotional card. Approved 1080x1350 sky-blue theme, original logo, Inter, footer and handle. Use exact visible top label `NORCET • Staff Nurse` on every teaching/promo slide and Reel including cover; generic exam-preparation label, never a historical PYQ claim. No posting time, copied illustrations, invented provenance or generic substitution. Include exact official/primary sources, easy plain English; use authenticated independently adapted past-question material when relevant and only with official question paper and final key. Related practice is never called a verified PYQ.
- Three Reels: 07 linked to the same-day successfully published 06 concept; distinct reviewed question reserved before carousel publish; never substitute unrelated question. 20 original Easy theory or image-based question; 15 seconds to answer, reveal with rationale, 27 seconds total. 22 distinct animated source-reviewed concept, five 9s teaching steps + 5s promotion, 50s total. 1080x1920 H264/AAC, original soft tonal accompaniment, clear ticks on quiz only, no sampled/borrowed music. Custom branded cover. Never disclose answer before reveal.
- Promo: free mocks, daily streak, save/share/follow, link in bio, sarkaripe.pages.dev and t.me/sarkaripenursing. Counts only from fresh verified metrics. No copyrighted competitor assets.
- Preserve all previous question and lesson IDs. Exact and near-duplicate stem guard across all published/reserved question content, including paired reservations. Lesson IDs unique across educational formats. Never rewrite evidence or recycle exhausted material. Monitor reserve warnings below three eligible slots; replenish with independent source checks before exhaustion. Prior 20 concepts, 20 original diagrams and 37 verified PYQ adaptations retained for reviewed future uses, not silently published in old slots.
- No production secrets in previews. Validate exact code, real artifacts, all CI; no PR/push preview publication. Temporary media refs separate from main, [CF-Pages-Skip], no forced Git updates. A confirmed pre-intent failure is still occupied and is never automatically retried. Ambiguous intent or unverified permalink requires inspection, never another publish.

## Retained safe publishing and evidence

## Safe publishing

- Only verified official Meta Graph API account @sarkaripe.nursing.
- Preserve approved new six-slot cron/recovery schedule, verified test gate, pause
  variable, account/quota checks, one shared concurrency group,
  write-ahead reservation and publish intent, exact permalink verification,
  and state branch. Every normal and authorized recovery route shares the
  same dated logical slot. No duplicate live test, extra scheduler,
  credential change, force-push or blind retry after unknown publication.
- Do not repeat reserved/published question IDs or exact/near-duplicate
  stems; retain historical evidence. Concept IDs are separately reserved;
  fewer than 3 unused concepts: notify and author verified new topics.
  No automatic recycling. Monitor IMAGE_RESERVE_LOW and PYQ_RESERVE_LOW when fewer than three eligible posts remain; replenish verified distinct material. Maintain the evidence ledger.
- Keep `[CF-Pages-Skip]` on temporary media/state commits; no carousel
  media in main. Test exact source, full readiness and current-base CI;
  never bypass safety or publish as part of a content-only PR.

For detailed source eligibility, account transfer and secret setup read PUBLISHER_RULES.md and README.md.

All future lesson and question explanations use beginner-friendly plain (layman) English: short active sentences and common words, no Hinglish, explain necessary medical terms on first use without giving away an unanswered MCQ. Explain **what it means, why it matters or why the answer is correct, and how it works**; include useful distinctions, examples or memory cues only when supported by the reviewed source. Cover all essential clinical facts and qualifications. Use as much useful detail as fits the approved, readable layout; do not pad, shrink below the existing minimum font size, clip text, or invent medical facts. For concept posts and Reels, use the existing teaching cards in a logical sequence (meaning → mechanism → relevance/application → key takeaway, where appropriate). Apply this to card text, Reel text, captions, future concept authoring and all Gemini prompts/reviews. Existing reviewed concept inventory remains the live source until separately validated new lessons are added.

## Gemini question drafting (original practice only)
- The 07 paired and 20 original MCQ Reels can draft fresh stems and short English explanations using Gemini only when `IG_GEMINI_ENABLED=true` after the free-tier project/key and manual read-only verification have been confirmed. The paired source ID and evidence remain exactly the reserved morning concept fact. The 06, 13, 18 educational six-slide carousels and 22 concept Reel retain their reviewed teaching inventory, layout, timings and source evidence; no AI rewrites of official PYQ material.
- Use the allowlisted free-tier eligible Gemini models, with one source-bound generation and separate model review, and at most one bounded transient model fallback across generation and independent review (including HTTP 429 quota limits). Keep the exact reviewed answer options/key, subject, difficulty, source ID and links. Both the original and generated stems are recorded in the shared ledger. Unavailable key/API, exhausted quota on all allowed attempts, rejected draft, failed independent layman/usefulness review, duplicate or overflow means use the exact original eligible reviewed question in the same scheduled slot. Never retry the publish operation. Gemini explanation limit is 420 characters with actual current-template fit validation; use fewer words when the source only supports a short explanation. No unconstrained clinical facts, grounding, costs, account changes or auto-publishing from a manual verification. Never treat AI review as medical certification.
- Manually run the daily Reel workflow on main to verify Gemini only; this produces a read-only preview artifact, never a live test post. Set the repository secret `GEMINI_API_KEY` from an unbilled free-tier project, then enable the variable only following successful verification. Do not enable billing.


### Easy practice only: approved live MCQ engagement labels
The original scheduled 07 and 20 MCQ Reels use **only explicitly classified Easy** reviewed fact IDs, including the morning concept's reserved paired question. Never re-label Medium/Difficult/Unclassified content as Easy, never substitute an unrelated pair, and fail closed with a reserve warning if no eligible unused Easy item remains. Retain the full Medium/other inventory and historical offline formats unchanged for editorial use. Top artwork keeps the exact `NORCET • Staff Nurse` brand label and subject/difficulty badge, with `NORCET-STYLE PRACTICE • 15 SEC` for original practice and a comment A/B/C/D prompt. Honest source labels only: `Previous Year Question` is reserved for material verified against the official exam paper and final key; do not add a PYQ claim to original or AI-reworded practice. Preserve every time slot, layout, ID, review and publication guard.
