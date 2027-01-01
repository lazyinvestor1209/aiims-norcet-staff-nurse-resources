# Original 3D concept adapter — review candidate only

This is a geometric, procedural animation library, not a still-card slideshow. It has no network, provider, account, publication or audio-generation access, and adds no dependency beyond the existing Pillow and FFmpeg stack. It does not activate a publisher, alter schedules, recover a slot, or generate TTS/audio calls. Artwork is code-authored from original spherical geometry; no stock, NASA/NHLBI illustrations, exam/coaching images, licensed music, patient data, downloaded textures or logos were copied.

The source-bound illustrative lessons are:
- **Exams — Moon phases:** [NASA Science Moon phases](https://science.nasa.gov/moon/moon-phases/). Light is calculated from a changing 3D light vector against a spherical mesh normal. Earth-view illuminated fraction is computed from phase angle; right/left convention is a northern-view illustration. Real orbit is not to scale; ordinary phases are not Earth's shadow. Procedural shading is not lunar geography.
- **Nursing — Heart blood flow:** [NHLBI How blood flows through the heart](https://www.nhlbi.nih.gov/health/heart/blood-flow) and [chambers anatomy](https://www.nhlbi.nih.gov/health/heart/anatomy). Source-bound original schematic of four chambers and directional flow. Patient right is screen left; color encodes oxygen status and is not actual blood color. Spheres are schematic nodes, not anatomical likeness or a clinical guide. Separate clinical/editorial approval is mandatory before any publication.

Each five-scene concept includes the source and exam memory distinction. Sources are factual references only; geometry is independently generated. Do not infer trend/official PYQ claims. The examples require actual transcript/source review and owner video QA, not a substitute for the existing publisher's content gate.

## Existing narration engine integration contract

1. Keep approved content selection, timestamp/ledger/slot, review and source checks exactly as before. A reviewed concept input supplies a pre-existing independent exact transcript SHA-256, account and exact source (reviewed_cards checks binding). Do not calculate a self-approval digest from an unreviewed AI draft. This module's static allowlist only admits known lesson geometry, not arbitrary AI-generated instructions. Unknown concepts hold, not transform into an unrelated illustration.
2. Build one existing SpeechPhase with its exact Indian English terminology + simple Hindi explanation, one card per source-reviewed spoken section, reviewed section-word weights and existing Kore one-call voice. Adapt narrator's preflight for typed MotionCard by rendering frame 0 at exact resolution before any model call. Do not put every motion frame in SpeechPhase.visual_frames: that would distort minimum-card times and quota. Existing static card behavior remains appropriate only for reviewed quiz countdown/other static supported paths.
3. After measured speech PCM is validated and existing _speech_frame_counts calculates card frame counts at 30fps, call expand_card(card,count,resolution,tmp,unique_stem) for typed dynamic concept frames. It produces fresh deterministic PNG files at 10 motion samples/sec, each held for exact final 30fps frames; a trailing partial sample remains exact. Append names/counts to the existing ffconcat timeline, preserving measured audio, cue starts, countdown behavior and existing final-cover readback. Output resolution 9:16 ≤1080×1920. Never retime or trim speech to fit. First frame also supplies matching branded cover; no external dynamic content.
4. For the concept workflow enforce total 50–60 seconds including any approved hold/CTA, actual Kore input/voice validation, no extra synthesis calls, no silence-only or legacy silent fallback, and existing AI audio disclosure, quota and ledger guards. If speech is too long/short, scene mismatch, or render fails, hold/reconcile the slot; do not publish an unreviewed or silent replacement. Actual runtime and audio sync proof must be tested on the integrated exact publisher before activation.
5. Record original visual lesson/scene/source, transcript pin, actual frame counts, renderer version/source commit, output audio/video/cover hashes and existing publication receipt. Confirm branding, readability and real motion in decoded preview; do not claim frame-perfect spoken word synchronization from approximate section weights.

The separate renderer interface is intentionally staged rather than changing the live publisher. The voice integration owner must integrate and independently test the typed frame path and 50–60s guard; no unsupported extension is silently accepted.

## Offline review

python -m unittest social_visuals.test_concept_3d

python -m social_visuals.preview moon-phases /tmp/moon-visual-review.mp4 --seconds 55

python -m social_visuals.preview heart-flow /tmp/heart-visual-review.mp4 --seconds 55

These are expressly **visual-only, silent QA renders**, not voice/provider demos or publishable outputs. Never attach them to a live posting workflow; final narration comes from the separately reviewed actual Kore pipeline.
