# Audio production guide — original Foley + creator cues, review only (2 January 2027 IST)

## Practical first choice

Use our already available FFmpeg, approved narration and original procedural or securely licensed Foley. The current `social_motion/effects.py` is the existing protected mono/transient contract. The additive `cinematic_mix.py` is a standalone private review prototype with original seeded effects, stereo panning, ambient/foley ducking, timed creator accents and countdown guards. It is deliberately not imported by a production publisher. For a more natural sound than synthesis, audition a few exact recorded CC0/CC BY assets from the verified providers below, pin and review before introducing a new asset or dependency. No batch download, network install, paid library or global plugin/skill change.

Use approved stock Gemini **Kore**, natural Indian female English question/continuous plain Hindi explanation, with its exact source and authorized project. The user wants voice but this separate sound-effects demonstration does not have a dedicated YouTube/project TTS authorization, so no voice was generated. Do not borrow existing Instagram quota or fake the approved voice. No music was generated or copied; procedural Foley is original non-musical effects. A bell strike is an object resonance, not a song.

## Free-source and tool research (checked primary sources)

| Source | What it enables | Rights / safe handling |
| --- | --- | --- |
| [Meta Open Sound, Oculus pack](https://github.com/facebookincubator/Meta-open-sound/blob/main/corpora/oculus-audio-pack/README.md) and [official WAV releases](https://github.com/facebookincubator/Meta-open-sound/releases) | 289 physical/UI/VR sounds across 508 files, 24-bit 48 kHz WAV source; use category indices to choose a small exact sound. | CC BY 4.0, commercial media allowed with creator/title/license/link and change attribution. Save exact release/version/file hash and credit in final description. No broad auto-download. |
| [Kenney Interface Sounds 1.0](https://www.kenney.nl/assets/interface-sounds) | 100 UI sounds: short clicks, pops, switches, confirmations. | Original creator pack marked CC0; verify actual archive license before use. No paid all-in-one bundle; link optional credit and exact asset. |
| [FoleySet project authors](https://musicinformatics.gatech.edu/project/foleyset-a-multi-level-human-annotated-foley-sound-dataset/), [benchmark/source metadata](https://github.com/WangSun725/FoleySet-A-Multi-Level-Human-Annotated-Foley-Sound-Dataset) | 10,000 human-annotated real Foley clips across footsteps, cloth, liquids, metals and props; source IDs/URLs/uploader/tags aid exact search. | Collected CC0 Freesound clips; verify exact Freesound item current license and dataset version/hash. Don't download the whole archive for one effect; no training requirement, no use of unknown clips. |
| [BigSoundBank official license](https://bigsoundbank.com/licences.html) | Real field/prop recordings, useful for nature ambience and natural textures. | Only sounds explicitly marked “Free and royalty-free”; site describes CC0-like/public-domain permissions and commercial reuse, optional credit. Verify exact file page and terms; no login/certificate creation without owner. |
| [foleykit](https://github.com/rudqlsdla/foleykit) and [sound license](https://github.com/rudqlsdla/foleykit/blob/main/LICENSE-SOUNDS.md) | Deterministic code-generated ambience, UI, props, whooshes and impacts; repository states 1,000 synthesized sounds. | Original project code MIT, generated sounds CC0 per declared license. Community repository: illustrative candidate only, audit exact code, version, transitive packages before installation. No npx auto-execution. |
| [jsfxr](https://github.com/chr15m/jsfxr) | Retro procedural clicks and beeps suitable for a very limited stylized UI use. | Upstream Unlicense; verify exact release and generated asset rights. Avoid retro game-like bleep for realistic Foley, no copied music. No install here. |
| [Barty-Bart motion-graphics sound-effects skill](https://github.com/Barty-Bart/motion-graphics/blob/main/skills/sound-effects/SKILL.md) | Practical idea: cue list, per-item license manifest, measured exported loudness/true peak, mono/stereo comparison and specific human QA times. | [Upstream MIT code license](https://github.com/Barty-Bart/motion-graphics/blob/main/LICENSE); study only. The skill chooses real recordings (we may also use our independently authored original procedural non-musical Foley), references music/runtime Mixkit downloads and contains executable setup. Do not copy skill text, bundled assets, prompts, tracks or install automatically. We implement a separate repo-native workflow. |
| [Mixkit license](https://mixkit.co/license/#sfxFree), [terms](https://mixkit.co/terms/) | Final-media sound effects, if exact allowed use confirmed. | Not CC0, no raw bank redistribution or automated scraping; do not put source files in a public repo/tool/template. Hold any unclear per-item terms. No login or paid subscription. |
| [Sonniss GameAudioGDC](https://sonniss.com/gameaudiogdc/), [bundle license](https://sonniss.com/gdc-bundle-license/) | Recorded production Foley and ambiences. | Free collections final-media use; official page explicitly forbids AI/ML training. Raw sample redistribution/API extraction not authorized; retain license proof with actual item, no massive download. Separate license page inaccessible in current search, so hold exact items until verified; do not assume broadly open. |
| [FFmpeg filters](https://ffmpeg.org/ffmpeg-filters.html) | Mix buses with `amix`, `pan`, `adelay`, `afade`, `sidechaincompress`; measure final EBU R128 via `loudnorm` and peaks. | Existing local CLI, no added dependencies. Review actual build/licensing if redistributing binary; media output rights depend on source assets. Sidechain compressor is available; prototype uses explicit reviewed cue-window reduction to preserve timing, not an automatic untested production change. |
| [Spotify Pedalboard](https://github.com/spotify/pedalboard) and [GPL notice](https://github.com/spotify/pedalboard/blob/master/NOTICE) | Studio-style filters, dynamics, reverb and optional plugins. | GPLv3 distribution implications, VST third-party terms; no dependency or commercial distribution change without review. Current FFmpeg/std-lib route is sufficient. |
| [librosa](https://github.com/librosa/librosa), [onset code](https://github.com/librosa/librosa/blob/main/librosa/onset.py), [ISC license](https://github.com/librosa/librosa/blob/main/LICENSE.md) | Potential local transient/onset analysis to compare an audible effect with visual action. | ISC software; analysis is not ownership, subjective listening or exact word-timing proof. No new dependency here. |
| [RNNoise](https://github.com/xiph/rnnoise) | Speech noise reduction if actual supplied dialogue has noise. | Code BSD-3-Clause, build auto-downloads model files; exact checkpoint/output rights and effect on spoken intelligibility need review. No automatic model download. |
| [MMAudio model card](https://huggingface.co/hkchengrex/MMAudio) and [code](https://github.com/hkchengrex/MMAudio) | Automatic video-to-audio research. | Checkpoint explicitly CC BY-NC 4.0 even though code MIT: **hold commercial publication/monetized pipeline**; do not use as fallback. |
| [HunyuanVideo-Foley upstream](https://github.com/Tencent-Hunyuan/HunyuanVideo-Foley) and [license](https://raw.githubusercontent.com/Tencent-Hunyuan/HunyuanVideo-Foley/main/LICENSE) | Native video/text-to-Foley model; upstream XL requires 16 GB VRAM (8 GB offload), XXL 20 GB (12 GB offload). | Community license excludes EU, UK and South Korea, other terms and actual use/weights rights require check; GPU not established for standard free CPU runners. Hold model/weights/territory activation. |

A licensed library file may be appropriate for final media without being redistributable. Free does not mean raw repository assets, a tool bundle, training data or API access. Each externally sourced file needs exact creator/asset title, source URL, retrieved date/version, license URL and scope, SHA-256, attribution and modification record; generated original sounds need source algorithm/version, seed and parameter manifest. Never fetch protected music or copy another creator voice/audio, even if a public video demonstrates pacing.

## Sound brief and cue plan

Maintain independent layers: speech centered and intelligible, physically motivated object movement, sparse ambient field, and deliberately brief motion-graphics cues. The perceived placement and distance must reflect the scene (use mild stereo pan rather than hard left/right); downmix must remain audible on a phone. Preserve a quiet interval before a surprise or difficult question. Do not insert rain or generic music under timed questions; do not use an exam timer or diagnostic sound as a decorative unrelated effect.

For each cue store `kind/start/duration/db/pan/seed/purpose` plus exact image/video identity, actual spoken windows and protected countdown (if any). A licensed asset implementation must also pin exact asset SHA and rights record independent of cue timing. Prototype supports specific original Foley families and accents, rejects accent/speech overlap or non-timer sound during a protected quiz countdown, requires exactly one tick per each of the fifteen seconds when a countdown is declared, requires actual PCM if a speech window is declared, and keeps voice unchanged while reducing original Foley/ambient bus about 13dB under a known spoken window. No automatic speech alignment claimed. Onset detection/word timing requires actual review or separately verified tools. Never stretch a spoken clip arbitrarily or shorten a 15s countdown.

Creator-style cues are a vocabulary, not a mandatory list:

| Visual moment | Typical non-musical sound |
| --- | --- |
| Slide/list item enters | light click/pop or restrained filtered whoosh; not on every word |
| Question/choice appears | a small tick/soft reveal cue before speaking |
| Timer begins | initial tick, then one tick per actual second, exact 15s boundaries; no other effects while thinking |
| Correct answer/result reveal | concise clap/pop/soft impact, not a familiar melody or copyrighted meme audio |
| Cutaway or camera transition | brief airy/prop-matched transition sound with quiet tails |
| Person moves/opens door/holds prop | actual Foley texture timed to contact; ambience across cuts rather than a constant exaggerated thump |
| Nursing mechanism / science | quiet source-appropriate illustrative sound only; no misleading physiologic signal or fake alarm |
| Concept/news explanation | speech first; occasional brief accent on one meaningful transition and one friendly short CTA |

## Offline prototype and actual corrected village review

From repository root (no new dependency):
```
python3 -m unittest discover -s social_motion -p test_cinematic_mix.py -v
python3 social_motion/cinematic_mix.py --plan social_motion/village_corrected_sfx_plan.json --out /path/to/new-review.wav
```

The plan is a reproducible source-specific example, not a license to fetch the source clip. It describes the exact owner-provided corrected full-framing village clip SHA-256 `e19a39127786f32fb45fd80947e95f75f73c20ff5bc18b7b303cef17fac57cfe`; the binary remains private in the owner's Library. No video/audio binaries committed. Original source is native 1280×720, 24fps, 120 frames, exactly 5 seconds. Original audio only was replaced with original 16 timed stereo Foley cues; kept video bitstream and every decoded frame identical. Private output SHA-256 `02f2d2666c0d075865e31d5647d0eed11610602e38f61f5bb638c41c94cb5492`. Five local unit tests passed. Independent real output full decode, exact durations and 120 frame MD5 comparison passed. Corrected source old −29.42 LUFS / −13.73 dBTP; new encoded AAC stereo 48 kHz 128kbps −20.48 LUFS / −3.57 dBTP after conservative uniform +6dB. Mono downmix −23.57 LUFS / −6.01 dBTP. These are measured source-specific loudness results, not a promise of perceived quality. Agent audio playback unavailable; owner should listen to the final preview. No voice, music or API call.

Suggested listening checks on corrected video:
- **0.05s** first dirt heel/toe and soft environmental bed.
- **0.94s** alternating grit footfall as traveler walks, stereo width without obvious panning distraction.
- **1.75s** subtle closer-shot handoff, no sharp interruption.
- **2.25s** first object bell strike, location/reverberant tail rather than generic alarm.
- **3.50s** final bell reveal and natural quieter decay/empty-scene ambience through closure.

Prototype receipt stores WAV SHA/source SHA, generator SHA, cue plan, seeds, voice presence and PCM peak/RMS; final mux/encoded loudness should be separately recorded. Use FFmpeg actual decoded audio `loudnorm=I=-16:TP=-2:LRA=7:print_format=json` as an analysis pass for narrated media, not automatically rewrite audio. For SFX-only draft use a lower target like −19 to −22 LUFS depending content; never normalize away silence, clip transient peaks or distort narration. Always retest encoded media true peak and mono downmix, full decode, exact original frame hashes if audio-only edit, intelligibility and actual scene timing. If final subjective listening is unavailable, state the limitation and send user specific timestamps. No automatic publication.

## Future integration hold

This source-only prototype has no Meta calls, no GitHub publication workflow, no new secrets or external service. It does not enable a recurring renderer or alter owner-approved 06/10/16/19 schedule, existing sample policy, quota, titles, prior post ledger, recovery or 10 AM carousel. Bring a separately reviewed real narrated sample, exact voice rights and provider project/day quota (Pacific day vs IST nominal), actual duration/sync/decoded QA, rights manifest and production-admission proof before connecting it to the workflow. No paid fallback or old silent Reel substitution.

The final source-only countdown validation was subsequently tightened and all five local tests were re-run successfully. The corrected sample's unaffected village plan renders the same byte-identical WAV SHA-256 `3b48f1c4163d815f064bcc3dabda213f981c741b769af5c0c60e7604284d0740`; the original private receipt identifies the earlier generator bytes. No claim of subjective listening QA is made.
