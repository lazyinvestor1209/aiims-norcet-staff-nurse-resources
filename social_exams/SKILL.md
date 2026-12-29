# SarkariPe Exams Instagram publisher

Target only **@sarkaripe.exams**. Do not modify Nursing automation, templates, credentials,
state or website. Preserve source IDs and existing confirmed ledger entries.

## Owner-approved daily schedule (IST)
- 06:00: Six-slide MCQ carousel, one high-priority topic.
- 10:00: 48-second concept Reel, simple English concept (10s), rule/formula (12s),
  worked example (13s), quick trick (9s), promotion (4s).
- 14:00: Six-slide MCQ carousel from a different subject/topic.
- 18:00: 51-second MCQ Reel. One question and visible countdown (25s), answer with
  simple-English explanation (12s), a distinct unanswered question asking viewers to
  comment A/B/C/D (10s), promotion (4s).
- No 22:30 post. All four SSC CGL Tier-I sections rotate through the four slots over
  successive dates, so each day includes Quantitative Aptitude, Reasoning, English and
  General Awareness. Subject/topic choices use the historically observed topic sources
  in priority.py and editorial weights, not fabricated official frequencies.
- Each carousel has exactly three easy MCQs from one chapter/topic: question, answer,
  question, answer, unanswered comment question, website promotion. Reserve Q IDs
  across formats; never repeat a published question. Select the least-used weighted topic with enough eligible questions. Formula and grammar rules generate fresh parameter combinations. When a vetted fact or vocabulary corpus is exhausted, explicitly labelled spaced revision may revisit an anchor after at least 14 days. The immutable original ID and dated revision ID stay distinct; fresh stems remain deduplicated.
- GitHub UTC cron is 00:30, 04:30, 08:30, 12:30. Allow schedule delay up to 90 minutes,
  no rerun publication, and recognize existing legacy :30 slot entries on migration.

## Brand and content
- Fixed navy, ivory, amber, mint answer panel and official blue logo/Pe wordmark.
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
- 1,005 eligible original practice items across 16 observed topics are the initial bank, not the long-term limit. Renewable checked exercises generate new parameter combinations at runtime; factual/vocabulary revision is labelled, never counted as a fresh fact. Replenish authoritative source cards regularly for genuinely new GK and vocabulary facts. The five-year inventory simulation exercises 7,308 slots and 16,443 question slots with no API calls; this is not an uptime guarantee. Keep the current subject rotation and honest provenance.
- Approved slide 6 makes sarkaripe.pages.dev prominent, offers a daily study streak and
  accurately labels free SSC MCQs, full mocks, daily practice, accuracy and practice
  history as coming soon until actual availability is verified. No unverified claims,
  fake counts or misleading links. Update wording only after verified feature launch.
- Reels use original procedural soft mallet backing; the timed MCQ adds dry per-second
  ticks and a reveal chime, no external or copyrighted audio. Challenge answer never
  appears in caption or video. Encode H.264/AAC, 30 fps, exact duration and JPEG cover,
  then verify codec, size, resolution and public file byte hashes before upload.

## Setup / safeguards
1. Keep `EXAMS_IG_USER_ID` as the exact numeric Exams Graph account ID, never Nursing's.
2. Store dedicated `EXAMS_IG_ACCESS_TOKEN` and separate `EXAMS_GEMINI_API_KEY` as Actions
   secrets. Set variable `EXAMS_IG_TOKEN_SOURCE=dedicated`; no Nursing/shared token fallback.
3. Run **verify-dedicated-token** on main; exact ID/username/available publishing quota,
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
