# Held voiced SSC MCQ: preserve the approved question UI

The user wants the actual quiz format that worked previously, not a new
template. The default local composition and the PR runner both call unchanged
`social_exams.reels.question_frame`, `answer_frame`, `promo_frame` and
`social_exams.voice_reels.listening/labeled`. The same compact previous
branding, ivory/navy/amber option cards, 15-second timer and challenge flow
are retained. It reads the English question and all four choices, explains
the first answer in friendly Hindi, preserves the distinct unanswered
second question, and closes briefly. The exact new source questions are
original SSC-style practice, not claimed PYQs. The first answer follows
100 × 1.20 × .80 = 96 (net decrease 4%). The second answer is never revealed
in the Reel.

A previous alternative dark layout was an isolated experiment, **not adopted**.
The source of the native geometry is still available. The optional arithmetic
motion now uses the original approved header, footer, palette, typography and
white content panel. It is a separately held teaching enhancement and does
not replace the approved answer card by default. No production workflow or
existing renderer files changed.

## Current status
Prior local prototype inspection verified original native coin/price-tag
meshes (software EGL and 4× MSAA); the local executor subsequently
disconnected and its workspace was lost. Source preserved here. The original
Exams TTS key failed masked-project verification before any request, so no
matching actual Kore voice is available. No silent finished video or
publication. No new provider call, Meta, scheduler arm, main change, or
unverified voice fallback.

## GitHub runner — source-only internal proof
The PR-only standard Ubuntu runner workflow builds exact PR head with locally
installed software EGL, original native GL scene, distro Inter/Space Grotesk
and existing Devanagari. Two old approved question-reading PNGs, exact
answer/promotion PNGs and two **actual 15-second 1080×1920 / 30 fps** countdowns
are produced. Reading and answer duration must be measured from speech, so
the static frames have no invented timing. Separately, four 2-second optional
arithmetic-motion modules and 96 actual native geometry frames are generated;
they are independent visual components, not a final narration timeline. The
runner checks exact arithmetic, four distinct choices, exact normalized stems
against existing legacy/reviewed SSC social question banks, existing pair
rules, then decodes each component, checks resolution/codec/framerate/frame
count and actual timer/motion changes, and retains internal contact sheets,
artifact hashes and technical receipts. This is not a full semantic/repository-
wide originality certificate, a real voice test, or a publishing permit.

## Actual final: only after verified approved Kore speech
Use the exact four blocks from `legacy_look.SCRIPT`, spoken English including
options and natural Hindi explanation. The latest script reflects the
previously approved narrated interaction (each option spoken). The actual
provider must be verified as eligible, free, and approved Kore; do not use
alternate or synthetic stand-in speech. When the real authorized voice exists,
verify exact source transcript and keep its source receipt and audio privately.
The final local renderer requires an actual speech binding JSON:

```json
{
  "voice": "Kore",
  "model": "gemini-3.8-flash-lite-tts",
  "script_blocks_sha256": "<SHA256 of canonical JSON array: exact four script blocks, ensure_ascii=false, separators=(',', ':')>",
  "audio_sha256": ["<SHA256 of exact file per command audio argument>"],
  "actual_provider_speech_verified": true
}
```

This binding is written only after verifying the provider's actual output;
it is not itself proof of authorization, speech accuracy or free-tier quota.
Four actual approved WAVs can be used, or one combined exact verified WAV
with four measured split ranges. Caption records contain only observed/verified
spoken phrases and measured block-relative timings; no guessed position or
fabricated caption. Optional omission of uncertain captions is not an audio
fallback.

```sh
python social_previews/exams_mcq_20270102/render_mcq.py \
  --audio Q1.wav solution.wav Q2.wav CTA.wav \
  --actual-voice-receipt verified-actual-voice.json \
  --captions measured-captions.json --out review.mp4
```

Alternatively use `--audio combined.wav --boundaries voice-splits.json`.
The source reuses actual approved frames, preserves the two full 15-second
countdowns after the question reading, uses the repo's original non-musical
tick/clap/swish cue mixer, measured actual voice duration, and H264/AAC
full decode. It never uses the isolated optional 3D modules as a substitute
without review. Check spoken content, exact visual frame parity, audio
loudness/intelligibility and actual cue timing. Record any issues and recover
from the same verified voice without another TTS call if only local compose
fails. Offline identity is the repository's existing offline preview identity;
a future live renderer must bind and recheck actual Meta username.

Source-only branch. No provider call, credentials, workflow dispatch,
publication, external media or production admission.
