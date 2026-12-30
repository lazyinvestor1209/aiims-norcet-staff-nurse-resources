# JustMockAI Exams Instagram publisher

Target the existing immutable Exams Instagram account only. Its legacy profile is **@sarkaripe.exams**, and the approved rename is **@justmockai.exams**; the new username is accepted only for the same pinned numeric Graph ID. Offline previews intentionally retain the old handle; live posts use the exact username verified by Meta before rendering, and recheck it before reserve and intent. Do not modify Nursing automation, templates, credentials,
state or website. Preserve source IDs and existing confirmed ledger entries.

## Owner-approved daily schedule (IST)
- 06:00: Six-slide MCQ carousel, one high-priority topic; occasional reviewed quantitative formula carousel instead.
- 10:00: 56-second concept Reel: simple English concept (11s), rule/formula (12s),
  worked example with every arithmetic step where relevant (17s), memory cue (12s), promotion and specific comment prompt (4s).
- 14:00: Six-slide MCQ carousel, or occasional reviewed formula carousel, from a different subject/topic.
- 18:00 and owner `quiz`: 53-second MCQ Reel. Q1 and all four options, with a visible 15s countdown (0–15s); exact Q1 answer and plain-English explanation including formula and every calculation step (15–30s); a distinct Q2 and all four options with its own visible 15s countdown and “Your turn — comment A/B/C/D” (30–45s); approved full JustMockAI navy/violet promo with actual current SSC question and full mock counts from the validated public source index, free practice and mock availability, daily streak/weekly activity, accuracy and mock history, verified handle, canonical website, follow/link and warm save CTA (45–53s). Never reveal Q2's answer, answer letter, explanation or tip in any public frame, cover, caption or metadata. Both questions are reserved together in the existing single slot ledger commit before publication. Use different eligible topics within the same scheduled subject, prefer fresh Easy questions, occasionally a reviewed Medium Q1, avoid duplicate IDs/stems and any Q2 answer phrase already present in Q1's options, explanation or worked steps; recheck after Gemini rewording. A fresh pair outranks a cooldown revision. Only the existing scheduled fallback may use explicitly labelled spaced revision when fresh pairs are unavailable; manual quiz remains fresh-only. Never describe a revised anchor as new. Keep the original concept Reel format and schedule unchanged.
- No 22:30 post. All four SSC CGL Tier-I sections rotate through the four slots in a seeded randomized four-day cycle, so each day includes Quantitative Aptitude, Reasoning, English and
  General Awareness. Subject/topic choices use the historically observed topic sources
  in priority.py and editorial weights, not fabricated official frequencies.
- An MCQ carousel has exactly three easy MCQs from one chapter/topic: question, answer,
  question, answer, unanswered comment question, website promotion. Reserve Q IDs
  across formats; never repeat a published question. Select randomly among equally least-used eligible topics using vetted editorial weights. Formula and grammar rules generate fresh parameter combinations. When a vetted fact or vocabulary corpus is exhausted, explicitly labelled spaced revision may revisit an anchor after at least 14 days. The immutable original ID and dated revision ID stay distinct; fresh stems remain deduplicated.
- GitHub UTC cron is 00:30, 04:30, 08:30, 12:30. Allow schedule delay up to 90 minutes,
  no rerun publication, and recognize existing legacy :30 slot entries on migration.

## Brand and content
- Fixed navy, ivory, amber and mint answer panel. Use the official website favicon and JustMockAI wordmark (navy #163B66 JustMock and violet #6D28D9 AI), with white contrast plaque on dark header.
  SSC CGL · CHSL · MTS labels; CGL PAST-EXAM TOPIC and ORIGINAL PRACTICE describe
  evidence truthfully (not authenticated PYQs). 1080×1350 carousel, 1080×1920 Reel.
- All answers use natural, detailed plain English, simple calculations, reasons and
  why distractors do not fit where supported, without unsupported new facts.
- Use Gemini-first via dedicated `EXAMS_GEMINI_API_KEY`; generate source-bound wording
  and explanations, independent review of the exact options/key/topic/difficulty, and
  source numeric and duplicate validation. Gemini also drafts the concept worked example;
  concept rules/shortcuts are reviewed static teaching anchors. Render only from approved
  templates. Missing/quota-limited/rejected Gemini or unsuitable draft uses the original
  reviewed bank, never Nursing's credentials. Live verify-gemini requires actual AI success.
- 1,005 eligible original practice items across 16 observed topics are the initial bank, not the long-term limit. Renewable checked exercises generate new parameter combinations at runtime; factual/vocabulary revision is labelled, never counted as a fresh fact. Replenish authoritative source cards regularly for genuinely new GK and vocabulary facts. The five-year inventory simulation exercises 7,308 slots and 16,443 question slots with no API calls; this is not an uptime guarantee. Keep the randomized balanced subject rotation and honest provenance.
- Approved slide 6 makes www.justmockai.com prominent, offers a daily study streak and
  advertises verified available free SSC MCQs, full mocks, daily practice, accuracy and practice
  history without hard-coded question counts. No unverified claims,
  fake counts or misleading links. If registry counts do not reconcile, render generic accurate feature wording rather than guessed counts. Captions include exact checked calculation steps or reviewed simple-English explanations and tips for each revealed answer only (Q1 in MCQ Reel, Q1/Q2 in ordinary carousel, every worked example in a concept/formula lesson). Never invent unsupported distractor facts or reveal the unanswered challenge. Ordinary carousel captions conservatively omit any optional detail or whole answer block containing the unmarked Q3 correct phrase, while preserving original reviewed answer slides and all selection/ledger behavior; formula carousels have no hidden bonus. Update wording only after verified feature launch. For MCQ Reels and carousel captions use “Save this for your next revision. Follow for free daily practice.” Ask for genuine answers, never promise selection, rewards, artificial urgency or misleading engagement.
- Reels use original procedural soft mallet backing; the timed MCQ adds dry per-second
  ticks and a reveal chime, no external or copyrighted audio. Challenge answer never
  appears in caption or video. Encode H.264/AAC, 30 fps, exact duration and JPEG cover,
  then verify codec, size, resolution and public file byte hashes before upload.

## Setup / safeguards
1. Keep `EXAMS_IG_USER_ID` as the exact numeric Exams Graph account ID, never Nursing's.
2. Store dedicated `EXAMS_IG_ACCESS_TOKEN` and separate `EXAMS_GEMINI_API_KEY` as Actions
   secrets. Set variable `EXAMS_IG_TOKEN_SOURCE=dedicated`; no Nursing/shared token fallback.
3. Run **verify-dedicated-token** on main; exact ID/allowed current username/available publishing quota,
   no media or ledger writes. Success marker: EXAMS_ACCOUNT_VERIFIED.
4. Run **verify-gemini** for slots 6, 10, 14, 18 as needed; requires live approved Gemini draft. An exact-main push with [exams-gemini-check] in the commit message also performs a read-only slot-6 verification without an Instagram token. Fixed EXAMS_GEMINI_DRAFT/REVIEW/FINAL categories report safe HTTP, schema, numeric, review and layout failures. At most four API calls across primary, alternate and review; no raw responses/credentials.
   **preview** creates reviewed-bank artifacts without credentials. Inspect before enabling.
5. EXAMS_IG_PUBLISH_ENABLED=true enables scheduled and approved owner-gated recovery publishing, false pauses.
   Native schedule remains unchanged. The owner may recover only the exact same nominal slot, within 90 minutes, by creating the fixed command `exams-recover YYYY-MM-DD HH` (HH is 06, 10, 14 or 18) on locked issue #886. Fresh, unchanged owner comment and first run only; native and recovery share the same ledger key and concurrency. No recovery of an expired slot.
   One exceptional owner command `exams-publish-now 2026-12-29` on that issue may publish one extra six-slide carousel between 07:25 and 09:30 IST that day, under a dedicated one-time ledger key. It expires permanently after that window; it does not replace or advance a nominal slot. Workflow dispatch remains preview/verification only. `EXAMS_GEMINI_ENABLED=false` disables AI, not reviewed fallback.
6. Exact-current-main, account identity and quota checked before drafting, repeated before
   reservation and again before publishing intent. Single separate concurrency group,
   separate ledger and media refs; never auto-retry ambiguous or unverified publication.
   Readback verifies expected media type and public permalink; Reel owner must be exact Exams.
   No raw errors, request URLs with tokens, IDs or secrets in logs. Only fixed diagnostic
   categories, quota counts, source category and verified public post permalink are logged.

Actions jobs: verify-account, verify-gemini, preview-and-test, publish. Reconcile any ambiguous
ledger state manually before enabling more posts. Reverify credential access after changes.

## Durable content quality rules
- For every quantitative MCQ, the reviewed source parameters produce the correct key
  and four explicit arithmetic lines: formula, substitution, intermediate operations
  and final result with units when applicable. These immutable steps are drawn into
  the actual answer card, quiz Reel and concept worked example; Gemini may rewrite
  prose but cannot alter the calculation. No invented shortcuts or hidden calculation.
- Randomize among important syllabus/past-pattern topics while retaining one subject
  per slot and all four per day. Gemini drafts and independently reviews the selected
  evidence-bound content; never ask it to select unverified facts.
- Occasionally a scheduled quantitative carousel teaches a formula instead of
  MCQs: definition, valid use case, exact worked examples from the selected reviewed
  questions, common mistake, and brand/engagement finale. The five permanent manual
  issue commands remain exact formats: a manual `mcq` never becomes a formula carousel.
- Every final card/frame asks for a specific response: the unanswered question's
  A/B/C/D choice for MCQs; the first formula step or a named-topic rule for concept,
  visual and formula lessons. Captions ask the same specific response. Keep the
  question and all options large, strongly contrasting and within mobile-safe zones.
- Do not change publishing schedule, credentials, owner gates, ledgers, question
  identities, recovery controls, duplicate prevention, approved JustMockAI brand colours or audio source.
