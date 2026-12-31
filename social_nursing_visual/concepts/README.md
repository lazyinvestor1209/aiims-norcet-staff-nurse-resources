# Nursing theory-only motion pilot — HELD / offline review

Three source-reviewed theory-only visual lessons for future use in the existing **20:00 IST concept Reel** slot. They are original educational schematics, not real clinical images, official PYQs, patient data or individualized care instructions. Nothing here is wired into a live workflow, website, publisher, schedule, state ledger, Gemini/Meta API, or paid service.

Open/download [preview.html](preview.html). This is a self-contained browser player with 55 seconds of continuous diagram animation per concept, play/pause, timeline slider, stage controls, exact Hindi script and authoritative sources. It is intentionally silent. No automatic network access, no login, no external assets or hidden audio. The Hindi narration can be reviewed as text; it is **not a measured speech recording**.

| Lesson | English topic | Hindi words (whitespace estimate) | Existing canonical identity | Source review (1 Jan 2027 IST) |
| --- | --- | ---: | --- | --- |
| 1 | Electrical pathway of the heart | 111 | `reel-concept-heart-conduction-v1` | [Electrical activity](https://www.nhlbi.nih.gov/health/heart/heart-beats); [Conduction system and Cardiac Cycle](https://training.seer.cancer.gov/anatomy/cardiovascular/heart/physiology.html); [Nursing Advanced Skills, Chapter 7, Conduction System](https://www.ncbi.nlm.nih.gov/books/NBK594493/) |
| 2 | Nephron: filtration and reabsorption | 115 | `concept-nephron-v1` | [How do my kidneys work? The glomerulus filters your blood; The tubule returns needed substances](https://www.niddk.nih.gov/health-information/kidney-disease/kidneys-how-they-work); [Urinary tract drainage](https://www.niddk.nih.gov/health-information/urologic-diseases/urinary-tract-how-it-works) |
| 3 | Pressure injury prevention | 116 | `concept-pressure-injury-prevention-plan-v1` | [Pressure sores overview](https://medlineplus.gov/pressuresores.html); [Good practice statements R1, R2, R4, R5, R6](https://www.internationalguideline.com/repositioning); [H1 general consideration and implementation](https://www.internationalguideline.com/heels); [Skin and Tissue Assessment](https://www.internationalguideline.com/assessment) |

## What the motion teaches

- **Cardiac conduction:** original four-chamber teaching shape; active markers show SA initiation, atrial spread, a brief AV nodal delay, bundle branches/Purkinje spread, ventricular contraction and relaxation. The active electrical markers are not blood flow or a time-calibrated cardiac recording.
- **Nephron:** original simplified glomerular filter, tubule and adjacent blood vessel paths. The motion distinguishes filtered fluid entering the tubule, needed substances returning to blood, additional waste removal and the remaining outgoing urine. Not a scale anatomical section or measured flow.
- **Pressure injury prevention:** a conceptual bone/tissue/skin/surface illustration, back-view pressure-site markers, pressure redistribution model, heel offloading goal and skin assessment/reassessment graphic. No patient photo, wound diagnosis, universal turning interval, positioning technique, dose or prescribed equipment. Actual care is individualized with assessment, patient condition, local protocol and clinical team.

Each of five steps has a complete, simple Hindi explanation with familiar English medical terms, clearly visible English caption and an explicit memory cue. The script and visuals are source-bound via SHA-256 of the original reviewed record and SVG geometry. The same recognized lesson IDs from the existing site/social inventories are retained as canonical exclusion aliases, not new independent publication counters. If any existing alias is already used or reserved, suppress the new motion variant; do not re-release duplicate material simply because its visuals are different.

All vector paths, shapes, animations and text are original code-native educational artwork; no protected figure, commercial animation, patient image, external icon or recorded media used.

## Reusable integration contract (future only; no integration in this PR)

`motion.contract(record)` supplies the exact concatenated Hindi script, existing canonical lesson identity, source pin, one approved stock `gemini-3.8-flash-lite-tts` / `Kore` voice, `language="hi"`, normal speed 1.0, word-weighted stage cues, fixed 2-second concluding reminder and zero extra posts. Familiar English medical terms are kept for natural Indian English pronunciation within the Hindi narration. The existing approved voice style, free-project and actual-provider-day reservation, account, owner authorization, source/uniqueness, AI disclosure, native/recovery/manual route, durable media reservation and permalink guards must all remain intact.

For a future verified release:

1. Select only a reviewed eligible lesson for the existing 20:00 concept slot, using its **existing canonical lesson ID** and full current history/semantic collision checks. Do not change schedule or publish an extra concept/news post.
2. Reserve one TTS request atomically against the correct isolated verified free project before the provider call. Use the shared approved voice pipeline, not a second translation/generation provider. Use the exact source-pinned speech script; no unchecked rewrite or voice/model switch. Retain speech receipt hash and original/transformed measured PCM duration.
3. Call the approved speech generator **once**. The existing shared maximum speech length is 55 seconds; this pilot requires measured speech of 48–55 seconds at normal speed plus a 2-second end hold, yielding 50–57 seconds within the owner's 50–60 second goal. No rushed playback, arbitrary padding, truncated speech or retries to fit. If actual voice is outside that band or pronunciation/meaning is poor, hold rather than silently publish or spend a second call.
4. Use `timeline(record, spoken_seconds)` and `state_at(clock, frame)` after measured speech, not the silent preview's illustrative 53-second duration. Allocate the exact 30fps speech frame count by word-weighted cues; hold the final cue for 60 frames. Timing is an **approximation**, not word-level alignment. Listen/inspect to ensure the moving diagram corresponds to actual narration. Any meaning/timing mismatch must hold the candidate.
5. `render_svg()` returns a deterministic visual frame at arbitrary stage/progress. `motion_raster.RasterMotion` caches each 1080×1920 step background and renders continuous movement on a frame copy; no external media calls. Future integration must produce/mux the original approved AAC speech exactly once with smooth 30fps frames and the existing media integrity, no-editlist, exact duration, H264/AAC and frame disclosure checks. It must not use two voice passes or publish static/silent previews as real voiced Reels. `narrated=True` sets the visible AI-generated narration notice only for genuine, verified speech.
6. No Q1/Q2, answer reveal, artificial quiz timer or extra CTA interruption: theory-only. Each step explains the actual concept and shows a useful visual cue. The ordinary factual source references and English visible UI remain unchanged in intent. Actual TTS and final 1080×1920 encoded media with valid audio have not been generated or verified here.

## Offline extent and tests

```bash
python3 social_nursing_visual/concepts/motion.py
python3 -m unittest discover -s social_nursing_visual/concepts -p 'test_motion.py' -v
```

Tests validate exact source/diagram/script pins, one-call/zero-extra-post contract, measured timing bounds and all stage boundaries, exact preview data, safe text widths and visibly changing raster pixels in all fifteen stages. With Inkscape, Pillow, FFmpeg and FFprobe available, they also encode each complete silent 55-second animation at 270×480, **30fps / 1,650 frames**, and verify the actual decoded frame count and absent audio. The viewer contains the same continuously animated 55-second fixture. Production 1080×1920 visual coordinates and sample stage raster frames are inspectable, but no actual voice or production mux has been run. A passing fixture is not clinical certification or proof of future spoken-language timing.

This branch is separate from the held four-question image-identification pilot, SSC visuals, and current production/aggregate work. Do not merge or activate as part of an unrelated release.
