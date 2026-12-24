# Mock 01 — seven original replacement candidates

Original candidate IDs remain preserved in Parts 01–05. R1 identities replace specific same-objective or shallow-overlap candidates in final scoreable selection only. Draft, no separate credit.

### Q107. A coding field has a required binding to a defined FHIR R4 value set. The implementer proposes adding an unrelated local code that is not in that set. What is the correct interpretation of the required binding?

**Question ID:** ETH-M01-107-R1 | **Difficulty:** Medium | **Topic:** FHIR terminology | **Priority:** Important (editorial)

- **A.** The value set controls only screen colour
- **B.** Any local code is automatically permitted without review
- **C.** The coded value must conform to the specified value-set binding
- **D.** The binding is irrelevant whenever the display text looks familiar

<details><summary>Answer aur explanation</summary>

**Correct: C. The coded value must conform to the specified value-set binding**

- **A.** Galat: Value set allowed coded concepts describe karta hai, UI colour nahi.
- **B.** Galat: Unrelated local code automatically permitted nahi.
- **C.** Sahi: Required binding mein specified value set membership required hai, datatype-specific binding rules apply hote hain.
- **D.** Galat: Familiar text required terminology compliance prove nahi karta.

**Exam clue / memory trick:** Required binding is not optional terminology guidance.

**Clinical or academic reference:** [Direct source](https://hl7.org/fhir/R4/terminologies.html) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q108. An approved clinical portal suddenly presents a certificate warning indicating that the server identity cannot be validated. Before entering patient information, what should the nurse do?

**Question ID:** ETH-M01-108-R1 | **Difficulty:** Medium | **Topic:** Digital security | **Priority:** Important (editorial)

- **A.** Stop and contact authorized IT support to verify the portal and restore a trusted connection
- **B.** Share portal credentials with unrelated users to see if they have the same warning
- **C.** Enter patient data first and investigate later
- **D.** Ignore the warning because the site looks familiar

<details><summary>Answer aur explanation</summary>

**Correct: A. Stop and contact authorized IT support to verify the portal and restore a trusted connection**

- **A.** Sahi: Certificate warning server identity or trusted connection concern signal kar sakti hai. Patient data entry se pehle authorized investigation needed hai.
- **B.** Galat: Credential sharing unnecessary access risk badhata hai.
- **C.** Galat: Data submit karna unresolved security risk expose kar sakta hai.
- **D.** Galat: Familiar appearance server identity verify nahi karti.

**Exam clue / memory trick:** Verify unexpected trust warnings before transmitting sensitive data.

**Clinical or academic reference:** [Direct source](https://csrc.nist.gov/glossary/term/certificate) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q015. Assuming enacted DPDP section 9(2) applies, an optional children’s health application proposes a personal-data processing feature that is likely to harm children's well-being. What does that provision require?

**Question ID:** ETH-M01-015-R1 | **Difficulty:** Medium | **Topic:** Data protection law | **Priority:** Important (editorial)

- **A.** Treat children's well-being as irrelevant to data processing
- **B.** Proceed if a marketing team prefers the feature
- **C.** Proceed whenever the feature increases engagement
- **D.** Do not undertake processing likely to cause such detrimental effects

<details><summary>Answer aur explanation</summary>

**Correct: D. Do not undertake processing likely to cause such detrimental effects**

- **A.** Galat: Child well-being is provision ka central consideration hai.
- **B.** Galat: Marketing preference statutory protection replace nahi kar sakti.
- **C.** Galat: Engagement business metric harm concern override nahi karta.
- **D.** Sahi: Section 9(2) child well-being ko detrimental effect cause karne wali processing undertake karne se rokti hai. Specific commencement and scope apply karna important hai.

**Exam clue / memory trick:** Child data protection extends to likely harm.

**Clinical or academic reference:** [Direct source](https://www.indiacode.nic.in/bitstream/123456789/22037/1/a2023-22.pdf) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q106. A legacy health file records a person's historical procedure date only as March 2024. When exchanging the information in a compatible FHIR R4 date-type field, which representation preserves the known precision without inventing the day?

**Question ID:** ETH-M01-106-R1 | **Difficulty:** Medium | **Topic:** FHIR data precision | **Priority:** Important (editorial)

- **A.** 2024-01-01, treated as confirmed
- **B.** 2024-03-01, treated as confirmed
- **C.** 2024-03
- **D.** 2024-03-31, treated as confirmed

<details><summary>Answer aur explanation</summary>

**Correct: C. 2024-03**

- **A.** Galat: January date stated month se bhi different hai.
- **B.** Galat: First day assume karna original precision change karta hai.
- **C.** Sahi: FHIR R4 date datatype partial year-month precision allow karta hai. 2024-03 known information preserve karta hai without inventing exact date.
- **D.** Galat: Last day equally unsupported assumption hai.

**Exam clue / memory trick:** Preserve the precision actually recorded.

**Clinical or academic reference:** [Direct source](https://hl7.org/fhir/R4/datatypes.html) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q022. Assuming enacted DPDP section 7(g) applies, a health authority needs certain personal information specifically to provide medical services during a confirmed disease outbreak. Which interpretation of the stated legitimate-use provision is most defensible?

**Question ID:** ETH-M01-022-R1 | **Difficulty:** Difficult | **Topic:** Data protection law | **Priority:** Important (editorial)

- **A.** All personal information may be publicly released for any purpose during an outbreak
- **B.** Necessary processing for outbreak-related health services is a specified purpose, not unlimited permission for unrelated use
- **C.** No outbreak-related processing is mentioned in section 7
- **D.** The provision authorizes permanent marketing lists based on outbreak attendance

<details><summary>Answer aur explanation</summary>

**Correct: B. Necessary processing for outbreak-related health services is a specified purpose, not unlimited permission for unrelated use**

- **A.** Galat: Public release for every purpose provision se infer nahi ki ja sakti.
- **B.** Sahi: Section 7(g) outbreak or public health threat mein treatment or health services provide karne ke measures ko specified legitimate use mein include karta hai. Unrelated secondary uses automatically authorize nahi hote.
- **C.** Galat: Outbreak response explicitly provision mein addressed hai.
- **D.** Galat: Marketing database outbreak health service purpose se unrelated hai.

**Exam clue / memory trick:** Distinguish legitimate health-service purpose from unrestricted secondary use.

**Clinical or academic reference:** [Direct source](https://www.indiacode.nic.in/bitstream/123456789/22037/1/a2023-22.pdf) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q115. An authorized system records the same clinical event as 2026-12-24T14:00:00Z and another system records it as 2026-12-24T19:30:00+05:30. What should the informatics reviewer conclude?

**Question ID:** ETH-M01-115-R1 | **Difficulty:** Difficult | **Topic:** Clinical timestamp integrity | **Priority:** Important (editorial)

- **A.** The first event necessarily occurred the previous day
- **B.** The second event necessarily occurred five and a half hours later
- **C.** They represent the same instant when the stated offsets are interpreted correctly
- **D.** The two records are incomparable solely because one uses a Z suffix

<details><summary>Answer aur explanation</summary>

**Correct: C. They represent the same instant when the stated offsets are interpreted correctly**

- **A.** Galat: Offset conversion date ko previous day nahi le jata in this example.
- **B.** Galat: Local clock difference ko absolute time difference samajhna incorrect hai.
- **C.** Sahi: Z UTC time hai. 19:30 at +05:30 means UTC 14:00 on the same date. Therefore both same instant denote karte hain, clinical record identity and event linkage separately verify honi chahiye.
- **D.** Galat: Z UTC indicate karta hai, therefore offset normalization se comparison possible hai.

**Exam clue / memory trick:** Normalize time zone before interpreting event order.

**Clinical or academic reference:** [Direct source](https://hl7.org/fhir/R4/datatypes.html) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q001. Which term describes an information-system weakness that a threat source could exploit, even when no harmful event has yet occurred?

**Question ID:** ETH-M01-001-R1 | **Difficulty:** Easy | **Topic:** Cybersecurity | **Priority:** Important (editorial)

- **A.** Data visualization
- **B.** Clinical outcome
- **C.** Vulnerability
- **D.** Software user role

<details><summary>Answer aur explanation</summary>

**Correct: C. Vulnerability**

- **A.** Galat: Visualization data ko visual form mein present karti hai.
- **B.** Galat: Clinical outcome patient care result hai, system weakness ka term nahi.
- **C.** Sahi: Vulnerability system ya controls ki weakness hai jise threat exploit kar sakta hai. Exploitation already hua ho, yeh zaroori nahi.
- **D.** Galat: User role responsibilities and access define karta hai.

**Exam clue / memory trick:** Vulnerability is a weakness, not proof of an incident.

**Clinical or academic reference:** [Direct source](https://csrc.nist.gov/glossary/term/vulnerability) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>
