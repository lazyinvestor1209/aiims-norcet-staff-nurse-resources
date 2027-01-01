# SSC CGL Mock 13 — Batch 6 editorial and CI findings

**Publication status: BLOCKED**. All 100 questions remain draft-only and `reviewed:false`. This report records the actual scope of verification; it is not independent reviewer sign-off.

## What was verified
- Official SSC CGL Tier I notice §13.8: 100 questions; four subjects × 25; 60 minutes with 15-minute sections; +2/−0.5; English Comprehension remains English-only. No Hindi is activated without reviewed translations for eligible non-English sections.
- The answer/key and explanation schema checks carried forward from Batch 4. Quant calculation spot audit on the preceding revision matched 25 expected results, with a floating-point representation artifact for 2,100; **q10 and q11 were subsequently replaced and separately recalculated: q10 altitude 8 cm, q11 B-alone duration 6 days. A second check compared all 25 current keyed quantitative values against independently computed expected results (25/25 including symbolic 40π m²). This is computational verification, not independent full distractor review**.
- Exact normalized uniqueness was checked against the 2,510 indexed SSC main questions in Batch 4 and pending CHSL Mock 08 (100). Exact stem matches were repaired.
- Screened **940 fixed-mock question texts** from pending GovPrep import PR #958 using simple token-similarity comparisons and human inspection of highest scoring candidates. Five strong paraphrase/concept overlaps were replaced: `q10` (triangle angle sum), `q11` (basic simultaneous worker rate), `r01` (barometer/hygrometer analogy), `r05` (cancelling displacement walk), `g19` (resistance SI unit). Remainder-operation and number-series prompts triggered lexical matches but had different problem mechanisms. **The remaining 848 practice questions and 21 held items were not comprehensively screened; neither was full semantic originality certified.**
- Nine GA questions now include newly located authoritative item-specific references from NCERT and RBI (some already had links). Linking an authoritative document is not an independent reviewer confirming exact pages/claims. The outstanding GA items still require specific verification.
- Question-level difficulty rubric triage estimates skewed L1–L3 (previous pass: 61 L1, 35 L2, 4 L3), without enforcing percentages. Five replaced items now require recalibration. **No whole-paper L1–L6 grade certified**. The mock-wide grading policy in PR #990 uses conceptual complexity 30%, question difficulty 25%, time demand 20%, multi-step reasoning 15%, and distractor complexity 10%. A student-solving time sample is still missing.

## CI and merge gate
- Exact-head commit `4d2b1b3b3c18`: Cloudflare passed; **package failed** during native public guide layout/indexing verification; regression was still in progress at that check. This step is outside the draft SSC question content. Do not change unrelated concurrent nursing/SEO files blindly.
- After additional commits, exact-head CI must be freshly rechecked; historical success is not sufficient. There is no green full CI claim.
- `main` advanced from `807f20fd` to `778af9d2` with concurrent nursing-related changes. Avoid broad rebases or merges until review, and preserve unrelated work.
- PR #979 stays draft, with no source index append, live mock activation, bilingual release, student-history changes, or merges.

## Still required before publishing
1. A genuinely independent reviewer must inspect every answer, wrong-option rationale and factual source on exact immutable revised content. No automated self-review may claim this signature.
2. Verify 25 GA primary sources at the item-specific level, and replace any obsolete/questionable claims.
3. Perform deeper semantic checks against pending PR #958 practice and held items, approved CHSL candidates and all newer indexed SSC main items after reconciliation.
4. Calibrate all question complexities without forced percentages, then certify a single whole-mock L1–L6 difficulty with documented evidence.
5. Review any Hindi translations for the 75 non-English-section items and the test-start language gate; English Comprehension is English-only. Without complete reviewed Hindi, publish English-only only if allowed by UX policy.
6. Run existing CI and source validators, inspect failures, and verify actual production once eligible. Neither preview deployment nor a CI run alone validates the education content.
