# SSC reviewed bilingual mock runtime (held candidate)

This adds capability, not translated live content. The existing canonical index and regular mock inventory remain untouched. Only complete reviewed mocks for the exact allowlisted official SSC profiles receive English, Hindi and English + Hindi; English-language section questions always stay English-only.

## Admission contract

For a reviewed mock, the canonical English question files remain in `content/ssc/mocks/<mock-id>/<subject>.json`, with their original IDs, option order, answer keys, and rationales. The manifest declares `"languages": ["en","hi","bilingual_en_hi"]`. Add exactly one reviewed sidecar per Hindi-eligible section, in the same row order as the canonical English shard: `mocks/<mock-id>/locales/hi/<subject>.json`. Sidecars cannot be admitted for the English subject, ordinary practice, or profiles outside the exact notice allowlist.

The optional source-index `localizationBatches` array contains exact references:

```json
{
  "path": "mocks/<mock-id>/locales/hi/reasoning.json",
  "count": 25,
  "sha256": "<SHA256 of exact reviewed Hindi bytes>",
  "sourcePath": "mocks/<mock-id>/reasoning.json",
  "sourceSha256": "<SHA256 of exact canonical English bytes>"
}
```

Each sidecar row has exactly `id, language, text, options, answer, optionRationales, rationale, reviewed`. IDs, row order, answer index and signed ordered numeric tokens (including repetition) must align; all four option explanations must be present and match the Hindi rationale in A–D order. Set `reviewed:true` only after independent factual, semantic translation, option-order, and source review. Use ASCII numerical notation, preserving signs, sequence and repetitions in every answer option. Only a genuinely equivalent reordered/repeated stem may include a reviewed optional `numericAlignment` record with `sourceStem`, `translatedStem` (exact signed ordered token arrays), and a specific `reason`; distinct signed values must still match and the exact source/sidecar SHA pins bind the reviewer’s exception. No option exceptions are allowed. A changed English shard invalidates its Hindi binding and requires re-review. The builder fails closed for stale digests, unexpected files, partial locale coverage, mismatched answer or index, malformed rationale, or unauthorized language. Do not bypass with direct inline translations.

The original question bank keeps one question per ID: count/scoring/difficulty are not duplicated. Canonical public v2 lazy shards bind the entire joined data with existing SHA256 verification. The locale signature on the saved snapshot is an accidental stale-edit guard, not a secure ranking or authenticity mechanism.

## UI and saved state

New fully reviewed bilingual mock attempts require an explicit supported language (a previous preference is prefilled for confirmation and can be overridden); the local key `sarkaripe-exam:ssc:preferred-language:v1` changes only after a successful start. Existing EN-only mocks continue unchanged. Each new localized attempt retains immutable original English text, reviewed Hindi alternative, answer index, timer/scoring profile and selected default language. The per-question display selector switches only presentation; it never mutates the answer, time, review mark or history. Result review may use the same selector. Saved English-only attempts retain their original snapshots and do not acquire new translations retroactively. Study backup accepts the new validated snapshot shape and preference while preserving older attempts.

## Scope and gates

- CGL/CHSL/MTS/CPO eligibility uses exact current registered profiles and notices; the two already registered Tier II profiles are similarly allowlisted if complete reviewed content is added later.
- No holiday activation, schedule, source-index, actual question, existing data, public route, SEO metadata, Nursing or social change here.
- CGL14 / CHSL08 held #1064 supplied actual shape validation only; its review flags remain false. Local synthetic fixtures exercise all six profiles and real digest-shard loading. Actual reviewed source and source-index admission, current-main recheck, independent content review and joint holiday overlay + native browser verification are separate gates.
- Commands: `node website/ssc-language.test.cjs`; `python website/ssc-language-browser-smoke.py` (Playwright Chromium installed). The fixture server is loopback-only and temporary; no learner data or network calls to production.
