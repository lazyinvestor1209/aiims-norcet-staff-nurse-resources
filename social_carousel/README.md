# JustMockAI Nursing — scheduled carousel publisher

This is a standalone publisher for the previously approved sky-blue six-slide
carousel design. It reads the existing nursing question bank and compiles a curated
reference-backed Easy/Medium fact reserve offline at runtime. It does not
modify learner files, the website, existing CI, deployment configuration, or
any study automations. It uses no paid model, paid image generator, or paid
scheduler. A public repository with the standard GitHub-hosted runner and
Meta's official Instagram API are required.

## Schedule

## Latest owner-approved common schedule (prospective candidate; not activated)

Exactly three Reels and one carousel, four posts daily per account, at identical IST times:

| IST | Format | UTC |
| --- | --- | --- |
| 06:00 | Narrated reviewed MCQ Reel | 00:30 |
| 10:00 | Original six-slide concept carousel (+ promo) | 04:30 |
| 16:00 | Narrated reviewed MCQ Reel | 10:30 |
| 20:00 | Narrated reviewed concept Reel | 14:30 |

The prospective nominal-date epoch is 2027-01-02 IST; move it forward as a whole day if exact integration/CI/release checks are not ready before 06:00. No 07/13/14/18/22 slots on new-profile dates. Every date before this epoch (including the six-slot middle profile) keep their original nominal format, owner recovery route/key, state history and approved waivers. New nominal keys remain immutable. Every Reel uses the same stock Gemini Flash-Lite TTS Kore Indian female voice and useful source-reviewed explanations. Keep a clear 15-second solving timer, original quiet tick sound only while countdown runs, and never reveal the second challenge answer. Instagram narration only (both accounts): read the question and all answer options in clear Indian English, then explain the answer, concept, or news in simple everyday spoken Hindi with the same Kore Indian female voice. Keep medically precise Nursing terms accurate; pronounce English medical terms naturally instead of inventing literal Hindi translations. English-subject SSC questions and options stay in English on screen. This is audio narration guidance, not a change to website exam-language, bilingual eligibility, question-bank, or existing article policies. Realistic AI audio must be explicitly disclosed using the supported official Meta publishing field at a verified API version plus plain caption disclosure. No voice substitution, silent downgrade or paid API fallback. Preserve same existing verified account IDs, locked owner gates, write-ahead reservation/intent, and deduplication. Free-tier project isolation and hard Pacific-day quota evidence required; no new spend or account access. A durable per-nominal voice attempt reservation prevents duplicate/retry of ambiguous TTS calls; watchdog and owner fallback must hold for reconciliation rather than comment again. The 10:00 carousel remains six static readable swipeable images; owner prefers soft original or rights-cleared music only when a supported, independently verified mechanism exists. Never inject undocumented audio fields or replace carousel with a video. This draft does not activate narration or scheduling; coordinate release, watchdog, all user-approved fallback automations and exact actual verification first.

## Historical pre-31-Dec schedule (retained)

| IST | Format | UTC |
| --- | --- | --- |
| 06:00 | Five concept teaching cards + promo; reserve distinct 07 quiz | 00:30 |
| 07:00 | Paired first MCQ Reel on verified 06 topic, plus distinct unanswered MCQ | 01:30 |
| 13:00 | Five original visual teaching cards + promo | 07:30 |
| 18:00 | Five detailed revision cards + promo | 12:30 |
| 20:00 | Original source-reviewed two-question nursing MCQ Reel | 14:30 |
| 22:00 | Animated concept Reel, original gentle focus instrumental | 16:30 |

The six-slot schedule supersedes the historical 06/11/14/18/22 carousel routine and single 20:15 Reel proposal. No backfill or extra tests. Historical ledger entries and approved inventories stay intact. The 06 and 07 windows are 45 minutes; other slots 90 minutes. Native cron best effort; owner-locked #800 carousel recover YYYY-MM-DD HH and #820 reel-recover YYYY-MM-DD HH only for current eligible slot, fresh <=10 min; no occupied-slot replay. Preserve shared sarkaripe-instagram-publisher lock, pause variables, verified bootstrap, exact account/quota, immutable shared used IDs/stems, durable write-ahead publishing intent, single API publish, exact permalink and no blind retry.

## One-time authorization and activation (owner)

1. Open [Meta for Developers](https://developers.facebook.com/apps/) and create
   or select an app owned by the SarkariPe account. Set up Instagram API with
   Unified Login (Facebook Login for Business), General configuration and a
   system-user access token. Assign the professional Instagram asset
   **@sarkaripe.nursing** and grant `instagram_basic` and
   `instagram_content_publish` to the token, with the content task on the
   Instagram asset. App role/access and any required
   Meta review or business verification depend on the app configuration.
2. In the official Meta dashboard, obtain a suitable system-user
   access token. Never share it in chat, paste it into code, or commit it.
   A vidIQ token is not interchangeable with a separate Meta app token.
3. In this repository's **Settings → Secrets and variables → Actions**, add
   repository **secret** `IG_ACCESS_TOKEN`. The default API version is
   `v25.0`; override with the repository variable `IG_API_VERSION` if Meta
   indicates another supported version. Leave `IG_PUBLISH_ENABLED` unset
   (the verified-test gate prevents scheduling) or set it to `false` to pause
   even after a verified test. Required: set repository variable `IG_USER_ID`
   to the numeric Graph Instagram account ID from the actual Nursing Meta asset,
   not a Facebook Page ID or third-party scoped ID. The Nursing scheduler never
   falls back to account discovery (`me/assigned_instagram_accounts`), because
   permission for that edge may be unavailable even when direct publishing is
   authorized. Exact account ID and username plus quota are read before any
   Gemini generation or rendering, then reverified before reservation and
   publish intent. Missing/invalid configuration fails closed. If Meta revokes
   token/asset permissions, restore authorization and run read-only verification.
4. Merge the reviewed workflow only after PR CI and preview validation pass.
   The narrowly scoped main push workflow runs another preview, then
   independently verifies the token's exact account and publishing quota.
   For additional read-only diagnosis, open Actions → **SarkariPe Nursing
   Instagram carousels** → Run workflow on main with `verify_account` true.
5. The historical initial test was published and verified; the durable bootstrap remains mandatory. New live test dispatch is permanently disabled. Read-only account verification remains available. Scheduled posts require the existing validated bootstrap, and `IG_PUBLISH_ENABLED=false` pauses ordinary publishing. `IG_REEL_PUBLISH_ENABLED=false` pauses Reels alone. Do not publish queued vidIQ drafts for the same slots. No workflow should publish twice to this account.

The system-user access token can expire or be revoked; renew the token
in the secret store before expiry. No token or credential is printed to logs
or written to Git. An expired token, wrong account, absent permission, or
failed validation stops publication.

## Content and artwork
- Three carousels: 06 clear concept, 13 original clinical diagram-led concept, 18 detailed revision with application and takeaway. Five teaching cards + sixth promotional card. Approved 1080x1350 sky-blue theme, original logo, Inter, footer and handle. Use exact visible top label `NORCET • Staff Nurse` on every teaching/promo slide and Reel including cover; generic exam-preparation label, never a historical PYQ claim. No posting time, copied illustrations, invented provenance or generic substitution. Include exact official/primary sources, easy plain English; use authenticated independently adapted past-question material when relevant and only with official question paper and final key. Related practice is never called a verified PYQ.
- Three Reels: 07 linked to the same-day successfully published 06 concept; distinct reviewed question reserved before carousel publish; never substitute unrelated question. 20 original reviewed MCQ Reel. Both 07 and 20: 15s Question 1 countdown, 15s Question 1 answer with source-bound rationale, 15s distinct Question 2 countdown (comment A/B/C/D; no answer revealed), 8s full-platform branded promotion; 53s total. 22 distinct animated source-reviewed concept, five 9s teaching steps + 5s promotion, 50s total. 1080x1920 H264/AAC, original soft tonal accompaniment, clear ticks on quiz only, no sampled/borrowed music. Custom branded cover. Never disclose answer before reveal.
- Promo: free mocks, daily streak, save/share/follow, link in bio, www.justmockai.com and t.me/sarkaripenursing. Counts only from fresh verified metrics. No copyrighted competitor assets.
- Preserve all previous question and lesson IDs. Exact and near-duplicate stem guard across all published/reserved question content, including paired reservations. Lesson IDs unique across educational formats. Never rewrite evidence or recycle exhausted material. Monitor reserve warnings below three eligible slots; replenish with independent source checks before exhaustion. Prior 20 concepts, 20 original diagrams and 37 verified PYQ adaptations retained for reviewed future uses, not silently published in old slots.
- No production secrets in previews. Validate exact code, real artifacts, all CI; no PR/push preview publication. Temporary media refs separate from main, [CF-Pages-Skip], no forced Git updates. A confirmed pre-intent failure is still occupied and is never automatically retried. Ambiguous intent or unverified permalink requires inspection, never another publish.

## Concept inventory and replenishment

The historical 11:00 offline selector retained in the repository uses twenty original checked SVG diagrams: ten from the existing active instrument bank and ten original social-only schematic diagrams in `social_carousel/diagrams/`. Each exact source and asset identity is pinned, with reviewed clinical reference in `additional_image_bank.py`; no new website scoring or claimed historical exam provenance. Inkscape renders only safe local vectors. The historical 22:00 offline selector uses exact reviewed official question paper/final-key evidence: national BHU Nursing Officer 2019 independent adaptations first (social only), followed by named Kerala PSC Staff Nurse adaptations pinned to active source files. It never uses generic recalled questions or invents NORCET attribution. Both reserve their stable IDs and question stems before uploading; each diagram asset blob is stored separately. Monitor IMAGE_RESERVE_LOW and PYQ_RESERVE_LOW below three eligible posts and replenish the reviewed pool before exhaustion; no auto-recycling or fallback to a different content format. Current verified reserve: 37 reviewed adaptations (26 national BHU, 11 state Kerala PSC), 23 Easy and 14 Medium; up to 11 complete 2E1M posts before any historical reservations. Ten-day readiness renders ten verified sets and unit tests exhaust the full reserve.

The historical 14:00 offline selector reserves each `concept_id` in the existing durable `ledger.json` slot before sending media. It never touches MCQ IDs/stems or reuses a reserved concept. `concept_lessons.py` contains 20 reviewed, authoritative-source-linked lessons and original illustrations drawn from approved brand primitives. The 10-day readiness check renders the first ten unused lessons plus promotion, and unit tests render all 100 teaching cards. Monitor `CONCEPT_RESERVE_LOW` when fewer than three unused lessons remain, notify the maintainer/user and add new verified distinct lessons before exhaustion. Exhausted inventory fails closed; never silently recycle a lesson or pass off an unchecked AI topic as verified.


## Offline MCQ generation and replenishment

`verified_facts.tsv` is a curated reserve of original nursing fundamentals
and exam-pattern Easy and Medium facts. `fact_bank.py` turns the fact cue
into a question with a fixed template, shuffles four reviewed choices
deterministically and calculates the matching answer letter. Each row has
a stable fact ID, explicit difficulty, source key, one correct answer and
three checked distractors, original plain-English explanation and takeaway.
The initial reserve contains 71 Easy and 39 Medium facts. The references
are NIH/NCI SEER training pages and CDC infection-control guidance (US
guidance explicitly identified where relevant), checked on 2026-12-28.
These are educational originals, not claimed past-paper questions or
independently clinician-certified material.

The code needs no external AI model, network calls or paid credentials to
compile MCQs. It cannot invent unlimited new clinically reliable facts:
keep adding distinct source-checked facts, or eligible published bank
questions, to sustain daily publishing. Fact IDs are immutable and use the
same ledger as the existing question bank. Rewording or reshuffling never
creates a fresh eligible fact. Source-linked NORCET and other exams keep
selection priority. Never import a draft simply because it contains a
reference URL.

## State, public assets, and failure recovery

A separate orphan branch `sarkaripe-social-publisher-state` records non-secret
slot, question, evidence and publication IDs and the one-time activation gate.
The scheduler publishes six
public JPEGs on a short-lived orphan ref under
`sarkaripe-social-media/YYYY-MM-DD-HH`, then provides their public image URLs to
Meta. After a confirmed publication it deletes only the temporary ref it
created. Only the ledger remains in the durable branch. Uncertain or failed
uploads intentionally retain the media ref for investigation; prune manually
after reconciliation. GitHub may retain unreachable objects for a period.
No image assets are committed to the website's default branch. A separate
external deployment service may notice newly pushed branches; every ledger
and media commit uses the `[CF-Pages-Skip]` Cloudflare Pages skip prefix.
Ensure its production branch stays main and exclude these prefixes from
preview builds if needed. No deployment settings are modified by this change.

Before sending `media_publish`, the publisher commits a write-ahead
`publishing` marker. A lost response or crash is not retried blindly. A
repeated or ambiguous slot refuses to create a second public post, and a
missing access token cannot create anything. Inspect the account, Meta's
container and media history and the state branch before manually reconciling
an ambiguous status. Do not delete the state branch or remove used hashes to
force a retry. A successful API response records the media ID and attempts
a verified permalink lookup; a permalink lookup error does not trigger republishing.
A missing or unverified historic bootstrap is a blocker requiring read-only reconciliation, never a new live test. Any newly published slot without verified permalink blocks further publications until safe reconciliation.
Git push operations never force-push the durable ledger or touch main.

## Local / CI dry run

Install Pillow, Inkscape, fontconfig and Inter (on Ubuntu, `python3-pil`,
`inkscape`, `fonts-inter`). From repository root:
```sh
python3 -m unittest discover -s social_carousel -p 'test_*.py' -v
python3 social_carousel/verify_daily.py
python3 social_carousel/publisher.py --dry-run --slot 6
```
This creates six portrait JPEGs, caption and evidence in `social-preview/`.
No network publishing, repository mutation, or secret is needed for a preview.
The GitHub pull-request job retains historical-format readiness across 50 offline slots over ten
consecutive dates, with 120 unique practice questions (80 Easy, 40 Medium) and 10 distinct visual concept lessons.
It also renders every reserve fact as a question/answer pair and every Easy
fact as an unanswered bonus card.

Official setup references:
- https://developers.facebook.com/docs/graph-api/reference/shadow-ig-user/
- https://developers.facebook.com/docs/graph-api/reference/shadow-ig-user/content_publishing_limit/
- https://developers.facebook.com/docs/business-management-apis/system-users/install-apps-and-generate-tokens/
- https://developers.facebook.com/docs/graph-api/reference/shadow-ig-user/content_publishing_limit/
- https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#onschedule


All future lesson and question explanations use short beginner-friendly plain (layman) English sentences; explain unavoidable medical jargon, never use Hinglish, and retain clinical accuracy and source evidence. This applies equally to Reel text/captions and carousel cards/captions.


### Gemini rollout (read-only acceptance first)
All six scheduled slots use Gemini-first source-bound wording with repository secret `GEMINI_API_KEY` and variable `IG_GEMINI_ENABLED=true`. The MCQ Reels draft stems/explanations; the three education carousels and concept Reel draft five explanations and memory cues while preserving the reviewed lesson identity, title, diagram, applications and sources. Use an unbilled free-tier project. Run the carousel manual workflow on main with verify_gemini and slot 6, 13 or 18; run the daily Reel workflow with slot 20 (MCQ) or 22 (concept). These jobs have no Instagram credentials or state-write permissions. Confirm `GEMINI_VERIFIED` and inspect artifacts before enabling the variable. Gemini failure falls back to the exact preselected reviewed source; schedule, layouts and publisher gates remain intact.


### Quota and readability regression checks
Every post uses a bounded three-call maximum (generation, distinct-model review, and at most one alternate call for transient failure at either stage). HTTP 429/usage-limit failures on remaining allowed attempts, reviewer rejection, credentials/network failures and layout overflow render the same eligible reviewed bank question or lesson for scheduled delivery. The read-only Gemini acceptance test fails explicitly rather than treating fallback as proof of AI. Offline tests simulate real HTTP 429 responses and verify that scheduling, source identity, ledger, and one-publication guard remain intact. No provider calls are made during PR tests.

All new concept/MCQ explanations follow the standing plain-English teaching rules in SKILL.md. Gemini's answer draft is source-bound, capped at 420 characters and independently reviewed for layman clarity and meaningful explanation; final acceptance also checks actual font fit in the unchanged template. Concept drafts use the same reviewed inventory and fixed illustrations, preserve topic and clinical details, and validate five source-bound cards in one batch; font-fit checks and an independent review reject the whole draft if any card fails. Logs and ledger provenance distinguish Gemini from the verified-bank fallback.


### Easy practice only: approved live MCQ engagement labels
The scheduled 07 and 20 MCQ Reels use explicitly classified Easy Question 1, retaining the morning concept's exact reserved pair. Question 2 is a distinct, unreserved, source-reviewed Easy question, with occasional Medium where available. Never relabel difficulty, substitute the paired question, repeat an already used fact, or reveal Question 2's answer in the video, caption, cover or public evidence. Reserve both question IDs and stem identities in the same durable slot before media publication. Fail closed with a reserve warning if two eligible distinct reviewed facts are unavailable. Retain historical formats unchanged. Top artwork keeps the exact `NORCET • Staff Nurse` brand label.

## Nursing visual identity migration

Keep all existing sky-blue layouts, typography, timing, promotional cards, official source and education safeguards. Render **JustMock** in navy `#163B66` and **AI** in violet `#6D28D9` on the light header, using the website's exact open-book/check icon. Use `www.justmockai.com` and the `#JustMockAINursing` caption hashtag. Use the verified current handle only after a direct Graph `id,username` read confirms the same immutable original Nursing ID; reject unknown usernames or account IDs and fail closed if the username changes mid-run. Offline previews have no Meta access and use the legacy fallback; the renamed handle is verified by simulated local identity in tests. Existing account ID/secret names, issue #800, schedules, state branch, ledgers, post history, and Telegram link are unchanged. No automatic account rename or live test. Exams' legacy shared helper branding remains independent.

The final MCQ Reel promotion is eight seconds and uses the approved full platform card: JustMockAI open-book wordmark, current confirmed handle and website, source-verified unique question and full/chapter mock counts (omit stale stats), free practice, daily streaks, accuracy/performance, daily/weekly history and warm save/follow CTA. The first answer presents correct answer, source-bound why and memory cue in three readable blocks. Captions preserve complete reviewed rationales, relevant alternative choices and source references within Instagram limits; teaching captions include all five reviewed explanations and memory cues where they fit. No generated new clinical claims, no answer to the final challenge, and no change to carousel/concept schedule or concept Reel duration.
