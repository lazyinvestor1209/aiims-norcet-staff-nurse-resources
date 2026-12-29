# SarkariPe Exams Instagram publisher

Target only **@sarkaripe.exams**. Do not modify Nursing automation, templates, credentials,
state or website. Preserve source IDs and existing confirmed ledger entries.

## Owner-approved daily schedule (IST)
- 06:00, 18:00 and 22:00: 51-second timed MCQ Reel with 25-second countdown, 12-second answer explanation, distinct 10-second unanswered challenge and 4-second promotion.
- 10:00: Six-slide concept carousel: concept, rule, worked example, solution, quick revision, promotion.
- 14:00: Six-slide numerical original-practice MCQ carousel, rotating arithmetic and numerical reasoning. Use verified visual material only if present; never claim an image-based question merely because the text is rendered as an image.
- 20:00: Six-slide formula/concept carousel, rotating reviewed arithmetic topics.
- Base slots 06, 10, 18 and 22 rotate all four SSC CGL Tier-I subjects every day; reserve a distinct topic for each individual post, including the extra numerical/formula slots, based on that day's confirmed ledger. Never repeat a published fresh stem; reviewed spaced revision allowed after at least 14 days and visibly labelled.
- MCQ carousels have exactly three easy questions: question, answer, question, answer, unanswered comment question, promotion. Concept carousels have one reviewed example, not an unanswered quiz. Use the least-used weighted eligible topic, exclude any topic already posted today, and keep immutable original IDs.
- GitHub UTC cron is 00:30, 04:30, 08:30, 12:30, 14:30, 16:30. Allow delayed schedule up to 90 minutes. No rerun publication; respect historical :30 keys and media kinds. No one-off publication or manual dispatch publishing.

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
- 1,005 eligible original practice items across 16 observed topics are the initial bank, not the long-term limit. Renewable checked exercises generate new parameter combinations at runtime; factual/vocabulary revision is labelled, never counted as a fresh fact. Replenish authoritative source cards regularly for genuinely new GK and vocabulary facts. The five-year inventory gate must exercise 10,962 scheduled slots and 20,097 question slots with no API calls; this is not an uptime guarantee. Keep the current subject rotation and honest provenance.
- Approved slide 6 makes sarkaripe.pages.dev prominent and truthfully offers the currently available free SSC practice MCQs, full mock tests, chapter practice and study streak. No unverified counts, claims or misleading links.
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
4. Run **verify-gemini** for slots 6, 10, 14, 18, 20, 22 as needed; requires live approved Gemini draft. An exact-main push with [exams-gemini-check] in the commit message also performs a read-only slot-6 verification without an Instagram token. Fixed EXAMS_GEMINI_DRAFT/REVIEW/FINAL categories report safe HTTP, schema, numeric, review and layout failures. At most four API calls across primary, alternate and review; no raw responses/credentials.
   **preview** creates reviewed-bank artifacts without credentials. Inspect before enabling.
5. `EXAMS_IG_PUBLISH_ENABLED=true` enables scheduled and owner-gated nominal recovery, `false` pauses.
   Only `exams-recover YYYY-MM-DD HH` (HH is 06, 10, 14, 18, 20 or 22) created by the exact owner on locked issue #886 may recover the same nominal slot within 90 minutes. The native schedule and recovery share the same ledger key and concurrency. No expired slot recovery, one-off extra command, or manual live dispatch. Historical verified extra records remain intact. `EXAMS_GEMINI_ENABLED=false` disables AI, not reviewed fallback.
6. Exact-current-main, account identity and quota checked before drafting, repeated before
   reservation and again before publishing intent. Single separate concurrency group,
   separate ledger and media refs; never auto-retry ambiguous or unverified publication.
   Readback verifies expected media type and public permalink; Reel owner must be exact Exams.
   No raw errors, request URLs with tokens, IDs or secrets in logs. Only fixed diagnostic
   categories, quota counts, source category and verified public post permalink are logged.

Actions jobs: verify-account, verify-gemini, preview-and-test, publish. Reconcile any ambiguous
ledger state manually before enabling more posts. Reverify credential access after changes.
