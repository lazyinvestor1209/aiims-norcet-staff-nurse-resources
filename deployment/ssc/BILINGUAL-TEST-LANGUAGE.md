# SSC test-start language (English / Hindi)

Scope: JustMockAI SSC full timed mocks, never a global site/Nursing language switch. The pre-test dropdown appears only for an officially eligible precise profile and a complete reviewed Hindi localization for every eligible non-English question. English Language/Comprehension always uses its canonical English stem/options/solution, regardless of selection. A fully English-only paper continues with the existing preflight, no language dropdown, no added action. Unsupported or partially localized tests remain English-only; an invalid/stale localization fails catalog validation, not silent fallback.

Official authorizations for exact profiles:
- CGL 2026 Tier I §13.8.1 p25 and Tier II Paper I Session I §13.9.7 p28: https://ssc.gov.in/api/attachment/uploads/masterData/NoticeBoards/Notice_of_adv_cgl_2026.pdf#page=25 ; https://ssc.gov.in/api/attachment/uploads/masterData/NoticeBoards/Notice_of_adv_cgl_2026.pdf#page=28
- CHSL 2026 Tier I §13.8.1 p17 and Tier II Session I §13.9.10 p19: https://sscmpr.gov.in/newlook/downloads/noticeboard/Notice_of_adv_chsl_2026_07092026.pdf#page=17 ; https://sscmpr.gov.in/newlook/downloads/noticeboard/Notice_of_adv_chsl_2026_07092026.pdf#page=19
- MTS 2025 CBE §14.5.4 p20: https://ssc.gov.in/api/attachment/uploads/masterData/NoticeBoards/Notice_of_adv_mts_2025.pdf#page=20
- CPO 2026 Paper I §12.2 p16: https://ssc.gov.in/api/attachment/uploads/masterData/NoticeBoards/Notice_of_adv_CAPF_2026.pdf#page=16

Do not generalize authorization to new profiles or years; independently verify their official notice. Additional language options, e.g. GD English/Hindi language-subject choice or regional languages, need their own reviewed exam-specific contract and capability. No blanket translation of English language sections.

## Reviewed authoring data

Optional additive field on a new reviewed canonical SSC question (never language-double-count):
`localization.hi = {text, options, answer, rationale, optionRationales, reviewed:true, sourceSignature}`.
Use natural Hindi review of stem, four aligned options and all four option rationales; preserve canonical answer index. The combined Hindi rationale must have A–D prefixes with correct/incorrect Hindi labels सही./गलत. and the corresponding four rationale strings. Compute `S.localizationSignature(q)` from canonical ID, English stem, A–D order, key and rationale only after independent academic and language-equivalence review. A signature is just a stale-edit guard, not proof of review. Existing English source, IDs and old snapshots are not changed. The public v2 builder carries the reviewed extra field with the normal content-addressed question shard.

The selector is intentionally disabled until complete reviewed Hindi content enters the active catalog. The GovPrep migration intake in Drafts/SSC retains source Hindi sidecars and original keys; it is not already active. Map and independently verify those records, expand all four option explanations in both languages and retain source provenance before adding to the scoreable catalog. Do not republish draft or duplicate content. The first eligible 100-question CGL Tier I simulation is the next release target.

## Runtime contract

Explicit language selection and acknowledgment before timer start on eligible papers. Hindi snapshots store the localized text and options in original index order plus the same key; English questions stay unchanged. An immutable optional displayLanguage field distinguishes Hindi attempts; old English attempt serialization remains byte-compatible. Saved history, score, timers, section/session rules, progress and private backup/import are preserved. No automatic translation or mid-test switch. Regression tests cover complete/incomplete/stale localization, forbidden English localization, six profiles, unchanged scoring/timer and backup round-trip. Do not claim live browser functionality until genuine reviewed bilingual mock data is deployed and verified.
