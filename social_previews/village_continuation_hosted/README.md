# Held independent village continuation — native hosted visual proof

This is a **new, original procedural 3D scene**, not a copy of the frozen private Blender/EGL source. It builds the second minute of the Hindi fictional bell story: an adult villager returning home, warm windows, silent bell, footprints reaching the doorway, opening door, dawn and abandoned lantern. New meshes and materials, true WebGL geometry, perspective and lighting, GPU-style software raster rendering at native 1280×720 and 24 rendered frames/second. No external clips, copied sound, copyrighted creator media, private assets, raw narration, API keys or frozen source bytes are included. The earlier private approved visual and voice are not bundled here.

## Failure recovery and checkpoint contract

This branch's PR-only workflow runs four independent 360-frame chunks on separate standard public GitHub-hosted Linux runners. Each completed chunk is uploaded immediately with frame-range, counts, exact scene and renderer source hashes, bytes/SHA256, runtime and original first rendered shot frames. Each local render can retry once, with a new temporary output; if one chunk fails the others still save. No effectful provider/publish calls to replay. A separate job obtains the exact current run/attempt chunks, independently verifies all source/range/media pins, concatenates without changing the H264 stream, decodes all 1440 frames, checks nonblack scene delivery and saves the visual-only MP4, contact sheet and receipt. The chunk artifacts and final visual-only checkpoint are retained three days, outside the ephemeral rendering desktop. Save reviewed outputs privately promptly. Public-repository artifact access is not equivalent to private storage; this workflow intentionally handles only newly authored non-sensitive visual media.

Official dependency `three@0.170.0` is exact version, npm scripts disabled; the runner's preinstalled Google Chrome/Chromium and FFmpeg are checked and their actual versions recorded. Browser launches headless with native WebGL software backend (SwiftShader) and loopback-only static source serving. No paid service. GitHub's documented standard runner image contains Chromium and Node 22+: [runner image inventory](https://github.com/actions/runner-images/blob/main/images/ubuntu/Ubuntu2404-Readme.md). [Three.js source release](https://github.com/mrdoob/three.js/tree/r170). No claims of photorealism, 4K, exact original frozen actor geometry, or physical walk-cycle perfection.

## Proposed second-minute shots (timestamps from measured private narration phrase onset, not word-perfect lip sync)

| Seconds | Shot |
|---|---|
| 0–2.28 | Hari breathes |
| 2.28–7.44 | Larger earlier muddy print |
| 7.44–10.30 | Slow walk home |
| 10.30–15.98 | Checks behind him |
| 15.98–19.26 | Lantern flickers |
| 19.26–21.66 | Knock |
| 21.66–29.26 | Closed door and voice from within; response |
| 29.26–36.10 | Bell moves but must have **no bell sound** |
| 36.10–41.54 | Physical doorstep prints appear at 38.40/40.00 |
| 41.54–44.48 | Hinged doorway opens; Hari enters |
| 44.48–47.58 | Morning, prints absent |
| 47.58–60 | Unlit lantern below bell; suspense ending, gentle hold |

Private finishing after genuine visual artifact review: align exact recovered 56.530s narration, retain speech samples, only measured transcript/phrase timing from the separate private ASR receipt, original non-musical footfalls/wood knocks (approximately 19.55, 19.92, 20.29), lantern clink during flicker, quiet ambience, two damp footprint cues, physical door creak, final quiet moment. Avoid gratuitous creator claps in the horror scene. No copied music or sound. Actual final private mix must be checked for audibility, captions, decode, continuity with first minute, and user review. This PR does not generate speech, publish, schedule or claim the final film; no existing production publisher is touched.
