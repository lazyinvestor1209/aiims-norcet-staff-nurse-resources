# Source-independent nine-effect cinematic profile (held, offline)
 
This is a **new isolated preview tool**, not a replacement for any approved video. Do not apply it to an approved scene, publisher, or the frozen village story; copy any working scene into a fresh private preview first. No provider calls, external assets, sound, or automatic publishing. The user-requested nine effect labels were observed by the coordinating task on [creatortechnoyash Reel Dhps5BAyKgt](https://www.instagram.com/reel/Dhps5BAyKgt/). They are general production techniques, not evidence of the creator's actual software. No shots, characters, music, prompt, code or footage from that Reel were copied.

## Profiles and controls

| Effect | Village/horror candidate | Clinical and exam candidate |
|---|---|---|
| Detailed geometry | Tagged cosmetic bevel 12 mm, 3 segments; optional single-level tagged subdivision, bounded mesh budget | Tagged non-factual cosmetic bevel 4 mm, 2 segments; no subdivision; never modify educational-critical geometry |
| Textures | Original procedural noise bump strength .18, distance 8 mm, scale 34 | Subtle cosmetic noise .05/2 mm/scale 55; duplicate material per tagged object, don't replace an existing normal map; no altered factual textures |
| Shadows | Actual Cycles shadow rays, tagged soft-source radius .65 m | Actual Cycles, neutral soft light radius .45 m; preserve critical visibility |
| Glow | Threshold 1.35, Fog Glow composited at .16 mix; bright objects only | Disabled to protect labels and factual details |
| Fog | Explicit bounded local volume density .018/m; diagonal optical-depth estimate <=.38 | Disabled |
| Particles | 48 deterministic original 3D motes, radius 12 mm; continuous positions at each native frame time, seeded | Disabled; do not display decorative dust as clinical particles/flow |
| Camera effects | DOF f/7 with supplied focus distance, stable shot >=1.25s, sample motion <=.55 m/s and <=14°/s | Sharp focus (DOF off), hold >=1.5s, <=.40 m/s and <=10°/s |
| Colour grading | AgX, exposure +.1, no heavy stylization | Standard transform, exposure 0, retain factual colors |
| Motion blur | Renderer shutter .22 frame, cap .25; no optical-flow interpolation or motion smear over titles | Disabled |
 
Geometric detail still depends on a correct authored model. Cosmetic bevels/subdivision or texture noise cannot invent realistic human anatomy, geographical facts or engineering geometry. Procedural motes are decorative only, not a physical simulation. Render labels and captions as a separate crisp overlay **after** effects, including glow/DOF/blur/grading. Existing protected materials/normals, educational-critical geometry and lights are not touched. Even an accidentally cosmetically tagged light with educational_critical=True must retain exact data pointer and original size/radius. Mark all critical assets `educational_critical=True`; opt into cosmetic assets individually. Passing settings cannot establish final visual/source correctness. Before any later release verify the source, composition, no hidden labels/cropping, actual native frames, decoded resolution/count/time, motion, visible text contrast, and no black/fake-upscaled/interpolated frames. Explicit approval is required separately.

## Using the held tool

```python
from cinematic_effects import configurable, apply_blender, update_particles, validate_camera_shot
p = configurable("village_horror")  # or "clinical_exam"
# Load a fresh disposable independent Blender 4.3 scene; never the frozen original.
scene["justmockai_effects_disposable_preview"] = True
# Deliberately select cosmetic objects/materials/lights:
prop["cinematic_geometry"] = True
prop["cinematic_texture"] = True
# Optional subdivision only for a separately appropriate prop.
# prop["cinematic_subdivision"] = True
light["cinematic_light"] = True
# Sample actual intended camera motion, separately inside each shot (hard cuts allowed).
validate_camera_shot(p, [(0, (0,-5,2), (0,0,0)), (2, (0,-4.8,2), (0,0,0))])
effects, motes = apply_blender(scene, p, disposable_preview=True,
    fog_bounds=((-3,-3,-.1),(3,3,3.4)),
    particle_bounds=((-3,-3,-.1),(3,3,3.4)),
    seed=2027, focus_distance_m=5.0)
# At each rendered native frame t, if motes exist:
# update_particles(motes, p, ((-3,-3,-.1),(3,3,3.4)), 2027, t)
# Existing renderer produces real frames; compose clean text afterward.
```

Never set the opt-in marker on an already approved scene. One application only; a partial failure requires a fresh copy. Configurable profile overrides are validated and bounded. Clinical cannot opt into fog, particles, glow, DOF, blur, stylistic transform, or high bump. Effects module does not save scenes, render frames, invoke FFmpeg, or publish. Particles preserve topology and deterministic positions; bake/verify any per-subframe particle motion for genuine shutter blur. This module only verifies renderer motion-blur setting; a static still cannot prove temporal blur quality. Camera guard checks the caller-provided sampled paths; do not use endpoint-only checks for overshooting splines. No silent engine/quality fallback. The existing ctypes Mesa EGL/GLESv2 or other renderers remain untouched; a future adapter must implement equivalent effects and prove actual outputs before integration.

## Engineering evidence

Blender 4.3.2 CPU (3 threads), two independent source-free 640×360 unbranded cube/lantern technical stills, eight samples each. Village all nine runtime flags true, including deterministic particle mesh update. Clinical five true and fog/glow/particles/blur false, DOF also off. Both actually rendered and viewed, first 6.169s, second 2.169s. Low sample proof is visibly noisy and not a polish/delivery-quality video. No full animation, frame-shutter perceptual test or accuracy claim. The packaged build lacks OpenImageDenoise (initial proof failed before output), so both profiles explicitly default denoise off; only set true on a separately tested supported build. Production profile sample counts 48 and 32 are starting points, not proof of final render quality. Native fast raster option remains useful for throughput; do not falsely label 8-sample still or supersampling as a 4K video.

- Local pure Python tests 7/7 passed. Subsequent actual Blender 4.3.2 setup-only fixtures verified the tagged educational-critical light data/size remain unchanged in both profiles, no rerender of prior proof or approved scene.
- Technical still SHA256 village: e7094311ff31fc25d13d04055891d7e3473129ec8c35fcdc415b070b75cf2460; clinical: 913d27ff1b49a78494ff83a99978b1208fe5774d511be50e82ae3f7e4cb66d75. Original technical proofs are not public production media.
- Run the stdlib tests from this directory: `python -B -m unittest test_cinematic_effects -v`.
- Optional local Blender smoke: `FX_PROFILE=village_horror FX_OUTPUT=/tmp/village-fx-smoke.png blender -b -t 3 --factory-startup --python-exit-code 1 --python cinematic_effects_smoke.py`. Use a fresh path; change only `FX_PROFILE=clinical_exam` for the second test. Requires Blender 4.3, no newly installed Python packages. GH CI runs only stdlib tests, not an expensive render.

Primary implementation resources: [Blender 4.3 Cycles sampling](https://docs.blender.org/manual/en/4.3/render/cycles/render_settings/sampling.html), [Glare](https://docs.blender.org/manual/en/4.3/compositing/types/filter/glare.html), [Volume Scatter](https://docs.blender.org/manual/en/4.3/render/shader_nodes/shader/volume_scatter.html), [Cycles motion blur](https://docs.blender.org/manual/en/4.3/render/cycles/render_settings/motion_blur.html), [Color Management](https://docs.blender.org/manual/en/4.3/render/color_management.html), [Blender 4.3 RenderSettings API](https://docs.blender.org/api/4.3/bpy.types.RenderSettings.html). General method only, independently authored code.
