# Surface, lighting and one-effect A/B extension (held)
 
The coordinating task directly inspected [rushiai1401 Reel DhpH7LjsxCO](https://www.instagram.com/reel/DhpH7LjsxCO/). The user requested its 12 visible labels as general cinematic techniques, not copying its exact footage, script, characters, audio or creator code. The key useful method is step-by-step comparison: keep original scene, frame, camera, light positions and seed fixed, then change one effect and inspect actual output. No guarantee that the creator used a specific renderer or that enabling all effects yields quality. This extension is isolated from the frozen village baseline and existing Reel publishers; no external asset downloads, no provider, no publication.

## Mapping all 12 labels to honest capabilities

| Observed technique | Held tool capability and limits |
|---|---|
| 2K textures | Only optional authorized original/CC0 local images, exact SHA256 and provenance, native 2048–4096 dimensions measured after load, real reviewed UVs; no resizing, no fake native 2K. Default procedural bump needs no image. Actual source resolution still requires source proof, not just pixel dimensions. |
| Normal maps | True tangent-space OpenGL +Y `Normal Map` node using Non-Color input and matching UV. Distinct from default procedural bump (scalar height); does not replace existing authored normal/bump links. Never invent medical anatomy with normals. |
| PBR roughness per material | Explicit per-object tagged authored material copies, bounded roughness/metallic/IOR/transmission by role, not one blanket value. Original A/B test shown below. Values are reviewed illustrative settings, not measured clinical material properties. |
| Ambient Occlusion / SSAO contact shadows | Path-traced geometry occlusion/contact shadows with Cycles is the alternative here; it is **not** SSAO. Geometry must make contact; inspect shadows around feet, joints and objects. No darkening labels or adding false medical structures. |
| HDRI sky / low sun | Original procedural Nishita sky with explicit low solar elevation [.1°,15°], direction and bounded strength. Optional actual local rights-verified equirectangular HDR/EXR loaded only with native dimensions and source hash; no downloaded HDRIs. Procedural sky setup tested, actual HDRI load/render not tested. Native local HDRI uses baked sky direction; no claim of repositioning its sun. |
| Soft PCF shadow maps | Frozen village native EGL renderer genuinely used 2048² shadow depth map with 5×5 PCF. New Blender adapter uses true ray-traced soft area/point lights instead, not PCF. A future raster implementation may choose PCF (or SSAO), but must prove actual renderer path and temporal stability. Never change frozen baseline. |
| Planar lake reflection | Cycles dielectric water material (metallic=0, IOR 1.32–1.35, transmission=1, reviewed .015–.18 roughness), actual closed-edge manifold mesh and reviewed geometry/bounds. Reflection is ray traced from original surface/environment, **not** a planar mirrored screen effect; requires view test. No copied lake scene, water flow/physical hydrology claim or fake ground reflection. |
| Translucent/backlit cloth | Tagged original cloth material, diffuse Translucent BSDF mixed into the original simple authored opaque shader with small factor <=.25. This is diffuse light transmission, not transparency or exposure of bodies. Preserve garment and factual asset shape. |
| Particles | Already implemented deterministic native 3D motes, bounded continuous motion, no random per-frame flicker. Decorative only, not actual blood flow/disease/physics depiction; disable for exam/clinical. |
| Volumetric fog/god rays | Actual bounded volume scatter plus a tagged spotlight cone shape and existing original occluding geometry. Rays require a real scatter/beam/scene and visible A/B review. Setup verified, visible beam render not claimed. |
| Per-pixel motion blur | Actual Cycles renderer shutter in .0–.25 frames on moving geometry/camera (profile). Not an independently implemented per-pixel motion-vector post-effect. No optical flow, interpolation, fake zoom or washing out details; clinical off. |
| ACES tone map/grade | Actual AgX or Standard in built-in Blender color management. **AgX isn't ACES**. Refuse ACES label/config until an explicit separately validated OCIO/ACES renderer and reference output prove it. Keep clinical neutral. |

No approved/factual geometry, existing mesh shape, user media, title/label data, publication schedule, or prior working baseline is altered. `cinematic_materials.py` requires explicit disposable-scene marker and tagged cosmetic object; rejects `educational_critical` before modifying shared assets. A copied material remains private to selected object. Existing maps/tangent inputs are preserved. Closed water topology check ensures each mesh edge used exactly twice, plus caller scene/bounds review; not full fluid simulation or proof of no self-intersection. Clinical profile disallows atmosphere/lighting/reflective transmission/fabric translucency or excessive cosmetic normal strength. No implicit provider or network path. User-provided local rights declarations and exact digest are preconditions, not independent licence adjudication.

## Example (fresh copied original scene only)

```python
from cinematic_effects import VILLAGE, MARKER
from cinematic_materials import LocalImage, Surface, apply_surface, apply_sky
scene[MARKER] = True
prop["cinematic_pbr"] = True
prop["cinematic_material_role"] = "wood"
# Owner-reviewed original source, actual checked SHA256 and UVs; no fetch:
# normal = LocalImage("original_wood_normal.png", exact_sha, "original-owned",
#      "Original asset creation/source evidence", True, "OpenGL-tangent-positive-Y")
# apply_surface(scene, VILLAGE, prop, 0, Surface("wood", .68, 0),
#    disposable_preview=True, asset_root="/authorized/local/assets",
#    normal_map=normal, uv_reviewed=True)
# Only if a new scene really needs dawn/dusk illumination:
# apply_sky(scene, VILLAGE, disposable_preview=True, mode="procedural_low_sun",
#     strength=.15, sun_elevation_deg=8, azimuth_deg=45)
```

## Step-by-step A/B review, not effect stacking

Use `validate_ab_pair(effect, baseline, variant)`. Pin identical source, camera, native frame size, frame index, seed; record explicit settings for all 12 named labels. Change exactly one effect key. For each actual before/after frame check claims (no changed factual geometry, label contrast, shadows/contact, texture tiling/shimmer, no fake depth, no obstructive glow/beam/fog, no induced motion blur, no color shift). Use same frame/media decode and exact hashes, actual wall times. `validate_ab_review` rejects missing affirmative visual/source checks, mismatched frame/source, unknown ACES, duplicate frame hash, missing times, or multiple effects. These are review receipts, not automatic quality inference; mark a rejected effect honestly instead of publishing. Progressively enable **only** effects that improve the scene and are worth render cost. For dynamic effects compare 3–5 native adjacent frames and actual playback in a reviewed future short test, not just a still. Preserve cinematic story timing, no forced effects on every clip.

## Actual bounded test evidence
- Combined local stdlib tests **18/18 PASS** (effects, camera, local rights/native-dimension guard, material role/critical guard, one-effect A/B guard). GitHub CI remains stdlib-only.
- Local Blender 4.3.2 actual PBR setup successfully loaded two original synthetic 2048×2048 solid probe images: base-color in sRGB, normal in Non-Color and proper tangent UV (actual loaded sizes verified). Copied original material, original normal chain absent/untouched; created closed mesh water dielectric material, cloth diffuse transmission, procedural sky, tagged spotlight in actual bounded volume, verified factual-critical protection. This is node/setup proof, not a rendered perceptual effect or image quality proof. No local HDRI actually loaded and no external images.
- One real controlled PBR roughness A/B: original brass-like sphere, fixed same original geometry, pose, camera SHA256 0b4e5e4fd502068fd310d187b74e5f2e3fb7691965bd7c0978cb412acb1d05c4, native 480×270, sample count 24, same seed. A: roughness .62, 3.851s, frame SHA256 79eacd35c77a11cdfdf9b2f1125635dda6015c899751fa4a64505fc717499fe9; B: .16, 2.972s, frame SHA256 78b0d0e386a4b6f712b163ff182765e8e3346720343f62db2cdcec8679778d2f. Both actually viewed: B has clearly tighter brighter area-light specular reflections and unchanged silhouette. Original proof no factual geometry or labels; low-sample grain in both. This does not select a universally better roughness. Cloud workspace recovered; exact PNGs and finalized A/B receipt were hash-readback verified and retained in the user's private Library (not public repo media). Final QA receipt SHA256 a3f1b6c86ee7a047f54c857f53b269c406d2d4a6afdbfbcbf43ec6452e14fed6, 2844 bytes. All code and reproducible test recipe are retained. Do not rerender approved media; use a fresh candidate.
- Run `python -B -m unittest test_cinematic_effects test_cinematic_shots test_cinematic_materials -v`. Optional local Blender material creation proof: `PBR_SMOKE_OUTPUT=/tmp/fresh-pbr-probe blender -b -t 2 --factory-startup --python-exit-code 1 --python cinematic_materials_smoke.py`. Optional render two native roughness proofs: `PBR_AB_OUT=/tmp/fresh-pbr-ab blender -b -t 3 --factory-startup --python-exit-code 1 --python cinematic_materials_ab_smoke.py`. Use non-existing dedicated output path. Not a hosted render queue, not added to publishing.

Primary sources: [Blender 4.3 Normal Map](https://docs.blender.org/manual/en/4.3/render/shader_nodes/vector/normal_map.html), [Principled BSDF](https://docs.blender.org/manual/en/4.3/render/shader_nodes/shader/principled.html), [Translucent BSDF](https://docs.blender.org/manual/en/4.3/render/shader_nodes/shader/translucent.html), [Sky Texture](https://docs.blender.org/manual/en/4.3/render/shader_nodes/textures/sky.html), [Environment Texture](https://docs.blender.org/manual/en/4.3/render/shader_nodes/textures/environment.html), [Blender 4.3 color management](https://docs.blender.org/manual/en/4.3/render/color_management.html), [Cycles motion blur](https://docs.blender.org/manual/en/4.3/render/cycles/render_settings/motion_blur.html). Techniques independently authored; no copying of reference assets.
