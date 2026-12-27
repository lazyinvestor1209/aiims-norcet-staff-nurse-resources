# NORCET Mains Mock 007 — release review

## Editorial decision

This is complete independent nursing-only original practice; it is not an official AIIMS examination paper or an authenticated previous-year paper. The release must pass exact-head CI and canonical production verification; no deployment is claimed here.

- 160 questions across 35 nursing curriculum scopes, 48 Easy, 80 Medium, 32 Difficult, no GK or aptitude. 640 individual option rationales in plain English and 160 authoritative clinical references.
- Official [AIIMS NORCET-11 Notice 103/2026 (24 July 2026), pages 10–11](https://aiimsnagpur.edu.in/upload/recruitment/Advertisement_Norcet_11_24072026.pdf) describes Stage I Prelims: 100 MCQs (80 nursing, 20 GK/aptitude) in 90 minutes; Stage II Mains: 160 nursing-only MCQs in 180 minutes, four sequential locked sections of 40 questions and 45 minutes each, +1 correct, −1/3 incorrect, zero unanswered. Our chapter practice banks use 120 questions; that is not the official full Mains size. Difficulty distribution is editorial, not official.
- All four sections have 12 Easy, 20 Medium and 8 Difficult questions with 10 correct keys each A, B, C and D. Consecutive questions have distinct chapter and source-reference URLs; no three identical answer keys in succession. Each section includes at least 24 distinct nursing chapter scopes. Correct option lengths: longest 57, shortest 60, including ties.
- Exact parser at main `93e1bd1f906bfd4945c9e5fe80874f12bcf29478`, quiz.js blob `2cd4b8deae5170691d93ac955397b2a87ad4382b`: 160 accepted, zero rejected, all stems/options/answer mappings compared to selected order, signature `e25b2e28-160`. Exact bank blob `20c9beff7ecd85757539e3ccbc0bd2a7ef3ad60c`; SHA-256 `996b8b6294609c56226a330b57f5ccfb5feb514f79b5da69f41fb666039d7863` independently re-read from the raw staged file and checked using Node and sha256sum.

## Research and question-level review

The primary answers are anchored in official clinical recommendations, government programme documents, public regulatory labels, professional society standards and primary clinical literature. Jurisdiction-specific guidelines and medicine labels are named in the stems; questions do not instruct nurses to prescribe independently. Coaching searches covered PW Nursing Wallah NORCET 11 Mains marathon, NPrep NORCET 11 Mains community-nursing recall, Adda247 Nursing Mains mock series, Utkarsh nursing mock leads, Vijay-series nursing MCQ leads, and Concept RN search terms (no directly verified Mains source returned for the latter). They inform general examination style only; exact question or timestamp verification was not performed and no coaching answers or links appear in the scoring bank or this review. No third-party reported recall is labelled as an authenticated previous-year question. All source links in the bank resolve to official or authoritative public clinical/academic material.

Candidate records are preserved in the independent non-scoring branch `dot/norcet-mains-series-007-candidates` at `82be014edc5757f97adfda47b7c92d4a46816969` under Evidence/Full-Mains/Mock007. All 160 original candidates, 54 replacement records across 41 distinct slots, and 12 calibrated records retain provenance. Original candidate slots are not displayed as question IDs. Semantic replacements address equivalent learning tasks rather than counting reworded questions. Difficult-item calibration strengthened plausible alternatives and explicit reasoning, including multi-step patient cost and prescribed parenteral nutrition dose verification, without changing the exam's nursing-only scope.

## Duplicate screening and concurrent coordination

- Exact raw board snapshot `b08501843d7a78482468c20ac291c4f068baa093`: 43,431 canonical parse rows, including active main banks, full Mains and non-scoring Evidence; normalized stem comparison, combined stem/keyed-answer TF-IDF word n-gram retrieval and manual nearest-objective review used throughout. 41 original candidate slots were replaced, with 54 replacement records including later discarded alternatives. Final selected stems are unique; no normalized exact matches found in the selected160 snapshot, and replacements/calibrated stems were individually rescreened. Related but different actions or facts were retained only after review. This is a practical screening method, not a claim of perfect semantic recall.
- Exact current main `93e1bd1f906bfd4945c9e5fe80874f12bcf29478` adds #629's 128 questions, independently parsed from aggregate head `6211721a1f9e7be2a721963c530650c9081f4cd4`: Neuro04 (120), B61/B62 (8). Exact Neo04 #633 head `7fe4d536c46cf19afadfa054e85579008bfb9afd` contributes 120 peer records. ECC05 provisional branch `5ba2478f386ef3fe0df1530e66a49553fb1d5322` adds 120 candidate records. Total 368 independently parsed peer original/selected rows examined using normalized and combined term similarity. One direct overlap, cumulative sepsis fluids 1 L requiring senior advice (M7 slot 2), was explicitly excluded/replaced in ECC05 selected work by its owner; the immutable non-scoring ECC archive retains the original for audit. M7 retains its distinct reserved objective, not a second scoring occurrence. ECC05 owner independently screened their selected candidates against M7 and confirmed no remaining direct matches. Neo04 owner confirmed no direct overlaps with the selected M7 neonatal scopes. B63 is held and not used or published; owner-scope coordination found no other pending direct match.
- No old scoring bank, release digest, learner attempt, stable path, question key or original source is replaced. Only the new bank and additive release metadata are staged; final release coordination should recheck concurrent changes.

## Scope

| Chapter | Questions |
|---|---:|
| Anatomy-and-Physiology | 3 |
| Biochemistry-and-Pathology | 3 |
| Cardiovascular-System | 6 |
| Child-Health-Nursing | 5 |
| Communicable-and-Tropical-Diseases | 3 |
| Community-Health-Nursing | 7 |
| Emergency-and-Critical-Care-Nursing | 6 |
| Endocrine-System | 4 |
| Eye-and-ENT-Nursing | 3 |
| Fluids-Electrolytes-and-Acid-Base | 4 |
| Gastrointestinal-System | 4 |
| Geriatric-Nursing | 5 |
| Gynecological-and-Reproductive-Nursing | 6 |
| Hematology-and-Blood-Disorders | 5 |
| Hepatobiliary-and-Pancreatic-System | 3 |
| Immunology-Allergy-and-Rheumatology | 4 |
| Infection-Control-and-Microbiology | 7 |
| Integumentary-System-and-Burns | 5 |
| Mental-Health-Nursing | 5 |
| Musculoskeletal-System | 3 |
| Neonatal-Nursing | 5 |
| Nervous-System | 2 |
| Neurological-System | 3 |
| Nursing-Foundations | 4 |
| Nursing-Management-and-Education | 9 |
| Nursing-Research-and-Statistics | 6 |
| Nutrition-and-Dietetics | 3 |
| Obstetric-and-Midwifery-Nursing | 7 |
| Oncology-and-Palliative-Care | 4 |
| Perioperative-Nursing | 3 |
| Pharmacology | 6 |
| Professional-Ethics-Law-and-Informatics | 5 |
| Psychology-and-Sociology | 4 |
| Renal-and-Urinary-System | 4 |
| Respiratory-System | 4 |

## Final ordering and audit trace

Candidate slots refer to the preserved original/replacement/calibration records; final numbers refer to actual scoring order.

| Final question | Candidate slot | Difficulty | Answer |
|---:|---:|---|---|
| 1 | 137 | Difficult | C |
| 2 | 157 | Easy | C |
| 3 | 28 | Difficult | A |
| 4 | 101 | Easy | C |
| 5 | 80 | Medium | A |
| 6 | 152 | Medium | A |
| 7 | 155 | Easy | D |
| 8 | 16 | Medium | A |
| 9 | 8 | Medium | D |
| 10 | 146 | Easy | B |
| 11 | 86 | Medium | C |
| 12 | 2 | Difficult | D |
| 13 | 153 | Difficult | D |
| 14 | 129 | Medium | B |
| 15 | 99 | Medium | C |
| 16 | 58 | Difficult | D |
| 17 | 114 | Medium | A |
| 18 | 135 | Easy | D |
| 19 | 83 | Difficult | B |
| 20 | 82 | Medium | A |
| 21 | 102 | Medium | D |
| 22 | 117 | Medium | B |
| 23 | 12 | Easy | C |
| 24 | 5 | Easy | C |
| 25 | 81 | Easy | A |
| 26 | 40 | Medium | B |
| 27 | 108 | Difficult | A |
| 28 | 111 | Easy | D |
| 29 | 34 | Easy | A |
| 30 | 52 | Difficult | C |
| 31 | 56 | Medium | A |
| 32 | 115 | Easy | B |
| 33 | 54 | Easy | B |
| 34 | 134 | Medium | C |
| 35 | 29 | Medium | D |
| 36 | 145 | Medium | B |
| 37 | 51 | Medium | D |
| 38 | 9 | Medium | C |
| 39 | 89 | Medium | B |
| 40 | 1 | Medium | B |
| 41 | 139 | Easy | D |
| 42 | 36 | Easy | D |
| 43 | 46 | Medium | C |
| 44 | 94 | Easy | B |
| 45 | 37 | Medium | D |
| 46 | 31 | Medium | C |
| 47 | 30 | Easy | A |
| 48 | 4 | Easy | B |
| 49 | 20 | Medium | B |
| 50 | 133 | Difficult | C |
| 51 | 38 | Medium | A |
| 52 | 104 | Medium | D |
| 53 | 53 | Medium | A |
| 54 | 19 | Easy | B |
| 55 | 15 | Easy | A |
| 56 | 39 | Difficult | D |
| 57 | 42 | Difficult | C |
| 58 | 121 | Easy | B |
| 59 | 44 | Easy | B |
| 60 | 47 | Difficult | D |
| 61 | 151 | Easy | B |
| 62 | 27 | Medium | C |
| 63 | 123 | Difficult | D |
| 64 | 127 | Easy | D |
| 65 | 77 | Difficult | A |
| 66 | 113 | Difficult | C |
| 67 | 6 | Difficult | A |
| 68 | 85 | Easy | C |
| 69 | 26 | Medium | C |
| 70 | 120 | Medium | A |
| 71 | 57 | Medium | C |
| 72 | 96 | Medium | B |
| 73 | 140 | Medium | A |
| 74 | 124 | Medium | D |
| 75 | 41 | Medium | B |
| 76 | 112 | Medium | B |
| 77 | 147 | Medium | A |
| 78 | 106 | Medium | D |
| 79 | 60 | Medium | C |
| 80 | 92 | Medium | A |
| 81 | 61 | Medium | D |
| 82 | 10 | Easy | B |
| 83 | 158 | Difficult | D |
| 84 | 143 | Difficult | D |
| 85 | 78 | Medium | B |
| 86 | 131 | Easy | D |
| 87 | 97 | Easy | C |
| 88 | 118 | Difficult | A |
| 89 | 69 | Difficult | D |
| 90 | 17 | Difficult | A |
| 91 | 159 | Medium | B |
| 92 | 87 | Easy | B |
| 93 | 125 | Easy | A |
| 94 | 18 | Medium | A |
| 95 | 144 | Easy | C |
| 96 | 88 | Difficult | B |
| 97 | 136 | Medium | C |
| 98 | 11 | Medium | A |
| 99 | 75 | Medium | B |
| 100 | 116 | Easy | B |
| 101 | 23 | Medium | D |
| 102 | 70 | Easy | B |
| 103 | 71 | Medium | C |
| 104 | 14 | Difficult | A |
| 105 | 91 | Easy | A |
| 106 | 130 | Medium | B |
| 107 | 3 | Medium | D |
| 108 | 84 | Medium | C |
| 109 | 21 | Medium | D |
| 110 | 67 | Medium | C |
| 111 | 93 | Difficult | A |
| 112 | 154 | Medium | C |
| 113 | 76 | Easy | C |
| 114 | 100 | Medium | B |
| 115 | 149 | Medium | D |
| 116 | 62 | Medium | D |
| 117 | 107 | Easy | A |
| 118 | 7 | Easy | C |
| 119 | 132 | Medium | A |
| 120 | 50 | Medium | C |
| 121 | 110 | Medium | C |
| 122 | 90 | Medium | A |
| 123 | 109 | Medium | D |
| 124 | 119 | Medium | D |
| 125 | 66 | Easy | C |
| 126 | 55 | Easy | B |
| 127 | 148 | Difficult | D |
| 128 | 103 | Difficult | A |
| 129 | 64 | Easy | D |
| 130 | 43 | Easy | B |
| 131 | 48 | Easy | C |
| 132 | 122 | Medium | C |
| 133 | 24 | Difficult | B |
| 134 | 59 | Easy | D |
| 135 | 49 | Medium | C |
| 136 | 156 | Medium | A |
| 137 | 33 | Medium | B |
| 138 | 32 | Difficult | C |
| 139 | 63 | Difficult | A |
| 140 | 79 | Easy | A |
| 141 | 13 | Medium | D |
| 142 | 95 | Medium | B |
| 143 | 138 | Medium | C |
| 144 | 68 | Medium | D |
| 145 | 65 | Medium | B |
| 146 | 22 | Easy | D |
| 147 | 142 | Medium | B |
| 148 | 141 | Easy | D |
| 149 | 98 | Difficult | D |
| 150 | 128 | Difficult | A |
| 151 | 25 | Easy | B |
| 152 | 160 | Medium | B |
| 153 | 74 | Medium | A |
| 154 | 150 | Medium | C |
| 155 | 72 | Difficult | C |
| 156 | 45 | Medium | A |
| 157 | 35 | Medium | A |
| 158 | 105 | Easy | C |
| 159 | 73 | Easy | A |
| 160 | 126 | Medium | B |
