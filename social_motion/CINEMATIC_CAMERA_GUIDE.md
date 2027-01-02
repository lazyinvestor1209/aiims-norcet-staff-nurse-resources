# Optional original horror camera grammar (held)
 
The coordinating task directly inspected the user’s reference [Instagram DhkpcNUAuZi](https://www.instagram.com/p/DhkpcNUAuZi/) (techplus.ai/thegrowthplus ad, roughly 44 seconds). Useful observed camera grammar: low view upward, vertical top-down depth, close warm prop/hand against a cold environment, reverse low angle, over-shoulder foreground/remote figure, dark circular negative-space POV, slow foggy face reveal. These are broad cinematic techniques, not inferred creator technology or a shot list to replicate. No copying the video, exact scene order, story, characters, well composition, proprietary prompts, music or audio. Use only our original story, geometry, props and rights-safe original effects.

## Original editable camera recipes

The new `cinematic_shots.py` is independent of the village story. These recipes are examples, not a required order or finished cinematic compositions. The compiler requires a frozen ValidatedShot with exact profile hash, recipe, anchor, heading, scale, native FPS, duration, reviewed floor, AABBs, focus distances and samples, and recomputes the complete plan before camera creation. It rejects raw sample tuples, tampered coordinates, floor, bounds and profile/FPS mismatches before materializing. Caller must truthfully supply actual reviewed AABBs; camera-center checks cannot independently verify all source geometry. Each uses original numeric offsets relative to the chosen story subject/prop anchor (world units in metres), heading, 24/25/30 native FPS, short slow bounded smoothstep paths and fixed lens. The caller selects a fresh anchor, blocking, narrative purpose and scene; the adapter creates a separate camera, never edits the old camera or scene frame range. No interpolation between shots or optical-flow/zoom warping.

| Recipe | Use case | Default lens / hold |
|---|---|---|
| low_establish | Ground-level reveal of place and scale | 24mm / 4s |
| topdown_depth | Vertical spatial relationship, slightly offset to avoid singularity | 25mm / 4s |
| macro_insert | Original object/clue/hand detail, not stock footage | 75mm / 3s |
| reverse_low | New reverse anchor and heading respecting actor axis | 27mm / 4s |
| over_shoulder | Near shoulder/foreground shape and far subject; caller stages both | 36mm / 4s |
| negative_space_pov | Hold a dark opening or quiet viewpoint to create suspense | 39mm / 5s |
| slow_reveal | Gentle physical dolly toward original reveal, no fast zoom | 50mm / 4s |
| reaction_close | Keep reaction readable; give expressions/gestures a dwell | 62mm / 3.5s |
| tilt_up | Measured tilt from clue to raised subject | 36mm / 4s |
| rack_focus | Slow selection between explicitly chosen near/far focus distances | 50mm / 4s |

For suspense use depth layers deliberately (foreground obstruction or texture, middle action, distant lit clue). Allow motivated neutral cut/insert before crossing the 180° action axis; keep recurring costume, actor position, eye-line, hand/prop orientation and direction continuous. Use warm locally motivated lantern illumination vs restrained cool environment, not a permanent dramatic filter, and keep faces/important evidence readable. Do not turn the reference's unusual POV or exact scene sequence into our repeated template. In clinical/exam clips keep factual colours and no rack focus/obscuring blur; retain sharp purposeful close-ups for explanatory detail.

```python
from cinematic_effects import VILLAGE, MARKER
from cinematic_shots import plan_shot, create_blender_camera, sequence_continuity
# Use only a new independent disposable Blender 4.3 scene.
scene[MARKER] = True
scene.render.fps = 24
scene.render.fps_base = 1
# Example anchor from the new story; inspect actual floor/obstacle geometry.
keys = plan_shot(VILLAGE, "slow_reveal", (0,0,1.4), fps=24,
    heading_deg=0, duration_s=4, min_z=.05,
    obstacles=())  # provide real authored world-space AABB obstacles
cam = create_blender_camera(scene, VILLAGE, keys, fps=24, disposable_preview=True)
# After continuity, blocking and safe framing review, caller can choose the new camera.
# scene.camera = cam
# Render 96 native frames for the 4-second 24fps shot. 97 path samples include the
# extra endpoint for shutter/trajectory continuity: do not duplicate it as a displayed frame.
```

Each path is validated at every native time sample for movement and angular speed, floor and camera-center clearance from authored AABBs (0.12m conservative padding), target distance, safe non-singular look direction and duration. Obstacles do not replace near-clip, occlusion, facial visibility, or foreground/screen-side inspection. Sampled Blender quaternion keyframes use sign continuity and linear segment interpolation; no uncontrolled spline overshoot. Hard cuts between independent cameras only. Real shutter blur is render-engine motion, not frame synthesis. For rack focus use explicit near/far focus distances and the visual profile with reviewed DOF; don't obscure educational overlays. `sequence_continuity` validates editor-supplied action ID/screen-side, cut purpose, layered staging and several colour/axis guardrails; it cannot invent or verify actual geometry blocking from labels.

Quality gates for a future 9–10 minute original Hindi village/horror production (not commissioned to render now): storyboard an original story with distinct suspense progression, test each new camera path from exact authored scene before long render, verify coherent motion and no seams, distinct shot roles and timing, actual narration/ambient cue alignment, review several decoded representative frames and the complete video. Preserve all already-approved video bytes unchanged; each future animation is a separate artifact with its own exact source/QA. No reuse of protected music/footage, no false virality or realistic-scene claims.

## Proof, dependency, scope
Pure Python deterministic profile/camera checks: 13 tests pass locally (7 effects, 6 camera). On local Blender 4.3.2, all 10 independent camera recipes materialized all sampled location/quaternion/lens/focus keyframes in a disposable scene (73–121 keys for 3–5s at 24fps). Linear f-curves and quaternion continuity checked, attempted raw/forged floor paths rejected on every recipe; existing camera remained unset and original frozen village was not accessed or changed. This is **camera animation-path creation proof**, not a new rendered horror video or quality guarantee. Tests use stdlib only; actual Blender proof optional on local computer:
```bash
python -B -m unittest test_cinematic_effects test_cinematic_shots -v
blender -b -t 2 --factory-startup --python-exit-code 1 --python cinematic_shots_smoke.py
```

Official references: [Blender 4.3 Camera manual](https://docs.blender.org/manual/en/4.3/render/cameras.html), [Blender keyframe interpolation](https://docs.blender.org/manual/en/4.3/editors/graph_editor/fcurves/properties.html), [Cycles motion blur](https://docs.blender.org/manual/en/4.3/render/cycles/render_settings/motion_blur.html).
