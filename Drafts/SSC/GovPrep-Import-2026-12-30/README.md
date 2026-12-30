# GovPrep → JustMockAI SSC migration intake (30 December 2026)

Source: lazyinvestor1209/govprep main at 3cd991b04df6021261e8daeee5cd488f1e514ce2 (merged PR #76, 119 localized legacy IDs and 32 new bilingual-policy items). In addition, the exact open PR #62 head f73c8c6979c0326538dfbbfa8a8f59257792f7c2 contributes nine novel questions in three held chapter mocks. Twelve unpublished Paper 03 questions are kept distinctly held.

This is an append-only intake in Drafts/SSC, **not the live catalog**. The strict content/ssc composer rejects unindexed files and requires reviewed four-option explanations, stable taxonomy and full exam patterns. Do not add these shards directly to source-index.json. Preserve source IDs, A–D order, original scoreable text, original sources, verified Hindi strings/signatures, separate practice/fixed/draft membership, and source revision. No student data, account data, credentials, ranked seed answers or engine code imported. Zero authenticated permission-reviewed PYQs were present in the source catalog.

## Inventory

- 848 active practice questions.
- 940 distinct fixed-mock questions, 76 chapter tests, five mini tests, three 100-question full simulations; revision membership overlaps mini tests, so count by unique ID, not slots.
- Nine additional open-PR questions and twelve unpublished drafts, held separately.
- 1,809 distinct source IDs total. 660 source-signature-verified Hindi sidecars, 512 language-locked items, 637 non-language items without verified Hindi (including held items).
- Compared against 2,210 active destination records plus 200 pending PR #950 records: zero exact stem+unordered-option collisions, six same-stem/different-option flags and one normalized-option-identity flag. Semantic duplication and academic, per-option rationale, source, localization and taxonomy reviews remain required. Exact match absence is not proof of semantic uniqueness.
- Source record objects are preserved in `question`; `hindi` stores the verified sidecar if one exists. `manifest.json` records every shard SHA-256/count and exact test membership. No live counts changed.

## Release sequence and 100+ full mock goal

1. Independently review and map the three existing full simulations first. Verify each key, all four plain-English option explanations and primary references; retain the original question ID in provenance while using a collision-free destination ID. Do not duplicate practice questions into mock-exclusive banks or count mini/chapter drills as full mocks. Keep immutable existing JustMockAI questions, ID/order, attempt history, scoring, UI, automations and concurrent PRs.
2. Integrate eligible complete full mocks in the official profile and section order, with reviewed Hindi sidecars for non-language sections. Verify CI, exact generated catalog and deployment before counting any paper. Continue with the chapter/mock and practice imports in bounded reviewed batches. Original goal is 100 validated complete official-pattern mocks (stretch 150), not 100 draft files.
3. Bilingual feature: implement an exam/stage-specific allowlist, not a site-wide language toggle. Display a simple language dropdown before starting a test only where the official notice permits Hindi and the selected test's non-English questions have complete verified translations. English Language/Comprehension must remain English-only; English/Hindi selections must not change question IDs, options/keys, scoring, section timing, attempts, history or deadline. No automatic or invented translations; no silent mixed untranslated practice. All other sections and exams remain English-only until verified. For optional-language sections such as GD, distinguish the official subject choice from display language. Before release, test actual dropdown/start, language persistence/resume, untranslated test restriction and correct score; do not affect Nursing.

## Official language eligibility sources

- SSC CGL 2026 Tier I, notice §13.8.1, p25: https://ssc.gov.in/api/attachment/uploads/masterData/NoticeBoards/Notice_of_adv_cgl_2026.pdf#page=25 — non-English sections permit English/Hindi; English Comprehension is locked.
- SSC CPO 2026, notice §12.2 p16: https://ssc.gov.in/api/attachment/uploads/masterData/NoticeBoards/Notice_of_adv_CAPF_2026.pdf#page=16 — Parts I–III permit English/Hindi; English Comprehension is locked.
- SSC MTS 2025, notice §14.5.4 p20: https://ssc.gov.in/api/attachment/uploads/masterData/NoticeBoards/Notice_of_adv_mts_2025.pdf#page=20 — Session I and GA of Session II support English/Hindi and official regional options; English Language section locked. Do not advertise unsupported regional languages.
- CHSL 2026: official Southern Region notice listed at https://sscsr.gov.in/ (8 Sep 2026); §13.8.1 on p17 in public copies permits Hindi in Parts II–IV, English Language locked. Re-verify authoritative notice text before activating the profile.
- Any newly supported exam or year/stage needs its own direct official language evidence and verified content. No blanket enabling Hindi on every exam.

No live integration or dropdown is claimed by this intake. The next step is reviewed conversion and runtime support, followed by CI and production verification.
