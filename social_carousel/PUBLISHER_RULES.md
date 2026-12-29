# SarkariPe Nursing — permanent Instagram publishing rules

Publish only to verified @sarkaripe.nursing via official Meta Graph API. No paid model, scheduler or service.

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
- No production secrets in previews. Validate exact code, real artifacts, all CI; no PR/push preview publication. Temporary media refs separate from main, [CF-Pages-Skip], no forced Git updates. Exact checkout of current main and recovery freshness are rechecked before intent. All new confirmed media require verified permalink before cleanup or subsequent publication; the three previously verified historical carousel media/permalink pairs are pinned exactly rather than broadly grandfathered. A confirmed pre-intent failure is still occupied and is never automatically retried. Ambiguous intent or unverified permalink requires inspection, never another publish.

## Retained operational and editorial safeguards

The following preserved details apply to current formats where relevant. Any historical question-carousel layout, time, or inventory is offline only; the six-slot table above prevails.

## 3. Question eligibility, difficulty and source labels

Read existing independently authored/adapted, published nursing materials
under `Chapters/*/Previous-Year-Questions/` and `Chapters/*/MCQs/`.
Use question-level source and clinical-reference records, not invented
questions or exam attributions. Prefer source-linked NORCET items first,
then source-linked other nursing officer/staff nurse exams, then
clinically supported original exam-pattern questions. Rotate subjects
and prefer concise explanations among equally ranked choices.

Every question and answer card includes a compact difficulty badge:
green Easy, amber Medium, or rose Difficult. Read explicit question
metadata only; normalize explicitly labelled Hard to Difficult. Reject
unclassified or contradictory labels; do not reclassify to fill a quota.
Historical three-question practice pattern is two Easy and one Medium; Q3 is
always Easy, and the concept slot contributes no questions to the ratio.
No difficult items are selected automatically. A missed slot does not
justify an extra post. Fail closed if required unused content or a fitting
design is unavailable.

Use a small exam badge based on actual stored provenance. Include recorded
NORCET session/year or other staff nurse exam where available, and qualify
independent adaptations as **Source-based** or **Recall-based** as
appropriate. Do not claim an exam number/year if the evidence doesn't
establish it. For original questions use **NORCET-style practice**, explicitly
not PYQ. Do not claim exact official exam wording. For historically dedicated verified-PYQ formats and future authenticated use, only an independently checked official paper AND matching final answer key may justify a genuine previous-year label; exclude withdrawn/invalid questions and keep exam/year blank when not established, with no PYQ claim otherwise. Preserve question ID,
source path and reference URLs in the audit ledger. Exclude held,
unsupported, mismatched or unverified material.

### Offline generation and ongoing reserve expansion

The scheduled runner also compiles original, source-checked Easy and Medium
MCQs from `social_carousel/verified_facts.tsv` via `fact_bank.py`. Each
stable fact ID has a vetted cue, correct answer, three distinct distractors,
difficulty, explanation, takeaway and inspected authoritative source.
The compiler expands the question template and deterministically orders
the options, computing the matching correct letter. All generated items
are **NORCET-style practice**, never fabricated PYQs. Prioritize genuine
source-linked exam adaptations as before. The first reserve includes
71 Easy and 39 Medium original facts. Preserve stable fact IDs and check
potential overlap with earlier posts before expanding the reserve.
Do not automatically create new facts, distractors, diagnoses or treatment
claims with an unchecked model; deterministic template compilation is free
but finite. Keep adding distinct source-checked content as the pool shrinks.
Do not claim clinician certification from source checking or CI alone.

## 4. Answer and caption

Use simple English in the answer cards: state the correct option, explain
why in everyday words, and add one useful exam takeaway. Avoid unnecessary
jargon; when essential clinical terms are present, explain them in plain
language if the reference supports the explanation. Preserve clinical
accuracy, units, timing, qualifications, contraindications and negations.
The free deterministic renderer makes conservative wording substitutions
on existing sourced explanations; it does not invent medical reasoning or
perform new independent clinical validation. If a source rationale is
unclear or wrong, repair and review the source rather than disguising it.

A question caption should naturally identify NORCET, nursing officer, staff nurse
and the subjects, describe slide five as an easy challenge and slide six as the promotion, omit posting time, ask readers to
comment A/B/C/D and their reasoning, share, save and follow, and give the
site (link in bio) and Telegram. Use relevant hashtags, not keyword stuffing.
Do not publish a correct letter or explanation for Q3 in the caption. Concept captions instead name the lesson and authoritative source, encourage saving and sharing, and link the site and Telegram; no quiz prompt.

## 5. Unique questions and duplicate safety

Preserve the branch `sarkaripe-social-publisher-state` and its
`ledger.json`. Do not reset, truncate or force-push it. Every live reservation
stores the stable question IDs, normalized stem hashes, normalized stem
texts and evidence. Reject all previously reserved/published exact IDs
and stems as well as close lexical duplicates; reject repeated questions
within the same carousel. Reconstruct old stem text from current bank
records when available. Never retry an ambiguous slot blindly.

The concept pools have an independent stable `concept_id` recorded on reservation (including failed or ambiguous reservations); never mutate, delete or reuse a previously reserved ID. Monitor `CONCEPT_RESERVE_LOW` when fewer than three unused verified lessons remain, notify the maintainer/user and author reviewed distinct source-backed lessons before exhaustion. Never manufacture, shuffle or paraphrase old topics as new concepts. If no unused lesson exists, no publication. Keep evergreen reserve replenishment bounded to verified content and test every new card's fit.

For reviewed diagram and verified PYQ reserves, monitor `IMAGE_RESERVE_LOW` (fewer than three unused diagrams) and `PYQ_RESERVE_LOW` (fewer than three complete eligible posts). Give advance warning, add reviewed distinct original diagrams or new independently checked official paper/key adaptations before exhaustion, preserve exact source pins, and never recycle. The national source-only adaptations are not new active website scoring entries.

This is a conservative exact/lexical similarity safeguard, not a complete
semantic duplicate detector. Earlier external/manual posts must be
reconciled into the ledger to ensure that content is covered; preserve
the existing two seeded legacy stems and cardiovascular exclusion until
the earlier cardiac carousel is reconciled. Review near duplicates and
grow the eligible question bank before it is exhausted. No automatic
reuse because of a shortage.

## 6. Integration, secrets and safety

- Read [README.md](README.md) for one-time Meta Unified Login / Facebook
  Login for Business authorization. The system-user token must have the
  verified Instagram professional asset and required publishing permissions.
  Store tokens only in repository Actions secret `IG_ACCESS_TOKEN`. Never
  reveal, log, paste into chat, or commit them.
- Required repository Actions variable `IG_USER_ID` must contain the numeric
  Instagram Graph account ID for `@sarkaripe.nursing` (not a Page ID). `IG_API_VERSION`
  remains optional. Direct `GET /{ig-user-id}?fields=id,username` and quota checks
  are mandatory before Gemini/render, again before reservation, and again before
  publish intent. Missing/invalid IDs or wrong accounts fail closed without
  account discovery; do not use `me/assigned_instagram_accounts` in Nursing automation.
  A later token/asset permission revocation can still stop publication; reauthorize
  and use the read-only verification before any eligible recovery. Pause regular publishing
  with repository variable `IG_PUBLISH_ENABLED=false`; the verified-test gate
  and identity/quota guard remain mandatory. Preserve the existing verified
  test record, including its permalink.
- Keep write-ahead reservation and publishing markers, strict account
  identity checks, quota validation, permalink verification, concurrency and
  retry safeguards. Cloudflare quota protection: state and temporary media
  commits must keep the `[CF-Pages-Skip]` prefix; never commit carousel images
  to main, change deployment settings or force-push state. Delete only the
  exact temporary media ref after confirmed success. Retain uncertain refs
  for reconciliation.

## 7. Transfer to another ChatGPT account / maintainer

Connect or authorize this GitHub repository in the other account, provide
the repository path `social_carousel/PUBLISHER_RULES.md`, and instruct the
assistant to read this file and `social_carousel/README.md` before making
changes. This file doesn't automatically install a ChatGPT skill. The
GitHub cron, code, ledger and Meta secret stay in the repository and run
independently of which ChatGPT account is connected (or whether anyone is
online). The new maintainer must have appropriate repository permissions.
Never copy the access token between chats or accounts.

Track implementation in:
- `social_carousel/question_bank.py` — provenance, clinical-reference,
  difficulty and question parsing.
- `social_carousel/fact_bank.py` and `verified_facts.tsv` — reference-backed
  offline question compilation and immutable fact identities.
- `social_carousel/publisher.py` — selection, mix, deduplication, caption,
  state and official Instagram API.
- `social_carousel/approved_template.py` — brand and image templates.
- `social_carousel/concept_lessons.py` — historical reviewed visual lessons, stable identity and finite inventory.
- `social_carousel/image_questions.py` — pinned exact original image sources and SVG assets.
- `social_carousel/verified_pyq.py` — national-first authenticated paper and final key adaptations.
- `social_carousel/verify_daily.py` and `test_publisher.py` — readiness
  and regression checks.
- `.github/workflows/sarkaripe-instagram-carousels.yml` — existing schedule.

Work only on scoped publisher files; preserve concurrent work, study
automations, website features and configuration. Review current main and
any relevant PR comments. Use a separate branch, review diff, run unit
tests and retained ten-day full-bank dry-run validation plus current educational and Reel previews, then require all applicable
CI checks and current-head review before merging. Do not activate a new
publication, change the existing schedule or alter credentials for a
content-only change. Report any failed gate and never bypass safeguards.


All future lesson and question explanations use short beginner-friendly plain (layman) English sentences; explain unavoidable medical jargon, never use Hinglish, and retain clinical accuracy and source evidence. This applies equally to Reel text/captions and carousel cards/captions.


### Optional source-bound Gemini generation
Follow the Gemini section in [SKILL.md](SKILL.md). Gemini-first source-bound wording applies to the 06/18/22 timed MCQ Reels and 08/20 concept carousels when enabled. The 13 image MCQ uses the exact reviewed original image, question and key; no unverified AI diagram or clinical fact. Preserve exact immutable source facts, options/key, concept IDs and diagram identifiers. The exact approved templates, verified bootstrap and live authorization remain. Manual Gemini verification is read-only, never publication.


#### Quota fallback and plain-English teaching contract
An HTTP 429 (or other recognized transient API failure) during either generation or independent review may use at most one alternate allowlisted model call across the entire post. No more than three API attempts per slot. An unavailable credential, exhausted provider quota, repeated failure, unsupported content, or overflow falls back to the **same eligible reviewed question or lesson** and retains all keys, source ID and scheduled slot; read-only acceptance fails instead of claiming successful AI. The regular reservation, duplicate protection, quota verification, render, and write-ahead publication gates still apply. No forced publication if the reviewed reserve is exhausted or Instagram itself is unavailable.

For all MCQ and concept explanations, follow the plain-language teaching contract in SKILL.md: simple sentences; define essential medical terms; explain meaning, why, and how with source-supported details; use the existing available space as fully as useful without crowding, filler, invented claims, or loss of qualifiers. Review plain-language clarity and reasoning separately from clinical/source fidelity. Concept drafts use the existing reviewed lesson inventory, exact diagram/application evidence, five-card independent review and actual layout fit. Reject the whole concept draft if any card fails; do not mix in unreviewed text. Record `content_generation` in the ledger as well as the existing MCQ `question_generation` provenance.


### Easy practice only: approved live MCQ engagement labels
The live 06, 18 and 22 timed MCQ Reels use only explicitly classified Easy reviewed original fact IDs. No relabelling, future-pair reservation, repeat, or substitution of another format. Replenish below 30 eligible facts; fail closed at exhaustion. Existing NORCET-style practice badge, difficulty label, 15-second decision time, and comment CTA remain. Verified PYQ claims require exact official paper and final key.

### Public workflow log hygiene
Never print secrets or raw request/response bodies, headers, environment dumps or exception messages from provider HTTP clients. Use GitHub Actions Secrets for API keys/access tokens; `IG_GEMINI_ENABLED` is a nonsecret boolean variable. Credential header values must be printable non-whitespace ASCII; malformed credentials and transport/response errors use static safe diagnostics, with no exception chain. Log only verified public post URLs (strip query/fragment from a validated carousel URL), public brand handle, nonsecret status/counts/model names and numeric provider error codes. Public repo identifiers may appear in standard GitHub runner logs; never store passwords or sensitive values in Actions variables. Regression tests use synthetic credential markers and assert their absence from formatted errors.

## Expanded reviewed reserve

Previously reviewed concept, visual and standalone Reel teaching materials remain available as evidence, but no earlier live format or future pairing is retained in the active scheduler. Existing actual paired reservations remain held. Replenish reviewed original image assets, distinct concepts and Easy Reel facts before the stated thresholds. No generic substitution or recycling.
