# NORCET Mains Mock 004 — release review

## Editorial decision

Complete original nursing-only practice paper, not an official or recalled AIIMS paper. Release requires exact current-main CI and production verification; this review does not claim deployment.

- 160 independently authored questions; 48 Easy, 80 Medium, 32 Difficult; 640 option-specific plain-English rationales with clinical/programme references.
- Four locked 40-question sections, 45 minutes each, 180 minutes total, +1/-1/3/0 marking. Each section has 12 Easy, 20 Medium, 8 Difficult and exactly 10 keyed answers in each position. No general knowledge or aptitude.
- Correct letters A/B/C/D each 40; correct option is longest 44 times and shortest 48 times. No three consecutive identical keys or adjacent same chapter.
- Exact public parser readback: 160 accepted, 0 rejected; quiz signature `1cfd8ec-160`. SHA-256 `e80bbb81952c897f7db99e71d15aa66c791b403cc6fb98e29be73931afdd12c7`, Git blob `e2a1e2b590a0f022f93cc753aef3272a1ad3b4f0`.

## Source and exam-format review

AIIMS NORCET-11 Notice No. 103/2026, 24 July 2026, pp. 10–11 is the exam-format reference. Reviewed public coaching and candidate analysis for scope and application-level style, not item copying: [PW Mains analysis](https://www.pw.live/nursing/exams/aiims-norcet-11-mains-exam-analysis-2026), [Utkarsh series](https://utkarsh.com/test-series/details/norcet-11-mains-mock-test-series-23797), [NPrep recall-provenance discussion](https://nprep.in/blogs/aiims-norcet-previous-year-question-papers-pdf), [Adda247 candidate recalls](https://www.adda247.com/exams/nursing/aiims-norcet-11-question-paper-2026/). Vijay Education search was attempted; no verified Mains-specific direct video or timestamp claimed. These are style leads only; sources for clinical answers are cited in every question. Use the explicitly named jurisdiction or protocol where recommendations differ.

## Duplicate screening

Final board screen: 32,621 deduplicated normalized stem/answer rows, zero exact or internal exact matches, high-similarity nearest items manually reviewed. Includes previous full papers, chapter mocks, MCQs, PYQs and held drafts, concurrent finalized Heme and provisional Endocrine, latest cardiovascular delta (+120), national source batches, and parallel candidate coordination. One materially repeated self-management objective was replaced with independent mupirocin-resistance surveillance before final assembly; original remains unreleased evidence. Source candidate branch contains 34 authored checkpoints plus a final replacement at `5bc9b83289aa4515a85b4a17bb8a125491b6e241`. No assertion of perfect semantic recall; review specifically distinguishes clinically different populations/actions, timing and measurement objectives rather than counting paraphrases as new.

## Scope

| Chapter | Questions |
|---|---:|
| Anatomy-and-Physiology | 3 |
| Biochemistry-and-Pathology | 5 |
| Cardiovascular-System | 7 |
| Child-Health-Nursing | 9 |
| Communicable-and-Tropical-Diseases | 5 |
| Community-Health-Nursing | 8 |
| Emergency-and-Critical-Care-Nursing | 6 |
| Endocrine-System | 2 |
| Eye-and-ENT-Nursing | 4 |
| Fluids-Electrolytes-and-Acid-Base | 5 |
| Gastrointestinal-System | 3 |
| Geriatric-Nursing | 5 |
| Gynecological-and-Reproductive-Nursing | 6 |
| Hematology-and-Blood-Disorders | 4 |
| Hepatobiliary-and-Pancreatic-System | 4 |
| Immunology-Allergy-and-Rheumatology | 3 |
| Infection-Control-and-Microbiology | 5 |
| Integumentary-System-and-Burns | 4 |
| Mental-Health-Nursing | 3 |
| Musculoskeletal-System | 5 |
| Neonatal-Nursing | 4 |
| Nervous-System | 2 |
| Neurological-System | 5 |
| Nursing-Foundations | 6 |
| Nursing-Management-and-Education | 4 |
| Nursing-Research-and-Statistics | 3 |
| Nutrition-and-Dietetics | 4 |
| Obstetric-and-Midwifery-Nursing | 4 |
| Oncology-and-Palliative-Care | 6 |
| Perioperative-Nursing | 2 |
| Pharmacology | 6 |
| Professional-Ethics-Law-and-Informatics | 6 |
| Psychology-and-Sociology | 3 |
| Renal-and-Urinary-System | 5 |
| Respiratory-System | 4 |

## Release gate

Five paths only: this review, the 160-question paper, README, series plan, exact digest manifest. Existing released files and historical signatures are untouched. Production is pending; use the existing full Mains simulator and verify catalog, locked sections, timing, digest and metrics after guarded merge.
