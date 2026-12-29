# SarkariPe Nursing — scheduled carousel publisher

This is a standalone publisher for the previously approved sky-blue six-slide
carousel design. It reads the existing nursing question bank and compiles a curated
reference-backed Easy/Medium fact reserve offline at runtime. It does not
modify learner files, the website, existing CI, deployment configuration, or
any study automations. It uses no paid model, paid image generator, or paid
scheduler. A public repository with the standard GitHub-hosted runner and
Meta's official Instagram API are required.

## Schedule

| IST | Format | UTC |
| --- | --- | --- |
| 06:00 | Original reviewed Easy timed MCQ Reel | 00:30 |
| 08:00 | Five concept teaching cards + promo | 02:30 |
| 13:00 | Original image-based MCQ carousel (image Q1, two reviewed companion questions + promo) | 07:30 |
| 18:00 | Original reviewed Easy timed MCQ Reel | 12:30 |
| 20:00 | Five concept teaching cards + promo | 14:30 |
| 22:00 | Original reviewed Easy timed MCQ Reel | 16:30 |

Asia/Kolkata daily. This six-slot schedule supersedes the prior paired 06/07 and 22 concept Reel schedule. Cutover 29 Dec 2026: first new carousel 13:00 and first new Reel 18:00; no earlier backfill. Thereafter all six nominal slots; no extra tests or permanent manual publication. Historical ledger and reviewed inventories stay intact, including the verified one-time manual carousel. The 06 Reel has a 45-minute window; other slots 90 minutes. Native cron best effort; owner-locked #800 carousel recover YYYY-MM-DD HH (08/13/20) and #820 reel-recover YYYY-MM-DD HH (06/18/22) only for the current eligible slot, fresh <=10 min; no occupied-slot replay. Preserve shared sarkaripe-instagram-publisher lock, pause variables, verified bootstrap, exact account/quota, immutable shared used IDs/stems, durable write-ahead publishing intent, single API publish, exact permalink and no blind retry.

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
- Three carousels: 08 and 20 source-reviewed concept lessons, five teaching cards plus sixth promotional card; 13 image-based MCQ practice, Q1 uses a pinned original checked SVG, answer/reasoning on slide 2, companion MCQ on slide 3 and answer/reasoning on slide 4, Easy bonus question on slide 5 and promo on slide 6. Preserve two Easy + one Medium, detailed simple-English explanation/key, honest practice label and clinical evidence; never show answers on question cards. Approved 1080x1350 sky-blue theme, original logo, Inter, footer and handle. Exact visible top label `NORCET • Staff Nurse`; never add fake PYQ provenance or exam year. No posting time, copied artwork or unverified image generation.
- Three standalone timed MCQ Reels: 06, 18 and 22, each a distinct explicitly Easy reviewed original fact, 15 seconds to guess, then reveal with a clear answer and source-supported rationale, 27 seconds total. 1080x1920 H264/AAC, original soft tonal accompaniment and countdown ticks, branded cover, no borrowed music. Never disclose answer before reveal. No morning pair dependency or future-pair reservation; old actual pair reservations remain held.
- Promo: free mocks, daily streak, save/share/follow, link in bio, sarkaripe.pages.dev and t.me/sarkaripenursing. Counts only from fresh verified metrics. No copyrighted competitor assets.
- Preserve all previous question, image and lesson IDs and previous actual paired reservations. Exact and near-duplicate stem guard across published/reserved content; unique concept IDs across formats. No automatic repeat or unreviewed fallback. Replenish with independently reviewed original content before reserve drops below 10 days: 20 concepts (2/day), 10 pinned image MCQs (1/day), 30 Easy reviewed Reel facts (3/day). These are finite inventories, not guarantees of infinite supply.
- No production secrets in previews. Validate exact code, real artifacts, all CI; no PR/push preview publication. Temporary media refs separate from main, [CF-Pages-Skip], no forced Git updates. A confirmed pre-intent failure is still occupied and is never automatically retried. Ambiguous intent or unverified permalink requires inspection, never another publish.

## Concept inventory and replenishment

The active 13:00 image MCQ selector and retained historical 11:00 offline format use twenty original checked SVG diagrams: ten from the existing active instrument bank and ten original social-only schematic diagrams in `social_carousel/diagrams/`. Each exact source and asset identity is pinned, with reviewed clinical reference in `additional_image_bank.py`; no new website scoring or claimed historical exam provenance. Inkscape renders only safe local vectors. The historical 22:00 offline selector uses exact reviewed official question paper/final-key evidence: national BHU Nursing Officer 2019 independent adaptations first (social only), followed by named Kerala PSC Staff Nurse adaptations pinned to active source files. It never uses generic recalled questions or invents NORCET attribution. The live 13:00 carousel reserves stable IDs and question stems before uploading; each diagram asset blob is stored separately. Historical PYQ previews do not upload. Monitor IMAGE_RESERVE_LOW below ten eligible image posts and historical PYQ_RESERVE_LOW below three eligible posts and replenish the reviewed pool before exhaustion; no auto-recycling or fallback to a different content format. Current verified reserve: 37 reviewed adaptations (26 national BHU, 11 state Kerala PSC), 23 Easy and 14 Medium; up to 11 complete 2E1M posts before any historical reservations. Ten-day readiness renders ten verified sets and unit tests exhaust the full reserve.

The active 08/20 concept selectors and retained historical 14:00 offline format reserve each `concept_id` in the existing durable `ledger.json` slot before sending media. They never touch MCQ IDs/stems or reuse a reserved concept. `concept_lessons.py` contains 20 reviewed, authoritative-source-linked lessons and original illustrations drawn from approved brand primitives. The current ten-day readiness check renders twenty distinct concepts plus promotion and ten distinct image MCQ carousels; the historical concept tests retain their original coverage. Monitor `CONCEPT_RESERVE_LOW` when fewer than twenty unused lessons remain (ten days at two per day), notify the maintainer/user and add new verified distinct lessons before exhaustion. Exhausted inventory fails closed; never silently recycle a lesson or pass off an unchecked AI topic as verified.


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
python3 social_carousel/publisher.py --dry-run --slot 8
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
Gemini-first source-bound wording applies to the 06/18/22 timed MCQ Reels and 08/20 concept carousels when enabled. The 13 image MCQ uses the exact reviewed original image, question and key; no unverified AI diagram or clinical fact. Preserve exact immutable source facts, options/key, concept IDs and diagram identifiers. Existing free-tier Gemini project only; manual carousel AI verification slot 8 or 20, daily Reel slot 6/18/22. Image MCQ slot 13 is offline reviewed-bank preview. No credentials or state writes in previews; Gemini failures use the exact preselected reviewed source or fail closed.


### Quota and readability regression checks
Every post uses a bounded three-call maximum (generation, distinct-model review, and at most one alternate call for transient failure at either stage). HTTP 429/usage-limit failures on remaining allowed attempts, reviewer rejection, credentials/network failures and layout overflow render the same eligible reviewed bank question or lesson for scheduled delivery. The read-only Gemini acceptance test fails explicitly rather than treating fallback as proof of AI. Offline tests simulate real HTTP 429 responses and verify that scheduling, source identity, ledger, and one-publication guard remain intact. No provider calls are made during PR tests.

All new concept/MCQ explanations follow the standing plain-English teaching rules in SKILL.md. Gemini's answer draft is source-bound, capped at 420 characters and independently reviewed for layman clarity and meaningful explanation; final acceptance also checks actual font fit in the unchanged template. Concept drafts use the same reviewed inventory and fixed illustrations, preserve topic and clinical details, and validate five source-bound cards in one batch; font-fit checks and an independent review reject the whole draft if any card fails. Logs and ledger provenance distinguish Gemini from the verified-bank fallback.


### Easy practice only: approved live MCQ engagement labels
The live 06, 18 and 22 timed MCQ Reels use only explicitly classified Easy reviewed original fact IDs. No relabelling, future-pair reservation, repeat, or substitution of another format. Replenish below 30 eligible facts; fail closed at exhaustion. Existing NORCET-style practice badge, difficulty label, 15-second decision time, and comment CTA remain. Verified PYQ claims require exact official paper and final key.
