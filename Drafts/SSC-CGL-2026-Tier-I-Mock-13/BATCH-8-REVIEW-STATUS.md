# SSC CGL Mock 13 — Batch 8 scope and release hold

Status: **DRAFT — NOT PUBLISHED / NOT MERGEABLE FOR RELEASE**.

- Reconciled exact PR head with `main` `ff3608e50ef6` through a two-parent merge. Preserved upstream Nursing, SEO, mock UI and test changes; no force push, no public catalog changes.
- Failing CI root cause in previous `c479e345` package run: `deployment/cloudflare/public_study_smoke.py` asserted the returning-learner page fetched no `study-home-metrics.json`. Older branch fixture disagreed with now-updated home metrics bootstrap in newer main. Latest main's test checks the progressive lightweight metrics + full inventory fallback. Do not weaken or delete the guard; re-run exact-head CI on the reconciled branch and require passing outcome.
- Screened 17 pending GovPrep practice shards (**848 items**) and two held groups (**21 items**), in addition to the previously screened 940 fixed-mock items. Lexical high-similarity pairs reviewed. Replaced 11 candidate questions with material changes to mechanism/content (IDs in QA register): paired simple interest, modulo system, varied compound rates, commission slabs, partly-filled leaky tank, two-turn heading, perfect cube classification, transient antonym, entrepreneur spelling, Indus Great Bath, and acid-litmus response. Semantic uniqueness not certified across all sources; screening finds obvious overlaps only.
- All 100 questions remain `reviewed:false`. Some answers and wrong-option explanations were newly authored and require fresh independent review. Question IDs and student history untouched. General Awareness replacement g08/g12 requires fresh independent official source review.
- Difficulty remains **uncertified**. Previous easy/medium/difficult triage was not a measured whole-mock L1–L6 review, and cannot claim SSC actual exam challenge. No artificial distribution enforced. Continue with scenario/case complexity, topic weights and realistic timing review.
- Bilingual policy: English-only English Comprehension; unverified Hindi translations for other sections must not be enabled. No fabricated translations.

Release blockers: all-100 answer/rationale verification, specific GA sources, full semantic checks, verified Hindi if activated, certified L1–L6 whole-mock review, latest branch CI, safe live catalog build and production verification. Preserve all other agents and PRs.
