# SarkariPe Nursing — Instagram publisher playbook

This repository-local playbook is the source of truth for the automatic
Instagram carousel workflow. Read it and [README.md](README.md) before
changing the publisher. It is a portable instruction document, not an
installed ChatGPT skill or a replacement for executable validation.

## 1. Account, schedule and cost

- Only publish to **@sarkaripe.nursing**, verified by the official Meta Graph
  API immediately before every live publication; never select a different account.
- Publish five carousels daily at **06:00, 11:00, 14:00, 18:00, 22:00 IST**
  (Asia/Kolkata). The existing GitHub Actions cron expressions in UTC are
  `30 0 * * *`, `30 5 * * *`, `30 8 * * *`, `30 12 * * *`,
  `30 16 * * *`. GitHub's scheduler is best effort; skip executions more
  than 90 minutes late. Do not create an additional scheduler or publish
  duplicate review drafts.
- Use the existing verified Meta authorization and GitHub Actions, public
  temporary JPEG hosting, Python, Pillow, Inkscape and Inter. No paid
  credits, AI API, image service, paid scheduler or ChatGPT subscription
  is needed by the scheduled job. Do not provision paid services.
- No interactive approval is needed for established scheduled posts after
  the verified test gate. Do not dispatch an extra live test or change
  credentials for a routine content or design revision.

## 2. Carousel and brand

Preserve the established premium sky-blue theme on every carousel:
1080×1350 portrait JPEGs, identical background treatment, margins,
typography, header and footer. Use the official open-book logo from the
SarkariPe site, wordmark with **Pe in blue**, and Instagram icon plus
**@sarkaripe.nursing** on every slide. Use deeper-blue answer panels and a
mint correct-answer highlight. Keep badges compact and legible; don't
crowd question text or obscure options. No unrelated rebranding.

Each post has exactly six slides. Never put the scheduled posting time on artwork or in the public caption.

### Permanent slot-specific content rules

| IST | Required format | Current implementation |
| --- | --- | --- |
| 06:00 | Easy-first nursing MCQ practice (approximately 2 Easy : 1 Medium). | Enabled |
| 11:00 | Image-based nursing questions with original, clinically checked educational diagrams; no copied competitor assets or recordings. | Enabled: reviewed original instrument diagrams, one diagram question per carousel |
| 14:00 | Pure visual nursing concept lesson, plain English, five original teaching cards, no MCQs. | Enabled |
| 18:00 | Easy-focused MCQ practice, approximately 2 Easy : 1 Medium. | Enabled |
| 22:00 | Verified previous-year NORCET / government staff nurse Easy or Medium practice only; retain official paper and final key evidence. | Enabled: verified national first, exact active Kerala PSC state fallback |

The 11:00 diagram must be original or explicitly licensed for this use, clinically checked, legible, and must not disclose the answer on the question slide. Keep source and asset identity in the audit ledger. For the 22:00 verified past-exam mode, use only independently worded source-matched questions with the official paper and final key evidence, never a competitor video or reported recall as proof.

Never silently substitute generic content at 11:00 or 22:00. If the required verified images or authentic past-paper material run out, stop the slot and report the gap. Do not imply historical provenance of original or reported/recall practice.

### Standard question carousel (06:00/11:00/18:00/22:00)

Three different questions:

| Slide | Content |
| --- | --- |
| 1 | Q1: four A/B/C/D options, no answer disclosed |
| 2 | Q1 answer, simple-English explanation and memorable takeaway |
| 3 | Q2: four A/B/C/D options, no answer disclosed |
| 4 | Q2 answer, simple-English explanation and memorable takeaway |
| 5 | Q3: easy unanswered comment challenge, with brand promotion |
| 6 | Dedicated promotion: free practice, verified count when fresh, daily streaks, save/share and links |

For question carousels, neither the challenge nor the promotional slide may reveal Q3's answer, highlight the correct
option or provide an answer clue in the caption. Display “Your turn!
Comment Q3: A, B, C or D.” and encourage users to share and save the post
for future revision. Include a prominent “Follow us” visual button with
Instagram icon and directional upward-right arrow. The image is static:
the button/arrow is a visual prompt, not a clickable or animated control.
Retain the logo and handle, **sarkaripe.pages.dev** (link in bio), and
**t.me/sarkaripenursing**. Mention only verified platform benefits or
statistics; never invent a question count, mock count or promotion.
Prioritize readability over adding decorative elements.

At 11:00 slide 1 is an original diagram question, and slide 2 explains it. The remaining cards use the standard quiz format, with Q3 Easy. At 22:00 all three questions are authenticated independent adaptations, with the exam/paper and exact source item in the caption and official paper/final key links. National nursing officer papers are prioritized; Kerala PSC is an explicitly named state-level fallback, not NORCET.

For 14:00 concept lessons, slides 1–5 teach one important topic through original labelled flow diagrams and short explanations, with a memory takeaway. Slide 6 uses the same generic site promo and save/share CTA. No options, answer clues, MCQ challenge, alleged PYQ labels or posting time. Each concept must have an exact authoritative source URL in the caption and ledger. Use `concept_lessons.py` stable IDs and preserve old reservations; no repeated topic IDs or automatic recycling.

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
Current three-question practice pattern is two Easy and one Medium; Q3 is
always Easy, and the concept slot contributes no questions to the ratio.
No difficult items are selected automatically. A missed slot does not
justify an extra post. Fail closed if required unused content or a fitting
design is unavailable.

Use a small exam badge based on actual stored provenance. Include recorded
NORCET session/year or other staff nurse exam where available, and qualify
independent adaptations as **Source-based** or **Recall-based** as
appropriate. Do not claim an exam number/year if the evidence doesn't
establish it. For original questions use **NORCET-style practice**, explicitly
not PYQ. Do not claim exact official exam wording. For the dedicated 22:00 slot, only an independently checked official paper AND matching final answer key may justify a genuine previous-year label; exclude withdrawn/invalid questions and keep exam/year blank when not established, with no PYQ claim otherwise. Preserve question ID,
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

The concept pool has an independent stable `concept_id` recorded on reservation (including failed or ambiguous reservations); never mutate, delete or reuse a previously reserved ID. Monitor `CONCEPT_RESERVE_LOW` when fewer than three unused verified lessons remain, notify the maintainer/user and author reviewed distinct source-backed lessons before exhaustion. Never manufacture, shuffle or paraphrase old topics as new concepts. If no unused lesson exists, no publication. Keep evergreen reserve replenishment bounded to verified content and test every new card's fit.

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
- Existing `IG_USER_ID` (optional) and `IG_API_VERSION` (optional) variables
  configure official Graph API identity and version. Pause regular publishing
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
- `social_carousel/concept_lessons.py` — 14:00 reviewed visual lessons, stable identity and finite inventory.
- `social_carousel/image_questions.py` — pinned exact original image sources and SVG assets.
- `social_carousel/verified_pyq.py` — national-first authenticated paper and final key adaptations.
- `social_carousel/verify_daily.py` and `test_publisher.py` — readiness
  and regression checks.
- `.github/workflows/sarkaripe-instagram-carousels.yml` — existing schedule.

Work only on scoped publisher files; preserve concurrent work, study
automations, website features and configuration. Review current main and
any relevant PR comments. Use a separate branch, review diff, run unit
tests and ten-day full-bank dry-run validation, then require all applicable
CI checks and current-head review before merging. Do not activate a new
publication, change the existing schedule or alter credentials for a
content-only change. Report any failed gate and never bypass safeguards.

