# 48,000 unique MCQ milestone — chapter coverage and publication queue

**Latest learner direction — 26 December 2026:** The mission target is now 48,000 distinct, quality-validated, scoreable questions live on the Nursing Study Hub, replacing the previous 40,000 target. Count normalized distinct stems, not repeated slots, non-scoring evidence or unpublished drafts. Continue original mock and authenticated source-based past-paper practice, preserve stable IDs, prior results and genuine content, and exclude General Knowledge and Aptitude until nursing coverage is complete. In parallel, polish the whole responsive UI and simplify Library and Progress navigation; keep existing theory/concepts and useful videos and translate all learner-facing text into clear, simple English. Preserve mandatory source, originality, clinical, CI and production checks. The existing milestone filename remains unchanged for historical links.

Learner direction, 24 December 2026: retain existing content, learner history, features and stable routes. Prioritize 4–5 complete, chapter-only, original-exclusive mock tests per chapter and verified historical practice across NORCET, Himachal Pradesh Staff Nurse/HPRCA and all-India Staff Nurse/Nursing Officer recruitment. Each NEW mock must contain exactly 120 distinct scoreable questions, 48 Easy, 48 Medium and 24 Difficult. The 120 length and 40/40/20 allocation are the requested practice standard, not a claim about the official NORCET paper. Preserve existing higher coverage.

## Current learner priority — 25 December 2026

The 24 December coverage table below is a historical baseline, not today's inventory. The learner has now explicitly requested **7–8 full 120-question mocks per most important nursing subject** (840–960 questions per subject), with a high number of verified previous-year questions and enough topic practice MCQs. Prioritize the high-yield core subjects with the smallest combined coverage: Pharmacology, neurological nursing, emergency and critical care, child health, obstetric/midwifery, community health, infection prevention and other core medical-surgical and foundations subjects. Rank by curriculum/exam competency relevance and current unique scoreable coverage, not unsupported official weighting claims. Respect existing holds. Recover completed eligible draft items first. Do not upload General Knowledge and Aptitude before the nursing subjects are complete. Use simple plain English for all rationales and progressively convert existing Hinglish, preserving learner state and original drafts.

**Whole-bank duplicate requirement.** Every new question must be distinct across all chapter topics, mocks, previous-year practice, imported questions, and active or unpublished candidates. Compare NFKC-normalized stems, fuzzy wording, answer choices and the tested learning objective. A mere paraphrase, changed option order or cosmetic scenario change is not new credit. Retain archive originals, source provenance and previous attempt history. Resolve existing repeats in owner-coordinated batches using new genuinely distinct replacement objectives or a history-safe canonical presentation. Do not silently delete scored questions, alter existing attempts, or bypass clinical/semantic holds. Previous-year adaptations require the official paper and final key and must remain honestly labeled.

### Initial duplicate audit checkpoint (25 December 2026)

Pinned main `18e637fa84fba1d70c799a5bc8b06f8c0f48a586`, [build 51795200757](https://github.com/lazyinvestor1209/aiims-norcet-staff-nurse-resources/actions/runs/51795200757): 26,243 scoreable occurrences and 24,272 normalized distinct stems, a difference of **1,971 repeated normalized occurrences**. This is a machine count of surplus occurrences, not a count of independently adjudicated semantic duplicates. The 40K metric already excludes those repeats. Further semantic review is required across the board.

One exact current-main example was checked in three active files, with the same stem and correct concept despite shuffled options:

- `Chapters/Anatomy-and-Physiology/MCQs/13-Special-Senses-Eye-Ear-Taste-and-Smell-20-MCQs.md`, Q8
- `Chapters/Anatomy-and-Physiology/Mock-Tests/Anatomy-and-Physiology-Mock-02-120.md`, Q97 (explicit topic-bank link)
- `Chapters/Eye-and-ENT-Nursing/MCQs/Eye-Anatomy-and-Physiology-30-MCQs.md`, Q14

Keep these records untouched until a scoped review can retain historical quiz signatures. Subsequent duplicate audits should record paths, stable IDs, normalized matches, semantic decision, replacement or deduplication plan, and exact deployment evidence. Prioritize replacing repeated legacy mock slots with unique original objectives using history-safe versioning rather than counting existing repetitions as extra content.

## Checkpoint: successful live verification, 24 December 2026

Pinned starting main: `38ad8f2450a7ffbd71feb848bd2b8cddd17d9041`.

| Metric | Starting main build | Verified deployed build |
|---|---:|---:|
| Active detected question slots | 23,891 | 23,916 |
| Scoreable question occurrences | 23,125 | 23,150 |
| Distinct parser question keys | 22,311 | 22,336 |
| Topic MCQ slots | 20,669 | 20,693 |
| Mock slots | 2,610 | 2,610 |
| Historical/reported practice slots | 442 | 443 |
| Imported slots | 90 | 90 |
| Embedded slots | 80 | 80 |

Distinct parser keys are a conservative machine inventory proxy, not proof of semantic distinctness or historical authenticity. Count only published, scoreable, non-historical/non-draft records from the complete current build and independently screen new items for objective-level overlap. Do not count draft slots, repeated questions, old historical versions, or source-only notes toward the goal. Deployed source commit `df70147dbafdad31ce30123da307d1a0a4aa0389`, [build/deploy/published browser verification succeeded](https://github.com/lazyinvestor1209/aiims-norcet-staff-nurse-resources/actions/runs/51508805340). Exact published JSON readback: 23,916 slots, 23,150 scoreable occurrences and 22,336 distinct keys. Published ambient.css SHA-256 matched the candidate. The stronger NFKC lowercase punctuation-normalized stem screen on the exact candidate tree found 21,179 distinct stems (starting main 21,154), all 25 additions new under this screen. **18,821 additional distinct stems remain**; use this stricter target and semantic review, not option-order-sensitive key counts alone.

24 original questions from the preserved rheumatoid arthritis draft (IDs IMR-B03-001–024) and one independently worded, officially sourced Kerala PSC 2021 practice adaptation are published and scoreable. The draft bytes are not removed or overwritten. Remaining draft candidates require eligibility and cross-scope review. 240 chapter-local Eye & ENT draft slots stay excluded until their documented holds are resolved.

## Coverage plan

A full bank below means a single published mock record with exactly 120 detected slots and 120 scoreable items. This mechanical count does not independently certify the difficulty split, lack of semantic overlap or exam alignment of legacy tests. Short/partially scorable legacy banks stay available but are not counted as complete. Audit active claims and open draft PRs before assigning any chapter.

| Chapter | Topic slots | Historical/reported slots | All mock slots | Full 120 scoreable banks | Gap to four banks |
|---|---:|---:|---:|---:|---:|
| Fluids Electrolytes and Acid Base | 124 | 0 | 0 | 0 | 4 |
| Cardiovascular System | 146 | 0 | 290 | 0 | 4 |
| Geriatric Nursing | 203 | 0 | 0 | 0 | 4 |
| Professional Ethics Law and Informatics | 244 | 0 | 0 | 0 | 4 |
| Oncology and Palliative Care | 284 | 0 | 0 | 0 | 4 |
| Communicable and Tropical Diseases | 304 | 0 | 0 | 0 | 4 |
| Perioperative Nursing | 484 | 0 | 0 | 0 | 4 |
| Nursing Management and Education | 224 | 1 | 0 | 0 | 4 |
| Immunology Allergy and Rheumatology | 247 | 1 | 0 | 0 | 4 |
| Integumentary System and Burns | 304 | 1 | 0 | 0 | 4 |
| Child Health Nursing | 404 | 1 | 0 | 0 | 4 |
| Emergency and Critical Care Nursing | 404 | 1 | 0 | 0 | 4 |
| Musculoskeletal System | 482 | 1 | 0 | 0 | 4 |
| Biochemistry and Pathology | 544 | 1 | 0 | 0 | 4 |
| Neonatal Nursing | 576 | 1 | 0 | 0 | 4 |
| Nutrition and Dietetics | 956 | 1 | 0 | 0 | 4 |
| Hepatobiliary and Pancreatic System | 1,287 | 1 | 0 | 0 | 4 |
| Gastrointestinal System | 224 | 2 | 0 | 0 | 4 |
| Nursing Research and Statistics | 304 | 3 | 0 | 0 | 4 |
| Pharmacology | 264 | 4 | 0 | 0 | 4 |
| Community Health Nursing | 1,406 | 4 | 0 | 0 | 4 |
| Hematology and Blood Disorders | 608 | 8 | 0 | 0 | 4 |
| Mental Health Nursing | 184 | 11 | 0 | 0 | 4 |
| Gynecological and Reproductive Nursing | 623 | 11 | 0 | 0 | 4 |
| Obstetric and Midwifery Nursing | 920 | 30 | 0 | 0 | 4 |
| Renal and Urinary System | 1,382 | 32 | 0 | 0 | 4 |
| General Knowledge and Aptitude | 844 | 64 | 0 | 0 | 4 |
| Infection Control and Microbiology | 1,653 | 74 | 0 | 0 | 4 |
| Psychology and Sociology | 244 | 0 | 120 | 1 | 3 |
| Neurological System | 244 | 1 | 120 | 1 | 3 |
| Nervous System | 240 | 10 | 120 | 1 | 3 |
| Respiratory System | 334 | 14 | 500 | 1 | 3 |
| Endocrine System | 850 | 26 | 140 | 1 | 3 |
| Eye and ENT Nursing | 1,094 | 28 | 120 | 1 | 3 |
| Anatomy and Physiology | 604 | 40 | 600 | 5 | 0 |
| Nursing Foundations | 1,454 | 71 | 600 | 5 | 0 |

The minimum mechanical gap to four complete banks per chapter is **130 new or legitimately completed full banks**. If all were newly authored, this is 15,600 exclusive mock questions. Some held existing banks may be completed only after their clinical/semantic and history-safe gates. Eight chapters have no detected historical/reported slots. Prioritize those lacking both mocks and historical practice, while respecting the current owners and publication-ready drafts.

## Repeatable release procedure

1. Read both latest skills, AGENTS, exam and video research rules, audit learnings, issue 72, current main, open/draft PRs and active claim files. Reserve a disjoint scope. Continue already validated unfinished work before generating replacements.
2. Migrate eligible drafts with stable IDs and source evidence, keeping historical originals. Do not publish drafts with unresolved holds, known duplicates, weak provenance or incomplete explanations. Review all four options, source reliability and clinical safety.
3. Select one unclaimed chapter with the largest real mock and historical-practice deficit. Verify official NORCET and HP/state exam material, clearly label official, source-based adaptations or reported practice. Original mocks are original-exclusive and do not repackage topic/PYQ questions.
4. Search Nursing Wallah by PW, Utkarsh Nursing Classes, NPrep, Adda247 Nursing, Vijay Education and additional relevant providers. Attach verified direct topic/concept/MCQ video links to individual items, and explicitly label exact-item or timestamp evidence gaps. Never invent links or exam attribution.
5. Run actual script/parser tests, complete site source audit, browser integration and relevant question-level checks. Pin latest main and use non-force atomic ref updates only after validation. Preserve other scopes and all five existing automation jobs.
6. Verify the exact Pages deployment, browser and generated inventory for that commit, then synchronize the README from the successful production snapshot. Log exact distinct scoreable and slot counts, release only own scope, and continue until the verified unique goal and coverage requirements are met.

Next pending step: prepare the first original-exclusive Immunology 120-question mock, then continue the remaining eligible draft cycle and lowest unclaimed mock/PYQ coverage gaps. The 24 RA items and 1 source-based adaptation are already published; do not reauthor them.
