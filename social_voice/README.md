# JustMockAI Reel narration (isolated shared module)

The user approved the actual Gemini Flash-Lite Nursing and SSC previews. Use **the
same Kore stock voice**, requested as a natural Indian female teacher, for every
Reel. Instagram narration only (both accounts): read the question and all answer options in clear Indian English, then explain the answer, concept, or news in simple everyday spoken Hindi with the same Kore Indian female voice. Keep medically precise Nursing terms accurate; pronounce English medical terms naturally instead of inventing literal Hindi translations. English-subject SSC questions and options stay in English on screen. This is the newest permanent owner rule for the pending social release; exact English/Hindi script generation and source review must pass before activation. It is not a change to website exam-language, bilingual eligibility, question-bank, or existing article policies. Never imply a cloned or famous
person's voice. Natural output and accent can vary between requests; the fixed
stock voice identifier is the consistency guarantee.

## Source and safety contract

- Use `gemini-3.8-flash-lite-tts` through Google's documented
  [Interactions speech API](https://aistudio.google.com/docs/speech-generation).
  Only the fixed `Kore` stock voice, no alternative voice or model.
- The owner-approved scripts must be constructed from the exact already-reviewed
  question/options, correct key and checked worked explanation, not AI-rewritten
  after validation. Q2 is always a distinct unanswered challenge. No unsupported
  provenance, no clinical/numeric fact injection, no answer to Q2. For concepts,
  a single reviewed spoken transcript includes full useful explanation.
- This module validates speech response shape, plausible WAV duration, PCM and
  non-silence. It cannot guarantee every word's pronunciation/recitation without
  a separate trusted speech check. Preview actual voice and vary only style in the
  prescribed language. Do not claim exact word-level sync; highlighted visual
  cards receive deliberate relative duration weights matching the reviewed script.
- Every quiz has three spoken phases, TWO full 15-second countdowns *after*
  each narrated question, with the existing original dry timer ticks only when
  the timer runs. No music, countdown chime, or voice over the solving pause.
  Q1 explanation has separate narration. Do not show Q1's answer early or Q2's
  answer at all. Use readable frame(s), a compact optional final silent promo,
  and full spoken worked steps. All actual WAV is preserved in the timeline;
  only bounded atempo (1.00–1.18) and audio conditioning are used. Minimum two
  seconds per speech visual; reject overlong candidates instead of truncating
  words. Use 1080×1920 production frames, 30fps H.264/AAC.
- A full two-question voiced quiz may run longer than the earlier 60-second
  single-question voice sample. Do not artificially speed speech just to fit.

## Current project verification (2027-01-01)

The owner confirmed the signed-in account's **Default Gemini Project** is on
**Free tier**. Its Google AI Studio one-day usage view shows **11 requests across
multiple model types**, including text models and Flash Lite TTS. That number
is **not** a verified TTS requests-per-day rate limit. No second independent
project has been demonstrated. Until its project ID and TTS allowance are
verified, treat the Nursing and Exams keys as potentially sharing a project,
**never add two separate seven-call allowances**, and do not activate either
publisher's voice path.

The existing exam schedule cutover is NOT the voice cutover. Both staging
integrations set `VOICE_RELEASE_DATE = datetime.date.max`; a future release
must update this constant in both `social_carousel/nursing_voice.py` and
`social_exams/voice_reels.py` only after verified provider quota, account-level
reservation, exact-head CI and disclosure validation. This separate explicit
release prevents automatic failure of existing scheduled Reels if the staging
code is later integrated before the owner approves audio production.

## Activation is separate

This package does not alter accounts, publishing paths, schedule, secrets,
billing, or ledger. No actual provider call occurs in CI.
**Do not enable until the user has confirmed the projects' actual free billing
tier and available project-specific rate limits in AI Studio.** Google
[rate limits](https://aistudio.google.com/docs/rate-limits) depend on project and
usage tier, not on individual key. The model's free input/output availability
is documented in [pricing](https://aistudio.google.com/docs/pricing#gemini-3.8-flash-lite-tts),
but a key and a successful preview do not prove its current billing status.
There is no request property that guarantees a free billing tier. Do not enable
billing, increase spend/quota, or automatically retry a failed call.

A quiz requires three requests, one per spoken phase; a concept uses one request.
The latest owner-approved plan is **three Reels per account per day**, two
quiz Reels and one concept Reel, plus one non-narrated carousel: 7 TTS requests
per account per day (3 + 3 + 1). Each separately authorized preview or retry
must count against the same project's allowance. The owner reported one project
on Free with 10 daily TTS requests; the other project's current free quota and
whether accounts share a project must still be verified. Stay within the
owner-confirmed provider cap; do not combine spoken phases or split speech at
estimated timestamps just to reduce calls. If accounts share a Google project, reserve combined
usage, not independent limits. Keep a conservative owner-approved local daily
limit no greater than actual project capacity; reserve with a durable,
atomic ledger/lock shared across scheduled, manual and recovery attempts.
`reserve_calls(n)` must return literal True only after reservation of all n
calls for this nominal slot/attempt against the current project's quota and
provider day boundary. Count a failed/uncertain call as spent. The caller must
not invent a successful reservation, and must not recreate a client to bypass
a same-slot reservation. A local per-run cap does not substitute for durable
daily accounting in GitHub Actions. Protect keys from logs and artifacts.
The module never tries a second voice, and never emits a silent fallback when
quota, credential, API, media or timing validation fails. Keep the slot
pending per existing safe recovery rules; never publish a duplicate.

An exact same-voice audio cache could lower usage, but it is **not activated**.
A trustworthy cache needs immutable matching transcript SHA-256, model, voice,
language/style version, approved audio SHA-256 and WAV validation, with provenance
from a verified successful generation. Never accept arbitrary downloaded audio
or a different voice. New unique questions normally cannot reuse older narration.

## Integration shape

```python
from social_voice.narration import VoiceClient, SpeechPhase, CountdownPhase, HoldPhase, assemble_reel

client = VoiceClient(
    approved_account_gemini_key, free_tier_confirmed=owner_verified_project_free,
    reserve_calls=reserve_durable_free_calls_for_nominal_slot, call_limit=3,
)
# Exact reviewed text constructed by the account's question validator.
# All images come from the existing branded renderer.
plan = (
    SpeechPhase(q1_transcript, (q1_listen_card,), language="en"),
    CountdownPhase(tuple(q1_countdown_cards_15_through_1)),
    SpeechPhase(answer_transcript, tuple(explanation_cards), language="hi",
                weights=tuple(explanation_relative_script_lengths)),
    SpeechPhase(q2_transcript_no_answer, (q2_listen_card,), language="en"),
    CountdownPhase(tuple(q2_countdown_cards_15_through_1)),
    HoldPhase((q2_comment_card,), seconds=2),
)
receipt = assemble_reel(plan, fresh_folder / "reel.mp4", client,
                        cover_path=fresh_folder / "cover.jpg")
```

For a concept the plan is a single Hindi-language SpeechPhase across reviewed concept cards,
with optional final HoldPhase. A single question + answer preview must pass
`allow_single_question_preview=True`; never set that for daily publishing.
The caller should use verified output duration and SHA-256 receipts rather than
a legacy fixed 53/56 second assertion. On VoiceError, do not hand off any old or
partially generated file to Instagram. Integration should retain exact source,
slot/date, question IDs, paper language, narration phase language (English question/options; everyday Hindi explanation), and the generated voice/file digests.

Offline tests: `python3 -m unittest social_voice.test_narration -v` using
installed Pillow, ffmpeg/ffprobe. Test synthesis fixtures are only synthetic
tones used for media timing measurement, not real released speech.

Every video must meet the [permanent visual teaching and rights policy](VISUAL_TEACHING_POLICY.md): at least one valid source-reviewed teaching cue, regular Nursing image-ID, original/cleared illustrations, and subtle original nonmusical sounds only in speech gaps. Do not activate until exact script/visual/source QA passes.

Permanent concept Reel pacing (both Instagram accounts): aim for 50–60 seconds total to teach a complete, focused, source-reviewed theory concept, with an original clear visual example and a valid exam-specific recognition clue, memory tip or common trap. Keep approved JustMockAI branding and the same stock Kore Indian female voice; read precise Indian English terms naturally as English and explain in simple spoken Hindi. Use natural speech pacing and purposeful visual timing. Do not artificially stretch audio, rush or cut off explanation, fabricate a clue, or pad the lesson. If the complete accurate scope cannot fit, select a narrower concept that can be taught completely or hold it for review rather than truncate it. This is a permanent production target, not permission to change existing posts, schedules, voice/provider quotas or website content.

## Offline motion and transition staging
The shared timeline accepts source-specific typed 3D concept cards only when
an independently reviewed literal admission binds the account, selected source
ID and URL, exact transcript digest and scene word counts. The production
admission registry is intentionally empty; the existing original Moon Phases
and heart-flow pilots are **not** live lesson admissions. Unsupported lessons
retain their topic-appropriate reviewed 2D visuals; an admitted lesson fails
closed on any identity, transcript, scene-order, frame-count or encode error.
The timeline measures the returned actual WAV before expanding each motion
scene, enforces 50–60 seconds for admitted concepts without artificial speech
padding or acceleration, and reads real decoded frames back from the MP4.
Motion uses deterministic perspective geometry at 10 distinct visual updates
per second on the 30 fps video timeline. Exact word-level sync, voice quality
and independent source review remain separate gates.
The optional original quiet clap/pop is confined to the final nonspoken hold;
the existing countdown ticks and Q2 answer protection are not changed.
Offline tests use synthetic PCM and deliberately patched test-only admissions;
they prove assembly mechanics, not provider pronunciation, clinical/editorial
approval, production quotas, Meta disclosure, or permission to publish.
