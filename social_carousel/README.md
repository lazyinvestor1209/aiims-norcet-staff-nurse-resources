# SarkariPe Nursing — scheduled carousel publisher

This is a standalone publisher for the previously approved sky-blue six-slide
carousel design. It reads the existing nursing question bank and compiles a curated
reference-backed Easy/Medium fact reserve offline at runtime. It does not
modify learner files, the website, existing CI, deployment configuration, or
any study automations. It uses no paid model, paid image generator, or paid
scheduler. A public repository with the standard GitHub-hosted runner and
Meta's official Instagram API are required.

## Schedule

| IST | GitHub cron (UTC) |
|---|---|
| 06:00 | `30 0 * * *` |
| 11:00 | `30 5 * * *` |
| 14:00 | `30 8 * * *` |
| 18:00 | `30 12 * * *` |
| 22:00 | `30 16 * * *` |

GitHub's schedule is best-effort, not a precise real-time guarantee. The script
skips a slot if execution starts over 90 minutes late. Reruns are blocked.
The initial owner-approved integration ran a verified bootstrap test. Workflow
edits now run preview only; explicit manual dispatch remains available for
account verification. The verified owner-only backup uses the locked issue
#800 after a missed nominal slot. Only a newly created owner command
`recover YYYY-MM-DD HH` for today's IST date, one of 06/11/14/18/22, and a
slot within 90 minutes can reach publication. The command expires after ten
minutes; `probe YYYY-MM-DD HH` validates without credentials or publication.
The backup uses exactly the same existing nominal-slot ledger, pause and
account gates, and concurrency group; it cannot publish a second carousel.
For the December 28, 2026 transition only, the historical 10:00 ledger entry
covers 11:00 (including any ambiguous entry); preserve it without reposting.
Future dates use the regular 11:00 slot.
The test replaces the nearest
slot that day. Subsequent scheduled posts are gated on a durable, verified
test permalink and are paused if `IG_PUBLISH_ENABLED` is set to `false`.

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
   even after a verified test. Account discovery uses
   `graph.facebook.com/{version}/me/assigned_instagram_accounts`. If discovery
   is unavailable, set repository variable `IG_USER_ID` to the actual
   Graph Instagram account ID from the Meta asset, not a Facebook Page ID
   or third-party app's scoped ID. Every run checks its exact username.
4. Merge the reviewed workflow only after PR CI and preview validation pass.
   The narrowly scoped main push workflow runs another preview, then
   independently verifies the token's exact account and publishing quota.
   For additional read-only diagnosis, open Actions → **SarkariPe Nursing
   Instagram carousels** → Run workflow on main with `verify_account` true.
5. The initial approved merge's bootstrap, or a main dispatch with `publish_test`
   true and `verify_account` false, publishes exactly one test
   and verifies its carousel permalink. A durable confirmed test enables
   the next scheduled slots without interactive per-post confirmation unless
   the pause variable is set to `false`. If explicitly paused, set repository
   variable `IG_PUBLISH_ENABLED` to `true` after verifying the test. Set it to
   `false` immediately if you want to pause the scheduled pipeline. This pause
   does not cancel the separately authorized initial test. Do not publish queued
   vidIQ drafts for the same slots; preserve the existing separate editorial
   automation as review-only. No workflow should publish twice to this account.

The system-user access token can expire or be revoked; renew the token
in the secret store before expiry. No token or credential is printed to logs
or written to Git. An expired token, wrong account, absent permission, or
failed validation stops publication.

## Content and rendering

Read [PUBLISHER_RULES.md](PUBLISHER_RULES.md) before changing selection, artwork,
scheduling or integration. It is the portable project playbook.

- Preserve the approved 1080×1350 sky-blue theme, Inter typography, open-book
  logo, blue “Pe”, deeper-blue answer panels, mint answer highlight, and
  Instagram handle on every slide. Add compact exam-provenance and difficulty
  badges to question and answer slides.
- Current question carousels use three distinct, explicitly classified questions. Slides
  1–4 are two question/answer pairs. Slide 5 is always an Easy unanswered
  challenge with four equal options, comment/share/save/follow prompts,
  a directional follow icon, website and Telegram. Never reveal Q3's answer.
  Slide 6 is a dedicated promotional card: verified unique-question count,
  free mocks, daily streaks, save/share CTA, website and social handles.
  Public captions omit the scheduled posting time.
- The 14:00 slot is a concept lesson, with five original visual teaching cards and sixth generic promotional card, not a quiz. Each daily question carousel uses 2 Easy / 1 Medium. Current daily plan is 12 practice questions (8 Easy, 4 Medium) plus one concept. Unknown or conflicting classifications are excluded; no automated Difficult selection or relabelling. Fail closed if required content is exhausted.
- Permanent slot content rules: 06:00 easy-first MCQs; 11:00 reviewed original image-based questions (enabled); 14:00 visual concepts (enabled); 18:00 easy-focused MCQs; 22:00 verified official paper/key past-question mode (enabled). No generic content substitute for either slot.
- Prefer independently adapted, source-linked NORCET questions, then other
  government nursing exams, then existing original clinical-reference
  practice honestly marked **NORCET-style practice**. No guessed exam/session,
  difficulty reassignment or unsupported clinical claims.
- All four options must be distinct and the answer must match the key.
  Preserve the sourced clinical explanation and takeaway, substituting safe
  plain-English wording where possible, without changing medical meaning.
- Rotate chapters; exclude reserved or published question IDs, normalized
  exact stem fingerprints and close lexical variants. Retain earlier history
  and capture normalized stem text for new reservations. Two externally
  published stems are seeded; the cardiovascular bank remains excluded
  because an earlier cardiac post has not been fully reconciled.
  Unrecorded external posts and semantic paraphrases still require review.
- The sixth-slide promotion uses the verified unique scoreable-question
  threshold only while its dated brand snapshot is fresh; otherwise it
  displays non-numeric benefits. It never reveals the bonus answer.

## Concept inventory and replenishment

The 11:00 selector uses twenty original checked SVG diagrams: ten from the existing active instrument bank and ten original social-only schematic diagrams in `social_carousel/diagrams/`. Each exact source and asset identity is pinned, with reviewed clinical reference in `additional_image_bank.py`; no new website scoring or claimed historical exam provenance. Inkscape renders only safe local vectors. The 22:00 selector uses exact reviewed official question paper/final-key evidence: national BHU Nursing Officer 2019 independent adaptations first (social only), followed by named Kerala PSC Staff Nurse adaptations pinned to active source files. It never uses generic recalled questions or invents NORCET attribution. Both reserve their stable IDs and question stems before uploading; each diagram asset blob is stored separately. Monitor IMAGE_RESERVE_LOW and PYQ_RESERVE_LOW below three eligible posts and replenish the reviewed pool before exhaustion; no auto-recycling or fallback to a different content format. Current verified reserve: 37 reviewed adaptations (26 national BHU, 11 state Kerala PSC), 23 Easy and 14 Medium; up to 11 complete 2E1M posts before any historical reservations. Ten-day readiness renders ten verified sets and unit tests exhaust the full reserve.

The 14:00 selector reserves each `concept_id` in the existing durable `ledger.json` slot before sending media. It never touches MCQ IDs/stems or reuses a reserved concept. `concept_lessons.py` contains 20 reviewed, authoritative-source-linked lessons and original illustrations drawn from approved brand primitives. The 10-day readiness check renders the first ten unused lessons plus promotion, and unit tests render all 100 teaching cards. Monitor `CONCEPT_RESERVE_LOW` when fewer than three unused lessons remain, notify the maintainer/user and add new verified distinct lessons before exhaustion. Exhausted inventory fails closed; never silently recycle a lesson or pass off an unchecked AI topic as verified.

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
If the test was published but permalink verification failed, dispatch
`publish_test` again: a new dispatch only checks the existing media ID,
never sends another post. Scheduling stays gated until verification succeeds.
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
The GitHub pull-request job validates the real bank across 50 slots over ten
consecutive dates, with 120 unique practice questions (80 Easy, 40 Medium) and 10 distinct visual concept lessons.
It also renders every reserve fact as a question/answer pair and every Easy
fact as an unanswered bonus card.

Official setup references:
- https://developers.facebook.com/docs/graph-api/reference/user/assigned_instagram_accounts/
- https://developers.facebook.com/docs/business-management-apis/system-users/install-apps-and-generate-tokens/
- https://developers.facebook.com/docs/graph-api/reference/shadow-ig-user/content_publishing_limit/
- https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#onschedule

