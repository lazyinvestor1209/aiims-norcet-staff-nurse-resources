# NORCET Mains Mock 005 — release review

## Editorial decision

Complete original nursing-only practice paper, not an official or recalled AIIMS paper. Release requires exact current-main CI and production verification; this review does not claim deployment.

- 160 independently authored questions; 48 Easy, 80 Medium, 32 Difficult; 640 individual plain-English option explanations and clinical/programme references.
- Four locked 40-question sections, 45 minutes each, 180 minutes total; +1 correct, −1/3 incorrect, zero unanswered. Each section has 12 Easy, 20 Medium, 8 Difficult and 10 keyed answers in each position. No general knowledge/aptitude.
- Correct letters A/B/C/D each 40; correct answer is longest 42 times and shortest 54 times (including ties). No three consecutive identical keys; no adjacent same chapter. Clinical distractors and rationale wording were calibrated after authorship.
- Tested with the deployed quiz parser: 160 accepted, 0 rejected; exact bank signature `6ec776c0-160`. SHA-256 `b906a49c094552f948c327ddd48fb62cbe882655695a09b437fc5c2f0e9b0032`, Git blob `e133fb6118e6c8406256cedac495a7c13ab27ea9`.

## Source and exam-format review

AIIMS NORCET-11 Notice No. 103/2026 dated 24 July 2026, pp. 10–11, is the exam-format source. Reviewed coaching and candidate evidence for style and broad coverage, not copying: [PW Mains analysis](https://www.pw.live/nursing/exams/aiims-norcet-11-mains-exam-analysis-2026), [Utkarsh test series](https://utkarsh.com/test-series/details/norcet-11-mains-mock-test-series-23797), [NPrep provenance discussion](https://nprep.in/blogs/aiims-norcet-previous-year-question-papers-pdf), [Adda247 memory-based paper](https://www.adda247.com/exams/nursing/aiims-norcet-11-question-paper-2026/), and [Careers360 Mains analysis](https://medicine.careers360.com/articles/norcet-11-stage-2-exam-analysis-2026). Vijay Education search located entrance-preparation content but not verified Mains-specific direct video coverage. No exact-question video playback or timestamp claimed. All clinical, medication label and programme endpoints are independently referenced; follow the explicitly named jurisdiction where recommendations differ.

## Duplicate screening

Final corpus comparison against main `31ce961292f2d8161b303d1a78bf5169e64765f9` and parallel candidate scopes: 33,020 distinct normalized stems across active question banks, previous full Mains papers, held drafts and pending agents; zero exact stem matches and zero internal exact matches. Combined word/character similarity nearest items reviewed for materially repeated learning objectives; numerous candidate duplicates identified and replaced, including eight previously unscreened exact objectives in the updated board, distinct clinical action/measurement variants retained only where justified. The final direct comparison against Child04's 80 provisional candidates found no equivalent learning objective (maximum combined cosine 0.232, unrelated adult COPD vs pediatric asthma). Root Oncology03 and Skin03 candidates also screened directly. No claim of perfect semantic recall.

## Scope

| Chapter | Questions |
|---|---:|
| Anatomy-and-Physiology | 6 |
| Biochemistry-and-Pathology | 3 |
| Cardiovascular-System | 10 |
| Child-Health-Nursing | 6 |
| Communicable-and-Tropical-Diseases | 1 |
| Community-Health-Nursing | 8 |
| Emergency-and-Critical-Care-Nursing | 4 |
| Endocrine-System | 2 |
| Eye-and-ENT-Nursing | 7 |
| Fluids-Electrolytes-and-Acid-Base | 4 |
| Gastrointestinal-System | 5 |
| Geriatric-Nursing | 5 |
| Gynecological-and-Reproductive-Nursing | 3 |
| Hematology-and-Blood-Disorders | 2 |
| Hepatobiliary-and-Pancreatic-System | 1 |
| Immunology-Allergy-and-Rheumatology | 6 |
| Infection-Control-and-Microbiology | 1 |
| Integumentary-System-and-Burns | 3 |
| Mental-Health-Nursing | 7 |
| Musculoskeletal-System | 3 |
| Neonatal-Nursing | 5 |
| Nervous-System | 3 |
| Neurological-System | 3 |
| Nursing-Foundations | 3 |
| Nursing-Management-and-Education | 5 |
| Nursing-Research-and-Statistics | 7 |
| Nutrition-and-Dietetics | 3 |
| Obstetric-and-Midwifery-Nursing | 10 |
| Oncology-and-Palliative-Care | 2 |
| Perioperative-Nursing | 2 |
| Pharmacology | 7 |
| Professional-Ethics-Law-and-Informatics | 4 |
| Psychology-and-Sociology | 2 |
| Renal-and-Urinary-System | 8 |
| Respiratory-System | 9 |

## Release gate

Five paths only: review, scoreable paper, README, series plan, and exact release-digest manifest. Existing released files and historical signatures remain untouched. Production pending; existing simulator must pass catalog, locked-section timing, score/history and publication verification before release is reported.
