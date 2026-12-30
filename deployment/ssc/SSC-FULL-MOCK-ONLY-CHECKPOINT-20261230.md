# SSC full-length mock-only production checkpoint (30 December 2026)

**Target:** 100 original, independently reviewed, complete SSC mock tests. This is an editorial target, **not** a claim of 100 live papers. SSC CGL Tier I is the next content priority.

## Ownership and freeze
- This lane owns only SSC complete mock papers in `content/ssc/mocks/<profile-mock-id>/`, source-index append operations, and dedicated SSC mock-series release tooling. No new practice banks, chapter quizzes, standalone MCQs, or question migration.
- Do not modify the separate NORCET, RRB/railway or two-day live-contest agents, paths, PRs, scheduling, history or deployments. Do not count their papers in the SSC target.
- Existing SSC CHSL Mock 08 PR #969 and translation PR #958 remain isolated. Recheck open PRs and current `main` before selecting any new number, and never overwrite existing manifests or IDs.
- Freeze all existing attempted mock question wording, option order, keys, sections, durations and scoring. New content is append-only after independent reviewer sign-off.

## Required next release: CGL 2026 Tier I Mock 13
- Four complete **25-question** sections: reasoning, general awareness, quantitative aptitude and English comprehension. **100 questions / 200 marks / 60 minutes, four 15-minute sectional timers**, +2 correct, −0.5 incorrect, 0 skipped. Hindi is supported only for officially bilingual sections; English Comprehension stays English.
- Questions must be original SSC-style and **mock-exclusive**, with a unique objective, concept and problem construction. No superficial number substitutions, paraphrases, recycled stems, copied coaching questions or unverified PYQ labels.
- Independently check answer keys, all four distractor rationales, fact sources, arithmetic steps, difficulty calibration, option balance, and semantic overlap with every existing SSC mock and all pending approved candidates. The source audit catches exact normalized collisions; it does **not** replace independent semantic review.
- Follow the existing 40% easy / 40% medium / 20% difficult SSC authoring gate: per 25-question section, 10/10/5. This is an editorial calibration, **not** a verified official distribution.
- Author four mock-exclusive JSON section shards and one manifest using the existing schema. Append only corresponding digest references, counts, and manifest to `content/ssc/source-index.json`. Require `reviewed:true` only after independent sign-off on exact bytes.
- Run `node deployment/ssc/build-catalog.cjs`, `node deployment/ssc/build-catalog.test.cjs`, `node website/ssc-catalog.test.cjs`, and `node deployment/ssc/audit-full-mock-series.cjs`; verify exact-head existing CI. No extra unrelated automated tests.
- Only after passing review/CI, merge safely and verify live 100-question start, timers, result and attempted-history preservation. No draft can be represented as published.

## Canonical evidence
- Official 2026 SSC CGL notice §13.8, printed page 25: https://ssc.gov.in/api/attachment/uploads/masterData/NoticeBoards/Notice_of_adv_cgl_2026.pdf#page=25
- Existing complete SSC mock inventory at this checkpoint: 23 = 12 CGL + 7 CHSL + 3 MTS + 1 CPO. Existing indexed mock questions: 2,270. Recompute on latest `main` before reporting progress.
- The read-only `audit-full-mock-series.cjs` checks source digests, manifest completeness, CGL four-section exam profile and exact normalized uniqueness within already-reviewed SSC mocks. It does not generate or publish anything.
