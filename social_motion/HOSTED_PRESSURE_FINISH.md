# Held hosted pressure-injury finishing stage

This source-only module preserves the independently verified working design: official source-reviewed narration, actual Kore voice, five durable hosted native clips, actual word timing, original semantic Foley, and a decoded 50-second private review draft. It is not production activation or a public publication.

Inputs:
- Exact hosted source head `68762bb5bdde2cd6b50b4c58946711651209ff49`; all seven jobs succeeded in run `53325130486`. Each immutable clip archive has `shot.mp4`, `receipt.json`, `ffprobe.json`, and three native QA frames; extract five separate directories beneath a local clips directory. The exact existing 50-second visual stage is a QA artifact, not the voice draft.
- Source identity `nursing-pressure-injury-evergreen-v1`, source ID `nursing.pressure-injury.evergreen.v1`, approved transcript SHA256 `d463a726599f3bfb11361801f1715dd3aa09e73c513eedf66f05601a801d34a1`.
- Actual source-specific Kore raw WAV, provider receipt (voice, source, exact audio and transcript SHA, one actual request, duration), and actual ASR receipt (same hashes, speech present, no critical mismatch). All are private files furnished at runtime, never stored in this repo or uploaded through public GitHub CI. Timing JSON: source_identity, transcript_sha256, audio_sha256, timing_reviewed, five actual measured section_starts; optional manual_aligned_phrases plus manual_caption_map_reviewed. Exact manual caption text must reconstruct the approved script SHA and each time anchor must be present in actual ASR word timings. A manual corrected phonetic spelling caption layer is distinct from strict ASR; original ASR remains unchanged. No guessed time/phrase, no fake TTS.
- Existing original cue mixer `social_motion/scene_cue_mix.py` pinned SHA256 `d4972713a05672f962afff256964ba4826cda70a918d453982291fed350a0486` (Git blob `f6e2b3fcfa0ff5ba5586c6b67e70968e55a14fce`). No external soundtrack or protected music. Native room ambience and semantic pop/tick/swish/clap/click/tap only.

Offline invocation with the actual reviewed files already present:
```sh
python -m social_motion.compose_hosted_pressure \
  --head 68762bb5bdde2cd6b50b4c58946711651209ff49 \
  --clips /private/extracted-five-shot-stage \
  --audio /private/actual-kore.wav \
  --voice-receipt /private/actual-kore-receipt.json \
  --asr /private/actual-asr.json \
  --timing /private/measured-section-timing.json \
  --out /private/new-nursing-draft --target 50
```

The actual speech samples retain original timing, with short purposeful quiet holds at measured scene boundaries. Each held visual clip is temporally edited (not claimed as new native render) to the corresponding speech beat, while only measured verified or explicitly corrected reviewed caption phrases appear when spoken. H264/AAC, 720x1280, 24fps, full decode. QA does not block cosmetic variation; actual input provenance, speech presence, exact source, safe valid media and no clipping are required.

Historical first working private final draft: exact SHA256 `f2878e31db4f96f2c76e1e72f8375efa265ccfc22ed8d42aba6be219761eb2c5`, final audio 50.000s, video 1197 frames (49.875s), last measured speech at 47.748s, no speech loss. The earlier concat-demuxer offsets caused a four-frame truncation in an intermediate attempt; the final draft was corrected with explicit audio-clock duration. The **new source** normalizes the PTS of each independent clip in an explicit filter concat, adds a bounded tail and trims at exact expected video frame count, and uses explicit audio-clock duration rather than `-shortest`/concat demuxer. Intended exact video frame count is 1200; only a 1–3 frame tail tolerance is permitted if all audio is retained, container/audio duration is verified, last measured speech still fits, both streams present and full decode succeeds. A four-frame shortfall, missing stream, truncated speech/audio or failed decode remains an error. A real FFmpeg fixture with unequal fractional MP4 durations exercises the concat filter; no new native render or final draft is claimed for this source-only patch.

Native hosted visual proof has already completed successfully. Future rerenders on this held PR require a deliberate new `held-native-render-approved` label event so routine finishing source updates cannot regenerate five expensive clips. No schedule, main activation, external service or publication.
