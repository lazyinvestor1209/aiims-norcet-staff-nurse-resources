# Original non-musical transitions — review-only candidate

This held integration candidate adds local narration assembly imports and offline tests only. No live publisher is enabled. It contains
deterministic, original short sound events and an animated 12-second preview
fixture. No sample recording, song, music API, paid service, or third-party
motion asset is included.

## Recommended design

Use one subtle cue only when the visual meaning changes, e.g. opening a
question, revealing an answer, or closing a segment. Original filtered-noise
pop, list tap, fact emphasis, soft impact or whoosh may last 0.12–0.30 seconds;
timer ticks are a short special case within the exact countdown. Never put
applause or decorative effects over speech. When no safe gap exists, omit the
effect. No flashes, aggressive zooms, moving or obscured question text, random
effects, or changes to real exam timer/answer reveal. Keep the layout and
legible text stationary; animate only card accent, background, progress bar,
or highlight. Start/stop a quiet tick at the actual countdown boundaries and
keep news/concept posts without countdown entirely tick-free.

The existing verified narrator, captions and correct answer timing have
priority. Pass in measured spoken phrase intervals and actual timer boundaries;
reject missing/uncertain timing in integration. Sound is scheduled in absolute
time, not by shortening clips or cross-fading spoken audio. Validate a
speech-guard gap of at least 80ms around important words; verify decoded
audio and actual publication frame/timing in a temporary candidate before
enabling it. The effect track is low (−19 to −29 dBFS sample peaks) and only
contains non-musical transients. Mix with existing narration only after
checking source and final decoded mix peaks (target true peak <=−1 dBTP);
lower/suppress effects if there is any doubt about intelligibility. Do not
normalize a silent/tiny SFX track up to voice level. If narration timing
is uncertain, render without effects rather than guess. The fixture has no
voice and cannot independently verify a final spoken mix; its five-second
countdown is solely a preview, not the real Reel countdown specification.

## Tool research (primary references)

- Existing Pillow drawing + FFmpeg encoding is the lowest-complexity local
  solution for short polished UI/callout transitions. FFmpeg
  [filter documentation](https://ffmpeg.org/ffmpeg-filters.html) documents
  xfade/overlay and sidechaincompress. xfade needs matched resolution,
  pixel format, rate and timebase; it overlaps streams, so a whole-video
  crossfade can accidentally trim actual quiz countdown and speech. Prefer
  frame-local accents and absolute time cue placement. Sidechain compression
  can attenuate background effects behind speech but is not a substitute for
  excluding effects on speech.
- [Manim Community](https://github.com/ManimCommunity/manim) and its
  [community MIT license](https://github.com/ManimCommunity/manim/blob/main/LICENSE.community)
  make original formula derivations, graphs and visuals a promising second
  stage. MIT software license does not grant other people's character artwork
  or visual clips. Add only after separate dependency and performance review.
- [lottie-web](https://github.com/airbnb/lottie-web) is an MIT renderer
  ([license](https://github.com/airbnb/lottie-web/blob/master/LICENSE.md)).
  Animation JSON, fonts/images and each underlying design have separate
  licensing; do not use an arbitrary downloaded animation merely because
  the renderer is MIT.
- Kenney UI audio has a [pack-specific CC0 notice in a Godot mirror](https://github.com/Calinou/kenney-ui-audio/blob/master/LICENSE.txt),
  but direct origin was blocked here and this mirror is not independent
  verification of every exact audio asset. No external pack has been imported.
  Original procedural effects avoid external rights/provenance risk or fetches.

## Offline test and preview

```sh
python3 -m unittest discover -s social_motion -p 'test_effects.py'
python3 -m social_motion.demo /tmp/justmockai-motion-preview.mp4
ffprobe -v error -show_streams -show_format /tmp/justmockai-motion-preview.mp4
ffmpeg -hide_banner -i /tmp/justmockai-motion-preview.mp4 -vn -af volumedetect -f null -
```

Only demo uses Pillow, local DejaVu fonts and FFmpeg; effect synthesis and
tests use Python stdlib. Demo writes to a new target, no live publishing.
Preview: 540×960, 30 fps H.264/AAC mono 48 kHz, 12 seconds; original pop,
whoosh, impact, tick, quiet gaps designated for future narration. Verified
four unit tests (deterministic signal, peak, boundary, overlap rejection,
timer/speech silence, smooth ramp); independently decoded the exported video
and measured max decoded sample peak −24.42 dBFS. Exam answer remains hidden
until exact 8.000s demo boundary, countdown from 3.000s to 8.000s.
Held candidate only. The shared renderer uses explicit visual-event labels at actual frame starts, declared by the exact existing render plan. It mixes only into measured near-silence (PCM16 peak ≤24, RMS ≤8, with 80 ms guards); it never stretches a gap, changes a countdown or guesses word-level timing. Skip otherwise. Every event has an internal mixed/skipped receipt. Countdown ticks retain the existing 30 ms cadence plus the final-three-second 530 ms accents, and are never inserted into theory/news without an actual countdown. No extra TTS request, no music, no account or publishing changes. Unit and decoded timing fixtures use synthetic voice-like PCM only, not a real voice-provider sample.
