# Batch 1 Evidence Register — YouTube Research, Deduplication & 50+50 Roadmap (31 December 2026)

Status: **Draft PR / internal provenance register** (not learner-facing clinical references).
Branch: `batch-1/ssc-cgl-m15-and-norcet-mains-015` (non-colliding with open PRs #969 CHSL M08, #979 CGL M13, #1002 CGL M14, #1036 NORCET M014).

## Progress toward 50 SSC + 50 NORCET full mocks

| Exam track | Live on `main` | Open draft PRs | Added in this Batch 1 PR | Remaining to reach 50 |
| --- | ---: | --- | --- | ---: |
| SSC full mocks (JSON) | 23 (`12` CGL, `7` CHSL, `3` MTS, `1` CPO) | #969 CHSL M08, #979 CGL M13, #1002 CGL M14 | `cgl-2026-tier1-mock-15` (100 Q: 74 migrated GovPrep + 26 original) | 26 beyond `main` (23 beyond open PRs) |
| NORCET Mains full mocks (Markdown) | 13 (`001–013`) | #1036 NORCET M014 sec 1 JSON | `NORCET-Mains-Test-Series-015-160.md` (160 Q: 128 reused + 32 fresh) | 36 beyond `main` (35 beyond PR #1036) |

## Five-provider Nursing YouTube research (internal provenance only)

No competitor question text, answer keys or videos are copied or presented as learner-facing clinical references. Direct video playback/timestamps remain unverified at individual item level and are recorded honestly as gaps pending manual check.

| Provider | Discovered YouTube/public references (checked 31 Dec 2026) | Coverage note / gap |
| --- | --- | --- |
| Nursing Wallah by PW | `https://www.youtube.com/watch?v=pewWhe00c10` (Final Punch Session, PYQs & Clinical Scenarios, Sep 2026); `https://www.youtube.com/watch?v=9S-gnuaNXsw` (NORCET 11 Pre-mains MCQs, Sep 2026) | Broad clinical-scenario and MSN style verification only; item-level timestamps pending |
| Utkarsh Nursing Classes | `https://www.youtube.com/watch?v=NKMzvTgmJgw` (NORCET 11 Mains Maha Marathon 1, Sep 2026); `https://www.youtube.com/watch?v=EmG5LFgBC54` (Maha Marathon 2, Sep 2026); `https://www.youtube.com/playlist?list=PLpIz0Dy1wvDw6aMdpfdPvFY6ZaQhaQyY0` (Clinical Scenario Questions) | Broad syllabus revision check only; item-level playback pending |
| NPrep Nursing Classes | `https://www.youtube.com/watch?v=rMWfe9KzP1I` (NORCET 11 Mains Paper Solution 2026, Sep 2026); `https://www.youtube.com/watch?v=Qk7o78ysDgQ` (CHN recall); `https://www.youtube.com/watch?v=kSAEfbEuA_8` (FON recall) | Broad topic coverage confirmation only; no recalled questions copied |
| Adda247 Nursing | `https://www.youtube.com/watch?v=AdCgbDBi-2k` (FON NORCET 12 Prelims/Mains, Dec 2026); `https://www.youtube.com/watch?v=OfL63CTdkq0` (All Nursing Subject MCQs #1318, Dec 2026); `https://www.youtube.com/watch?v=J9QHG5MRyZM` (Shock/NORCET 12 MCQs, Dec 2026) | Broad clinical priority confirmation (shock, ECG, FON) |
| Vijay Education | `https://www.youtube.com/watch?v=hiqp4KQIoXA` (FON & CHN #20 NORCET 12 Special, Dec 2026); `https://www.youtube.com/watch?v=GAHUMxkT9B8` (NORCET 12 & Nursing Officer 2027 Update, Nov 2026) | Broad nursing officer update and FON/CHN check |

## SSC YouTube research (internal provenance only)

Used solely to verify 2026 Tier I pattern breadth and topic emphasis across Reasoning, GA, Quant and English. Zero questions copied from videos.

- Reasoning: `https://www.youtube.com/watch?v=IDEpa0lZ24M` (Parmar SSC, CGL Tier I 2026 Reasoning top questions); `https://www.youtube.com/watch?v=EbmTqUqatQE` (SelectionWay SSC, Reasoning Mock 01); `https://www.youtube.com/watch?v=MfhPfHZGsQg` (Reasoning Mock 01, 2026)
- Quantitative Aptitude: `https://www.youtube.com/watch?v=_7oUFsrOdfc` (RBE, CGL 2026 Live Mock 7 maths solution); `https://www.youtube.com/watch?v=8qQAmlz0T5Y` (Rakesh Yadav, CGL Maths Mock 2026); `https://www.youtube.com/watch?v=8DBvdQrA-dQ` (SelectionWay, Maths Speed Test 1)
- English Comprehension: `https://www.youtube.com/watch?v=jh1Gx5-gmT4` (CGL 2026 English Super Mock 10); `https://www.youtube.com/watch?v=t9r2W9V-as8` (English Mock Test 01); `https://www.youtube.com/watch?v=CtSIEh19CZY` (CGL Mains English Live Mock 02)
- General Awareness: `https://www.youtube.com/watch?v=PgA6ugQiCVE` (SSC Testbook, CHSL/CPO GK GS Classes, Dec 2026)

## Deduplication verification summary

### SSC CGL Tier I Mock 15 (`Drafts/SSC/Mocks/cgl-2026-tier1-mock-15/`)
- Staged in `Drafts/SSC/Mocks/cgl-2026-tier1-mock-15/` (not yet added to `content/ssc/source-index.json` or `website/practice-schedule.js`) pending independent peer review and serial release after `mock-13` and `mock-14`.
- Screened all 100 staged items of GovPrep `cgl-2026-full-01` against all `2,510` active SSC questions (`website/ssc-catalog.json`).
- **Removed 10 GovPrep overlaps/duplicates** before building: `CGL26-MB-REASON-08` (cube painting), `CGL26-MB-REASON-09` (cube net), `cgl-2026-01-m2-ga-04` (ozone layer), `cgl-2026-01-m1-quant-05` (exact `x + 1/x = 5` duplicate), `CGL26-MA-QUANT-02` (intersecting lines), `CGL26-MA-QUANT-04` (fraction between), `CGL26-MB-QUANT-07` (trig identity), `CGL26-FULL-01` (internal duplicate of +10%/-10%), `CGL26-FULL-02` (HCF same remainder), `CGL26-FULL-04` (ladder angle).
- Also caught and replaced 5 overlapping newly drafted items during automated Jaccard screening (`r22` faulty clock, `q08` ₹2,500 SI, `q10` `sin θ = 3/5`, `q21` 3-yr CI-SI, `q22` tangent-secant).
- Final result: **0 exact stem collisions, 0 exact objective collisions, 0 semantic Jaccard overlaps >= 0.45** across all 2,510 active SSC questions.
- Difficulty & key balance: **10E/10M/5D** per section (`40/40/20` total), **25 A / 25 B / 25 C / 25 D** globally (`7A/6B/6C/6D` R, `6A/7B/6C/6D` G, `6A/6B/7C/6D` Q, `6A/6B/6C/7D` E).
- Preserved Hindi provenance note: the 74 migrated GovPrep items retain original ID provenance in `source.reference`; corresponding verified Hindi sidecars remain in `Drafts/SSC/GovPrep-Import-2026-12-30/` for future bilingual allowlist review.

### NORCET Mains Mock 015 (`Mock-Tests/NORCET-Mains-Test-Series-015-160.md`)
- Built from **128 clean-English, unheld chapter-practice items** (17 chapters) + **32 newly authored original clinical scenarios** covering all 18 remaining chapters plus 14 high-yield clinical topics = **35 / 35 nursing curriculum chapters covered**.
- Excluded: all `20` held files in `deployment/publication-holds.json`, all `2,100` active & archived master-paper stems (`001–013`), all `16,325` chapter-mock stems, and all `256` reused `practiceKey` values from composites `012` & `013`.
- Difficulty & key balance: **16E/16M/8D** (`13/13/6` reused + `3/3/2` fresh) and **10A/10B/10C/10D** (`8/8/8/8` reused + `2/2/2/2` fresh) in **every single 40-question section** (`64E/64M/32D`, `40A/40B/40C/40D` total).
- Exact provenance manifest saved at `Evidence/nursing/2026-12-31/norcet-mains-015-composite-candidate.json` (paper SHA-256 `6f1054dac75367f80d35cc701d09e5bac07e758191cc86aeb42ab0d13fa34a25`, parser signature `9efbbd11-160`).
- **Held from active release**: NOT pinned in `website/master-mock-releases.json` or `deployment/master-mock-composites.json` until independent clinical review finishes.

## Ready-to-apply `website/practice-schedule.js` slots (ONLY after independent review & merge)

```js
// In website/practice-schedule.js groups (after merging reviewed releases):
// 'norcet-mains-practice': append 'mock-015' (after 'mock-014' once merged)
// 'cgl-2026-tier1': append 'cgl-2026-tier1-mock-15' (after 'mock-13' and 'mock-14' once merged)
```
