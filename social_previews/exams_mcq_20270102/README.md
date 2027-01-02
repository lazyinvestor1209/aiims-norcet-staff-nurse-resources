# Held complete voiced SSC MCQ prototype — January 2, 2027

The requested end-to-end MCQ includes an English quantitative prompt, four choices,
an uninterrupted 15-second solving countdown, a full friendly Hindi solution,
then a distinct time-and-work challenge with its own countdown and no revealed
answer, and one brief friendly call to follow. Exact spoken script in
`render_mcq.py`. First answer B (4% decrease) independently calculates
100 × 1.20 × .80 = 96. Second challenge is intentionally not solved on screen,
in captions, or in any public copy. This is original practice based on standard SSC
topics, not a claim of actual PYQ provenance.

**Current result:** the previous local executor rendered and visually inspected the
native 1080×1920 title/options/solution/closing stills and actual 672×420
software EGL geometry preview for coin stacks, extruded price tags and gears.
Mixed Hindi/Roman glyph handling was corrected; the original coin z-fighting
was removed using separate nonintersecting surfaces and 4× MSAA. The cloud executor
then disconnected and returned with an empty, read-only workspace. Its stills
and intermediate renders are not available. The source in this held branch
was reconstructed from the work and requires exact local rerun, complete
voiced render, audio listening and final full decode. **No claim of a completed
video.** Exams approved key mismatch stopped the separate voice-only job before
any provider call; no actual matching Kore audio exists yet. No silent downgrade,
new provider spend, scheduled or one-off publication, or change to main.

## Render and review (after workspace + authorized actual voice recovered)

1. Python 3.12 with Pillow (RAQM), NumPy, ModernGL 5.12, glcontext 3, and
software EGL (llvmpipe), FFmpeg, locally available OFL Inter and Space Grotesk
and Devanagari fonts. Original prior environment had these exact paths; if
environment changed, resolve compatible local fonts/dependencies before running.
No new install or remote fetch is authorized by this document.
2. `python social_previews/exams_mcq_20270102/gl_hero.py` renders native loops
for two actual 3D object scenes. Currency is represented by generic coins, not
counterfeit or brand assets.
3. Verify four actual approved Kore Hindi/English speech parts against the exact
script. Or one combined actual speech with four measured split ranges. Keep
voice completely separated from timer and cue original non-musical SFX. In the
combined case, use measured start/end timestamps, never guess from a script
or play unintended words. Captions contain only measured, verified spoken
phrases with English/Hindi font shaping; no fabricated ASR.
4. `python social_previews/exams_mcq_20270102/render_mcq.py --audio Q1.wav solution.wav Q2.wav CTA.wav --captions measured-captions.json --solution-marks measured-solution-cue-times.json --out review.mp4`
   The four solution-relative marks are 100, 120, 96 and answer B reveal;
   align with actual spoken arithmetic. The source may also accept
   `--audio combined.wav --boundaries voice-splits.json`. Keep source receipt
   and original authorized actual speech with the private media review.
5. The renderer uses one calm 4s native EGL camera/geometry loop in each question
and independent editorial motion for arithmetic bars and closing; no flash,
answer leak on countdown, crowded top/bottom, or technical UI labels. The
existing original scene cue mixer handles timer ticks, transition swish, list
clicks, answer clap and actual speech ducking/headroom. It requires real audio.
6. Fully decode H264/AAC; inspect contact sheet including both 15s intervals,
both options, every arithmetic step, exact final answer, Q2 no reveal, Hindi
font glyphs, audio loudness and actual audible voice/cues. Fix any quality or
factual issue and render again from the same verified actual voice, no new
provider call needed. Preview only until owner has reviewed the format. This
isolated source branch contains no workflow changes, media, keys, provider
requests, channel activation or new publishing mechanism.
