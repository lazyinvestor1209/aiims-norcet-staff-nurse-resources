# Scene director (offline source draft)

This module automatically develops a topic-specific visual brief from an **already independently reviewed script and facts**. It does not select a news story, perform factual review, acquire assets, run a video model, render video, or publish. It is the prospective stage after source/script admission and before the existing native renderer/audio alignment. No workflow or existing production candidate is changed.

Run the synthetic example:

```sh
python -m social_pipeline.scene_director social_pipeline/scene_director_example.json
python -m unittest social_pipeline.test_scene_director
```

The example is a planning fixture only, not publishable content. Pass channel, topic, optional intent, independently supplied exact transcript SHA-256, source ID, 2–10 ordered speech beats and the exact reviewed fact IDs associated with each beat. Fact references are data, not proof of source authentication; the existing admission must remain upstream. A hook or CTA may have no fact reference. Scripts and English question text are not rewritten. 8–60 second inputs are supported; long-form film planning is not claimed.

## Why these rules

The installed and reviewed local MIT skills from digitalkeed/blender-agent-skills (#1201) and iart-ai/motion-design-skills (#1202) are read and checked against exact Git blob hashes. No remote setup, copied asset, or arbitrary supplied command is executed. An unavailable/changed guidance document produces a warning rather than holding publication over aesthetics. Applied principles:

| Source guidance | Actual plan decision |
|---|---|
| 3D art director, composition | infer reversible staging from context, one focal subject, choose camera early, wide context → meaningful detail, destination-safe negative space |
| 3D materials, lighting | restrained physically plausible materials, dominant light, readable silhouette; vary clinical/terrain/space surfaces intentionally |
| Animation principles, motion art direction | one motion personality, ease-in-out and deliberate hold, one hero plus supportive secondary/ambient layers |
| Shot composition, beat-sync editing | one camera move per beat, meaningful edit and cue anchored to the speech beat; no guessed final timestamps |
| Held iart map animation reference | map context → region/routed geographic feature → resolution, verified geometry only; no Earth Studio, AE, asset fetch or map engine install |
| Held Manim reference | stable identity, visible transformation and textual distinction, no Manim runtime claim |

The abstract mechanism pattern (macro/context → contrast if source-supported → hidden detail → payoff) is adapted without copying code or media from the incomplete Why It Works Shorts package. Clinical scenarios establish nurse/patient context, anatomy focuses on body/organ and mechanism, geography uses mapped context, jobs use notice and workplace props, history uses evidence-based reconstruction, quantitative and software scenes use stable entities, space uses source-correct light/relative motion, story uses original fictional continuity. Recruitment avoids fake official notices/logins. Context-specific vocabulary avoids inserting unrelated creator keywords into every scene. Ordinary creative choices do not request approval.

## Runtime boundaries

The output has estimated contiguous 30fps frame ranges and cue beats (pop, tap, swish, clap, reveal chime, tick): actual measured narration alignment is required for final speech-synchronous playback and the existing original scene cue mixer. No external music or creator audio is copied. No top/bottom technical metadata is intended for the viewer.

`planning_only` is the default: no general renderer is admitted for arbitrary topics. Four existing source-specific candidates (glove hygiene, CRPF nursing notice, IBPS notice, Ghats schematic) are identified only by account, intent, source ID and exact existing transcript SHA. Even for those, the existing source candidate, original reviewed scene manifest and admission remain authoritative, and this plan is **not** a replacement renderer or publication permission. A general clinical character, map terrain, history, software, story, and space renderer is not established by this module. The typed Moon/heart examples in social_visuals/concept_3d.py remain their own independent review-candidate contract; they cannot automatically consume this plan.

Existing source review, actual media integrity, rights, account identity, quota, duplicate and publication reconciliation remain mandatory. Cosmetic preferences are warnings; no additional aesthetic gate is wired in.
