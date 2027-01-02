# Clinical storytelling prototype (held; do not republish the glove lesson)

**User direction:** show recognizable nurse and patient in a believable room rather than anonymous floating hands. Let the clinical decision drive the story. Keep sparse educational labels and one short natural CTA. Existing January 2 hand-hygiene Reel is already published, so this revised scene/script is a design prototype only, not a new post or replacement.

## Reusable scene design

- 1–2-second curiosity hook: establish the nurse, patient and decision at bedside. Avoid a crowded title card.
- Use original room layout: hospital bed, pillow, linens, private curtain/window, trolley, separated clean and used items, cabinet, blank monitor (no invented vital signs), sink and hand-rub dispenser.
- Five purposeful shots: establishing shot, closer supply/decision shot, medium hand-hygiene station, return to bedside, closing human-focused shot. Real articulated rig pose changes and camera positioning, not a photograph panning or a set of floating spheres.
- Fictional clothed adult characters only, no patient identity, no wound close-ups, no invasive procedure, no how-to demonstration of technique. Clinical mechanisms must be source reviewed before use.
- Script: natural expressive Hindi, preserve English exam/clinical terms. One clear problem, why, what to remember, one brief friendly save/share/follow CTA. Target 50–60 seconds, not an excuse for filler. Current proof has no new narration. Do not synthesize another voice until an approved new topic actually runs.
- Use the existing same Kore voice and one-request design; only show captions with measured reliable phrase timing. Essential teaching labels can remain; omit unreliable captions. No repeated website promotion. Semantic cues (hook, meaningful contrast, hand rub, scene transition/key point) use the native original nonmusical cue mixer in social_motion/scene_cue_mix.py, timed to real events after actual audio alignment; never copy competitor audio or add a protected melody.

## Research and rights

This prototype derives the character meshes, standard weighted game-engine rigs and chosen skin/hair/garment assets from official MakeHuman/MPFB resources. Source tool: Blender 4.3.2 and MPFB2 v2.0.15 at Git commit `f4f4f1ffa8203585730a7ce433b66738777ba168`. MPFB code is GPLv3, kept external and not vendored; its bundled output assets are CC0 and project makes no claim over the rendered output. Exact official license: https://github.com/makehumancommunity/mpfb2/blob/v2.0.15/LICENSE.md . The separately downloadable MakeHuman system asset pack: https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip ; SHA256 `b542127a8e25547c7c29c19f2d1d2adb9a664c80396ecd694095dbc8028a0107` (280737770 bytes). Pack manifest identifies each selected asset as CC0 from makehuman_system. No stock clips, soundtrack, copyrighted competitor media or face likeness. Clothing geometry from CC0 assets recolored with original material to remove logos; clinical room/props, shot design, pose decisions and script original.

Reference workflow inspiration, not borrowed footage or claims about virality: https://supersets.chrisreillyportfolio.com/zackdfilms.php describes Blender reusable scenes and character workflow; https://studio.blender.org/tools/artist-guide/shot-production/animation covers character animation; https://nursing.uncg.edu/practice-community-engagement/interactive-learning-center-for-providers-and-clinicians/video-simulations/ depicts simulated encounters; https://www.qsen.org/post/faculty-learning-module-1 demonstrates workflow decisions and simulation. Character creation/rig sources: https://static.makehumancommunity.org/mpfb/docs/getting_started.html and https://static.makehumancommunity.org/mpfb/docs/characters/rig.html . 
Clinical source pins: WHO 2025 glove/hand hygiene FAQ https://www.who.int/campaigns/world-hand-hygiene-day/2025/frequently-asked-questions and CDC Clinical Safety https://www.cdc.gov/clean-hands/hcp/clinical-safety/index.html . Existing released facts remain unchanged: gloves not substitute, change and clean between soiled and clean sites, hand hygiene before/after gloving when indicated, Moment 2, soap/water if visibly soiled.

## Reproduce the offline prototype

Requires Python3, Git, curl, Blender 4.3.x, sufficient local disk (~400 MB source cache plus rendered assets); no paid APIs or account login. The explicit asset preparation downloads pinned released open assets and verifies package bytes/licenses; it writes only the explicitly selected new workspace's Blender config. It is **not** part of the scheduled production job.

```sh
python -m social_visuals.clinical_storyboard.prepare_assets /tmp/clinical-room-workspace
python -m social_visuals.clinical_storyboard.render_local /tmp/clinical-room-workspace /tmp/clinical-room-proof --width 540 --samples 24
# Two real projected poses per shot, diagnostic:
python -m social_visuals.clinical_storyboard.render_local /tmp/clinical-room-workspace /tmp/clinical-motion-proof --mode motion-sheet --width 360 --samples 8 --shots 0 2
```

The renderer is a visual prototype. No live integration, no generation call, no scheduler or Instagram change. It emits native scene stills and a SHA256 receipt, not a finished narrated Reel. Blender headless EEVEE was not supported on the current cloud driver (EGL_BAD_MATCH); Cycles CPU works but is slower. Benchmark exact high-quality native scene proof before committing to 24 FPS full-duration rendering. For unattended free GitHub runners, prefer reusable CC0 mesh/weights/rig assets with faster native rasterization (e.g. skinning/export into an independently verified Three.js or existing EGL renderer) or a GPU-enabled approved render environment. Do not present interpolated or upscaled stills as native animation. No fake metrics or timing. The revised scene is a base for future source-reviewed lessons, not a duplicate hand-hygiene post.


## Native continuous motion benchmark (Jan 2 held prototype)

The evaluated GLB export is actual skinned character and eased camera animation, not panning/interpolating a still. Two independently posed 53-bone rigs, embedded CC0 textures, and original room geometry. Current software EGL/llvmpipe renderer is lower shading fidelity than Cycles (no Blender procedural fabric bump, not photoreal) but is substantially faster. ModernGL 5.12.0 and glcontext 3.0.0 (MIT), NumPy and Pillow are local optional dependencies, never an automated paid provider. Create a new isolated local environment, pin dependencies, and use the exact held source:

```sh
python -m social_visuals.clinical_storyboard.render_local /tmp/clinical-room-workspace /tmp/clinical-glb --width 720 --mode gltf-bench
python -m social_visuals.clinical_storyboard.gltf_egl /tmp/clinical-glb/clinical-shot.glb /tmp/clinical-native-frames 720 100 .02988215488
```

The actual 72-frame baked export took 19.45s after scene setup. At native 720×1280, the real 100-frame render (99 unique because of an initial held frame) averaged .346s/frame (34.6s total, plus 1.92s loader); earlier five CPU Cycles frames averaged 44.15s/frame. Hardware and render quality differ; this is a benchmark, not a promised production duration. A separately composed and fully decoded 4.1667s proof uses already approved existing Kore opening audio (source normalized WAV SHA256 e6fa3732fdee9108b3eb60b53f4b2cef9866d5eb24eb9eab857e048dd2aa46b3), two original scene-coded Foley cues mixed by existing `social_motion.scene_cue_mix`, measured PCM peak −1.94 dBFS, H264 720×1280 24fps AAC48k mono. Exact MP4 SHA256 7b82aea01bca5d37c3e7194f51c79cf5b66fab6a0790c0c03153b71397f1d757; not published; old voice used only for matching hand-hygiene hook, no new synthesis or new caption claims.

Production style direction: meaningful eased gestures and camera stops, deliberate stagger of patient gaze/nurse action, clear focal subject and mixed establishing/medium/detail views. Study movement craft rather than copying any creator's designs, audio or footage. Keep editorial question words sparse, avoid giant banners, precise semantic cue alignment, never place offset captions as if audio-verified. No scheduler/Meta integration. Clinical review and new topic dedup are required for later actual 50–60s source-specific implementation; this benchmark does not claim new lesson completion.


## Separate pressure-injury visual proof (held, not production)

Source reviewed in held #1194 exact 8c2aa843, identity `nursing-pressure-injury-evergreen-v1`, source ID `nursing.pressure-injury.evergreen.v1`, reviewed transcript SHA256 d463a726599f3bfb11361801f1715dd3aa09e73c513eedf66f05601a801d34a1, source scene plan SHA256 bbe7bf37c548a781e51ccd499dbdd350f120acf34b48d3bd340a698738233e41. The visual proof deliberately excludes the prior hand-hygiene narration. Clinical facts: sustained pressure can damage skin/underlying tissue through decreased local blood supply; heel and tailbone are vulnerable sites; limited mobility increases risk; prevention is individualized. Official patient guidance: https://www.nhs.uk/conditions/pressure-sores/ and https://medlineplus.gov/ency/patientinstructions/000228.htm. No wound staging, direct treatment instructions, turning interval or clinical procedure.

The exact original Blender proof source `pressure_injury_proof.py` preserves visible five-shot iteration only. Its source selectors will be refactored into the shared scene director before runtime admission. It reuses the verified two CC0 fictional adult rigs, original scene mesh, and selected CC0 clothing normal textures; no patient likeness, protected music/footage or external call. The local launcher supports only the two named held proof topics, no arbitrary script.

```sh
python -m social_visuals.clinical_storyboard.render_local /tmp/clinical-room-workspace /tmp/pressure-glb --width 720 --mode gltf-bench --topic pressure-injury-proof
python -m social_visuals.clinical_storyboard.gltf_egl /tmp/pressure-glb/clinical-shot.glb /tmp/pressure-frames 540 180 .08333333333333333
```

Actual source bake 360 frames at 24fps, 179.2s, 34MB native asset SHA256 b10b6b762f68d3da2a4b007f0571b2396b960a96db1f7a49beb639879c90c704. Native 540×960 render 180/180 unique frames at .3391s/frame, plus 5.76s load; 15s 12fps H264 visual-only proof fully decoded, SHA256 b8b2fedc450a53b3663c7ace7ac9b1b4b34b5b0540b8ccadc663c54aca1b7c75, 709012 bytes. No TTS, no audio track, no music, no posting. Earlier exact launcher benchmark at native 1080×1920 produced 3/3 unique frames at .532s/frame on the previous hand-hygiene mesh. Do not equate sample speed with completed 1080p full production.

Known visual limitations: original shorthand room still has unrelated glove/dressing tray in final pressure shot, patient finger/arm pose needs relaxation, overhead crop may show ceiling edge, the pressure-zone model is qualitative only (not measured pressure map or physiologic simulation), and lighting/fabrics are stylized rather than photoreal. This is internal art/geometry comparison, not ready for posting or a final lesson. Further creative refinement is paused until upstream reviewed Blender/animation skills are installed. Keep production separate; no scheduler, token, upload, or live-generation change.


## Upstream motion and art-direction applied (Jan 2)

The original limitations above are historical. Applied installed MIT digitalkeed 3d-art-director, 3d-modeling, 3d-materials, 3d-lighting, 3d-composition, 3d-review and iart animation-principles, motion-art-direction, shot-composition and beat-sync-editing guidance. No new skills or imported third-party media. Choose a calm, trustworthy, soft motion language: bedside patient and nurse as hero, chart as support, room fixed; modest smoothstep camera push over each two-second shot, a deliberate cut instead of a fast sweep. The old dressing tray was replaced by an original risk-assessment clipboard; ceiling removed to avoid blocking top-down framing, old floating nurse badge removed, limbs and fingers relaxed, clinical key/window/fill balance tuned and native EGL lighting adjusted. The comparison confirms the actual closing chart and bedside hand posture are more context-appropriate. No fake patient identifiers or vital readings, clinical action demonstration, new narration, music or external calls.

Reproduce the exact two-shot subset locally with the previously verified assets:

```sh
python -m social_visuals.clinical_storyboard.render_local /tmp/clinical-room-workspace /tmp/pressure-art-glb --width 720 --mode gltf-bench --topic pressure-injury-proof --shots 0 4
python -m social_visuals.clinical_storyboard.gltf_egl /tmp/pressure-art-glb/clinical-shot.glb /tmp/pressure-art-frames 720 96 .041666666666666664
ffmpeg -framerate 24 -i /tmp/pressure-art-frames/frame-%04d.png -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p -movflags +faststart /tmp/pressure-art-proof.mp4
```

Measured on Blender 4.3.2 and CPU EGL llvmpipe LLVM 19.1.7: two 53-bone rigs, 97 mesh primitives (13 skinned); source export 43.743s; GLB SHA256 e4f277814eaef3e4268b8910632a56105923b790706f38d4e32cf17ffe5fd643; raster loader 3.871s, mean 0.37948s/frame (36.43s). Real native 720×1280, 24fps, 96 frames / 95 unique (one held frame), H264 4.000s, 701341 bytes, fully decoded. MP4 SHA256 9d93a0198f3ffaaf74e707fee21bf96619d191ba17f80cb934a736a20bf24281. Actual before/after contact sheet SHA256 11d71a148f480e40ce951e79b7ceb261e36389566cfa47a505b56354f618fe13. The five offline source tests pass. This subset is a deliberately silent visual check of shots 0 and 4 only, not a medically complete pressure-injury lesson or a publishable reel. The full five-shot source remains the default; the pressure model still needs independent visual validation after the room change; native rendering still shows stylized hair/fabric, stiff facial performance and hands needing additional articulation. Keep draft held; no live changes, no claims of photorealism or verified virality.


## Complete five-shot clinical source and held narration assembler

The second art-direction pass uses distinct gestures and camera composition for establishing bedside view, heel observation, isolated qualitative mechanism, whole-patient overview, and chart review. More relaxed finger posture, slight head response, slow single camera movement per shot and meaningful mechanism labels are implemented. Exact source text and terms remain tied to the independently source-reviewed pressure injury proposal in #1194 (head 8c2aa843fecb24973c232300ba14fc916a1107d6). No eye/lip sync, photorealism, or procedural instruction is claimed.

An intermediate five-shot native GLB bake took 134.274s (240 frames, 24fps, two 53-bone rigs, SHA256 faefe511daa28a72aa998d5c9f9b375ec9c63c5892700361fc9c55bfa3b7a801). 120 independently rasterized 720×1280 frames at 12fps / 120 unique, mean .4679s/frame, load 3.401s. Actual visual inspection revealed a clinically meaningful heel/mattress gap; final source adjusts thighs/calves and camera to correct the apparent gap, open framing and keep feet visible. The final corrected bake was interrupted by cloud storage loss before it could be inspected. **The final corrected source must be tested visually, and the gap/rail visibility must be verified before completing a narrated draft.** Do not use an earlier visual where heel contact is floating to illustrate pressure on the mattress. All local assets from that transient workspace are unavailable. Neither the native source nor intermediate visual QA is a final user-facing voice Reel.

Reproduce in a stable recovered workspace with the previously verified asset pack:
```sh
python -m social_visuals.clinical_storyboard.prepare_assets /tmp/clinical-room-workspace
python -m social_visuals.clinical_storyboard.render_local /tmp/clinical-room-workspace /tmp/pressure-full-glb --width 720 --mode gltf-bench --topic pressure-injury-proof --shots 0 1 2 3 4
```

Held local composer `compose_pressure_preview.py` takes the exact 240-frame GLB with provenance receipt, actual WAV (one approved source-specific Kore narration only), exact actual-ASR receipt and reviewed measured five beat start times JSON (`source_identity`, `transcript_sha256`, `audio_sha256`, `timing_reviewed`, `section_starts` array). It streams new native frames at 12 or 24fps into FFmpeg based on exact section timing, overlays only verified measured phrases in a mobile safe area using Noto Sans Devanagari, mixes original scene-coded pop/swish/clap/tap Foley, and decodes final draft. Existing dependency: source-only `social_motion.scene_cue_mix`. It never calls a provider, writes a ledger, dispatches a schedule or publishes. Mismatched source/audio/ASR and fabricated timing are rejected. It uses natural exact narration duration; any editorial hold or additional runtime must be implemented and reviewed explicitly, never padded blindly.

```sh
python -m social_visuals.clinical_storyboard.compose_pressure_preview --glb /tmp/pressure-full-glb/clinical-shot.glb --audio /tmp/actual-kore.wav --asr /tmp/actual-asr.json --timing /tmp/reviewed-timing.json --out /tmp/pressure-final --width 720 --fps 24
```

Six source/timeline checks passed before storage reset, then source-only reconstructed from the reviewed edits. Independent exact-head rerun required. Actual new Kore Hindi narration generation succeeded separately according to verified provider workflow (duration 37.060s; SHA256 c064d040316722f5c1367467fbd29f8842ee956b8476552153362eec9d3a84d8), but the encrypted artifact cannot currently be decrypted because the same storage reset lost the authorized ephemeral key. No clear voice artifact, no measured caption receipt, no completed narrated output. Do not retry silently or publish. Remains held.


## Durable PR-only hosted native visual stage

Workflow `.github/workflows/clinical-storyboard-hosted-visual.yml` runs only on #1195's exact same-repository held branch via PR events, public repository only. It checks source tests, installs official Blender 4.3.2 and verifies its exact release archive against the official HTTPS release checksum, verifies the pinned CC0 source pack and MPFB2 commit, and builds the original 240-frame five-shot GLB. Uploads an immutable GLB + exact input provenance artifact before any rendering. The five independent bounded 10-second native 720×1280 24fps software-EGL render jobs consume that exact artifact and each retain a separately recoverable H.264 clip, complete decode/ffprobe, per-shot timing, raw frame uniqueness and three true native QA images. An assembly job validates semantic IDs/source-head and SHA256 across all five, concatenates to 50 seconds without resampling, verifies 1200 frames and full decode, and uploads full video, contact sheet and exact receipt. Names include run and attempt identifiers, 14-day retention. No source secrets, no provider, no workflow dispatch, no production schedule/publishing or TTS. It is an intermediate visual stage serving future source-specific measured voice timing, not a final Reel, and geometrical/clinical visual review is still required. Existing prior rendered artifacts are not represented as the output of this new hosted test. Host-runner results must be verified after execution.
