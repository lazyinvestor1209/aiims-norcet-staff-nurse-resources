# Held SSC visual theory inventory and renderer

**Status:** draft-only, no production integration or publication. The four source-checked teaching lessons and original diagrams extend the approved Western Ghats theory preview. They are not extra posts or a scheduler, and the existing worked-MCQ concept implementation remains unchanged.

## Content inventory

| Stable topic | Teaching focus | Original diagram |
| --- | --- | --- |
| Western Ghats rain shadow | Moist wind climbs/cools, then descends/warms; eastern side receives less rain (not zero) | West/east cross section; animated flow dots/rain |
| Peninsular rivers | Narmada/Tapi west to Arabian Sea; Mahanadi/Godavari/Krishna east to Bay of Bengal | Abstract directional diagrams; no claim of geography boundary or exact relative positions |
| Colonial revenue | Permanent Settlement 1793 fixed Company demand via zamindars; Ryotwari direct cultivator; Mahalwari village/estate, revised demand | Revenue collection unit arrows |
| Money Bill | Article 109, Lok Sabha initiation, Rajya Sabha 14 days from receipt to return recommendations, acceptance/rejection/no return | Parliament workflow, not political map or copied chart |

Facts are independently paraphrased, not textbook reproductions; references and checked passage locators live in theory_catalog.json for internal editorial use only. NCERT textbook terms restrict redistribution/republication and request permission for hyperlinks on public websites. No textbook image, page, creator script, map boundary or recording is copied. For public caption use the source title/section (not unapproved NCERT direct links) until source-link rights are cleared. No false frequency or literal PYQ claim. RRB NTPC has geography; Group D's older notice lists broader general awareness rather than explicitly promising geography questions.

## Future narrow integration contract (held)

1. Only an existing, specifically approved **20:00 IST SSC concept slot** may use this engine, replacing that slot's content, not creating extra posts. No changes now to time routing, scheduling, account, workflow, issue gate, key, branch or recovery mechanism.
2. Reuse the existing verified account chrome producer (existing `reels.base` adapter with approved logo/wordmark and footer, actual verified identity), not a screenshot/copy or unverified handle in production. `Artwork` requires a 1080×1920 chrome raster plus existing approved font paths; it copies it and paints only body y267–1659. Body uses established navy/cream/amber style and right-side safe margin. Both AI narration disclosure in-frame and production v27 AI label/caption are mandatory.
3. Pass only validated immutable selection evidence to `choose`: prior consumed theory IDs (including uncertain reservations), recent theme keys, existing ledger recent topic categories and original question anchor IDs (including used/renamed aliases; caller resolves historical revision_of), across earlier nominal and actual recent windows. Dedup before any TTS call. Keep stable lesson ID, fingerprint, topic/theme and anchors in the same existing slot receipt/write-ahead evidence after schema and recovery review. Do not create a parallel ledger, reset usage, or confuse internal IDs with actual past questions. Exhaustion or malformed/unknown state parks the slot for editorial refresh; no automatic low-quality fallback. Review a bounded recent-window policy with the owner and existing bank policy before enabling selection.
4. `load_catalog` verifies the exact source-reviewed row hash. Any modification of the factual source, script, visual card, question anchor, topic, takeaway or evidence locator requires independent source/layout re-review and a reviewed hash update. Existing scripts 138–147 Hindi words contain exact English exam terms and six complete sections.
5. Only call existing approved stock `Kore` Hindi TTS path once, with exact `transcript(lesson)` hash, same separate verified free-tier project/model, owner authorization/current main, immutable slot and Pacific day quota reservation durably persisted **before** call. No calls in this prototype, no extra translation requests, no free-tier bypass, provider swap, voice cloning, automatic retry or billing. If uncertain or failed, park/reconcile; never publish silent theory instead. Voice receipt must include model, voice, script SHA, language hi, provider-day reservation, audio/video hash, actual duration and verified AI disclosure. A script receipt is not ASR proof; listen/review pronunciation and timing.
6. `timeline` accepts measured source WAV narration duration 48–58 seconds and measured ordered low-energy gaps. Total including .6s intro and 1.4s outro is 50–60 seconds. Do not pad, rush, truncate or retry because duration is unsuitable; park/reconcile and source-review a narrower complete lesson for future use. The exact script is single call. Approximate text-length cue times are not word-level alignment; snap only to nearby measured qualifying silence windows and review actual voice/visual sequence. If no qualifying gap, intro/outro only. Real quiet-gap detector, duration and actual mixed audio proof belong to future integration. Render frame at any time using `Timing.at()` and `Artwork.render()`; no MCQ, answer options, countdown, or music. Use existing reviewed `social_motion` non-musical cue engine in measured gaps only with 80ms protection around speech. Preserve accurate concept, natural speech and accessible type.
7. Reuse existing post-render asset check, Meta v27 `is_ai_generated`, owner gate, current-main/actual cutover check, durable existing publication intent, idempotency, recovery alias handling and live permalink verification. Any unknown or mismatched ledger/voice/media state fails closed. The separate 20:00 concept integration requires an exact PR with offline fixture, full video/voice visual review, quota tests, recovery contract re-review and independent peer approval before activation.

## Offline tests

No real TTS, no network:
```
python -m unittest discover -s social_geography -p 'test_theory_engine.py'
```
Use existing approved Inter font environment (`SARKARIPE_FONT_REGULAR`, `SARKARIPE_FONT_BOLD`) or installed defaults. The fixture harness needs FFmpeg and separately reviewed social_motion effects directory (PR #1060) plus user-authorized local brand chrome screenshot **only for visual QA**, scaled to 1080×1920. Never commit it. Example:
```
python social_geography/render_fixture.py --chrome /path/to/approved-1080x1920.png --effects-dir /path/to/reviewed/social_motion --out /tmp/theory-fixtures --font-regular /path/to/Inter_400Regular.ttf --font-bold /path/to/Inter_700Bold.ttf
```
Every low-resolution 540×960 6fps fixture is 55s, using synthetic timing and quiet windows and original SFX **only**, no actual speech; this is not a production preview. Output is local and not committed. At future actual integration 1080×1920 proper FPS, exact audio review/decoded mix are mandatory.
