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
