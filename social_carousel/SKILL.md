# SarkariPe Nursing Instagram skill

Project-local guide. Read [PUBLISHER_RULES.md](PUBLISHER_RULES.md) and [README.md](README.md), not a system-installed skill.

| IST | Format | UTC |
| --- | --- | --- |
| 06:00 | Original reviewed Easy timed MCQ Reel | 00:30 |
| 08:00 | Five concept teaching cards + promo | 02:30 |
| 13:00 | Original image-based MCQ carousel (image Q1, two reviewed companion questions + promo) | 07:30 |
| 18:00 | Original reviewed Easy timed MCQ Reel | 12:30 |
| 20:00 | Five concept teaching cards + promo | 14:30 |
| 22:00 | Original reviewed Easy timed MCQ Reel | 16:30 |

Asia/Kolkata daily. This six-slot schedule supersedes the prior paired 06/07 and 22 concept Reel schedule. Cutover 29 Dec 2026: first new carousel 13:00 and first new Reel 18:00; no earlier backfill. Thereafter all six nominal slots; no extra tests or permanent manual publication. Historical ledger and reviewed inventories stay intact, including the verified one-time manual carousel. The 06 Reel has a 45-minute window; other slots 90 minutes. Native cron best effort; owner-locked #800 carousel recover YYYY-MM-DD HH (08/13/20) and #820 reel-recover YYYY-MM-DD HH (06/18/22) only for the current eligible slot, fresh <=10 min; no occupied-slot replay. Preserve shared sarkaripe-instagram-publisher lock, pause variables, verified bootstrap, exact account/quota, immutable shared used IDs/stems, durable write-ahead publishing intent, single API publish, exact permalink and no blind retry.

## Content and artwork
- Three carousels: 08 and 20 source-reviewed concept lessons, five teaching cards plus sixth promotional card; 13 image-based MCQ practice, Q1 uses a pinned original checked SVG, answer/reasoning on slide 2, companion MCQ on slide 3 and answer/reasoning on slide 4, Easy bonus question on slide 5 and promo on slide 6. Preserve two Easy + one Medium, detailed simple-English explanation/key, honest practice label and clinical evidence; never show answers on question cards. Approved 1080x1350 sky-blue theme, original logo, Inter, footer and handle. Exact visible top label `NORCET • Staff Nurse`; never add fake PYQ provenance or exam year. No posting time, copied artwork or unverified image generation.
- Three standalone timed MCQ Reels: 06, 18 and 22, each a distinct explicitly Easy reviewed original fact, 15 seconds to guess, then reveal with a clear answer and source-supported rationale, 27 seconds total. 1080x1920 H264/AAC, original soft tonal accompaniment and countdown ticks, branded cover, no borrowed music. Never disclose answer before reveal. No morning pair dependency or future-pair reservation; old actual pair reservations remain held.
- Promo: free mocks, daily streak, save/share/follow, link in bio, sarkaripe.pages.dev and t.me/sarkaripenursing. Counts only from fresh verified metrics. No copyrighted competitor assets.
- Preserve all previous question, image and lesson IDs and previous actual paired reservations. Exact and near-duplicate stem guard across published/reserved content; unique concept IDs across formats. No automatic repeat or unreviewed fallback. Replenish with independently reviewed original content before reserve drops below 10 days: 20 concepts (2/day), 10 pinned image MCQs (1/day), 30 Easy reviewed Reel facts (3/day). These are finite inventories, not guarantees of infinite supply.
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

## Gemini-first source-bound content drafting
- Gemini-first source-bound wording applies to the 06/18/22 timed MCQ Reels and 08/20 concept carousels when enabled. The 13 image MCQ uses the exact reviewed original image, question and key; no unverified AI diagram or clinical fact. Preserve exact immutable source facts, options/key, concept IDs and diagram identifiers. Never send credentials, private data or official PYQ material to Gemini.
- One draft request and distinct-model review per post; at most one alternate model call for transient HTTP/network failure across both stages (including 429 quota). Never more than three requests per slot. Keep immutable MCQ options/key, difficulty, ID and original/generated hashes. Review all concept cards for clinical fidelity, qualifiers, diagram consistency, simple English and meaning/why/how. Reject the entire draft if any card fails validation or actual approved layout fit, or if the API/key/quota is unavailable. Use the same selected original reviewed lesson or question, not another model-generated fact. Log `GEMINI_REVIEWED` or `GEMINI_FALLBACK` and record the provenance in the shared ledger; never retry the publish operation or relax source, safety or recovery gates. No new clinical facts, unchecked sources, paid services or fabricated PYQ claims.
- Read-only manual Gemini verification: on main choose carousel slot 8 or 20 with verify_gemini (not verify_account); choose daily Reel slot 6, 18 or 22. Image MCQ slot 13 supports an offline reviewed-bank preview, not Gemini acceptance. Accepted generation logs GEMINI_VERIFIED; fallback fails manual AI acceptance. Existing free-tier project/key only; no billing or Instagram mutation.


### Easy practice only: approved live MCQ engagement labels
The live 06, 18 and 22 timed MCQ Reels use only explicitly classified Easy reviewed original fact IDs. No relabelling, future-pair reservation, repeat, or substitution of another format. Replenish below 30 eligible facts; fail closed at exhaustion. Existing NORCET-style practice badge, difficulty label, 15-second decision time, and comment CTA remain. Verified PYQ claims require exact official paper and final key.

## Nursing account configuration (mandatory)

Set repository Actions variable `IG_USER_ID` to the numeric Instagram Graph account ID for `@sarkaripe.nursing`, and use the existing `IG_ACCESS_TOKEN` secret. Nursing live and read-only account verification use direct identity and quota reads, never discovery. Verify before content generation/render, again before state reservation, and again before durable publish intent. Missing configuration, incorrect account or unavailable quota fails closed; token or asset permission revocation still requires reauthorization. Keep values out of source/logs. Do not apply these Nursing settings to the separate Exams publisher.
