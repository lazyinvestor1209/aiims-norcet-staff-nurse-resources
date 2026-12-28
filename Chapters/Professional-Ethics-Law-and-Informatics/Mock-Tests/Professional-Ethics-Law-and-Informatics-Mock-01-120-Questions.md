# Professional Ethics, Law and Informatics — Mock 01 (120 questions)

**Original chapter-exclusive practice. Not an official previous-year paper.** 120 questions: 48 Easy, 48 Medium and 24 Difficult (40% / 40% / 20%). Suggested time: 135 minutes with six blocks of 20. Correct +1, incorrect −1/3, skipped 0. Learner-requested NORCET/staff-nurse-style practice, not the official examination length or measured exam weights.

[Chapter index](../README.md) · [Mock plan](Professional-Ethics-Law-and-Informatics-Mock-Test-Plan.md) · [Evidence and release record](../Previous-Year-Questions/Ethics-Informatics-Mock-01-Evidence-and-Release-Register.md)

All items are independently written, with direct source support. Questions that cite enacted statutes or the 2021 National Council charter ask about those specified texts, not a claim that each provision is operative in every jurisdiction. FHIR questions use R4 as specified. Exact question-solving videos remain pending; no independent clinical certification claimed.

## Practice block 1 (20 questions)

### Q001. An authorized analyst prepares a dataset without patient names. Three fields together uniquely describe one individual in a known external reference population. What is the strongest next step before sharing the dataset beyond the organization?

**Question ID:** ETH-M01-070 | **Difficulty:** Difficult | **Topic:** Data privacy release review | **Priority:** Important (editorial)

- **A.** Encrypt the file while giving everyone the decryption key and assume disclosure risk is resolved
- **B.** Treat unique attribute combinations as automatically safe because identifiers were deleted
- **C.** Publish the dataset and evaluate linkage only after disclosure
- **D.** Assess linkage risk with the planned audience and release environment, then modify or restrict access if needed

<details><summary>Answer and explanation</summary>

**Correct: D. Assess linkage risk with the planned audience and release environment, then modify or restrict access if needed**

- **A.** Incorrect: Encryption may protect data during storage or transmission, but disclosure risk remains when everyone receiving the data can decrypt it.
- **B.** Incorrect: Removing direct identifiers does not eliminate the possibility of linkage through indirect attributes.
- **C.** Incorrect: Reviewing only after release may be too late to prevent harm.
- **D.** Correct: Unique combinations of attributes linked to external reference data can indicate re-identification risk. Assess the audience, access arrangements and context before release.

**Exam clue / memory trick:** Privacy assessment must consider linkability and audience.

**Clinical or academic reference:** [Direct source](https://csrc.nist.gov/pubs/sp/800/188/final) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q002. A patient-facing electronic form contains unlabeled input boxes. Users of assistive technology cannot determine what to enter. Which correction is appropriate?

**Question ID:** ETH-M01-110 | **Difficulty:** Medium | **Topic:** Accessible digital systems | **Priority:** Important (editorial)

- **A.** Hide all inputs from assistive technologies
- **B.** Depend solely on the shape of each box
- **C.** Give each control an associated clear and programmatically available label
- **D.** Make every field contain identical placeholder instructions

<details><summary>Answer and explanation</summary>

**Correct: C. Give each control an associated clear and programmatically available label**

- **A.** Incorrect: Hiding controls from assistive technology makes the form inaccessible.
- **B.** Incorrect: Shape alone does not reliably communicate what information is required.
- **C.** Correct: An associated label helps communicate the field's purpose to people using assistive technology and to visual users.
- **D.** Incorrect: Identical placeholders do not identify each field's individual purpose.

**Exam clue / memory trick:** Every input needs an understandable accessible label.

**Clinical or academic reference:** [Direct source](https://www.w3.org/WAI/test-evaluate/preliminary/) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q003. A public aggregate report has a single person in a very specific age-and-location category, combined with a sensitive diagnosis. Which editorial response most directly reduces disclosure risk before publication?

**Question ID:** ETH-M01-062 | **Difficulty:** Medium | **Topic:** Data privacy | **Priority:** Important (editorial)

- **A.** Change table font while leaving all counts visible
- **B.** Review small-cell disclosure risk and apply suitable suppression or aggregation
- **C.** Publish each exact category because names were removed
- **D.** Add personal identifiers for transparency

<details><summary>Answer and explanation</summary>

**Correct: B. Review small-cell disclosure risk and apply suitable suppression or aggregation**

- **A.** Incorrect: Changing a font does not alter disclosure of the underlying data.
- **B.** Correct: A rare combination of categories may identify a person. Appropriate suppression or broader aggregation, following an approved disclosure review, can reduce that risk.
- **C.** Incorrect: Removing names does not eliminate linkage risks associated with rare attributes.
- **D.** Incorrect: Adding personal identifiers may increase privacy harm.

**Exam clue / memory trick:** Small cells can reveal identities even without names.

**Clinical or academic reference:** [Direct source](https://csrc.nist.gov/pubs/sp/800/188/final) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q004. Which ethical framework primarily emphasizes duties and obligations rather than selecting an action purely by its anticipated outcome?

**Question ID:** ETH-M01-078 | **Difficulty:** Easy | **Topic:** Ethical reasoning | **Priority:** Important (editorial)

- **A.** Database normalization
- **B.** Statistical inference
- **C.** Economic depreciation
- **D.** Deontology

<details><summary>Answer and explanation</summary>

**Correct: D. Deontology**

- **A.** Incorrect: Normalization concerns improving database structure.
- **B.** Incorrect: Statistical inference uses data to assess conclusions about a population.
- **C.** Incorrect: Depreciation concerns changes in asset value in accounting.
- **D.** Correct: Deontology places duties, rules and obligations at the center of ethical evaluation.

**Exam clue / memory trick:** Duty-centered reasoning = deontology.

**Clinical or academic reference:** [Direct source](https://openstax.org/books/fundamentals-nursing/pages/16-2-ethics-in-nursing-practice) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q005. After a nurse identifies a safety problem involving a ward policy rather than an individual mistake, which action best reflects professional advocacy?

**Question ID:** ETH-M01-014 | **Difficulty:** Medium | **Topic:** Ethical accountability | **Priority:** Important (editorial)

- **A.** Raise the concern through appropriate safety and governance channels with factual evidence
- **B.** Share identifiable patient details publicly to force attention
- **C.** Ignore it because individual staff followed the policy
- **D.** Change policy privately without authorization or documentation

<details><summary>Answer and explanation</summary>

**Correct: A. Raise the concern through appropriate safety and governance channels with factual evidence**

- **A.** Correct: Unsafe policies can cause harm even when individuals follow them. Evidence-based escalation supports authorized action to correct the problem.
- **B.** Incorrect: Publicly disclosing identifiable patient details may breach confidentiality.
- **C.** Incorrect: Following a policy does not automatically establish its safety.
- **D.** Incorrect: Private undocumented changes may produce inconsistent practice.

**Exam clue / memory trick:** An unsafe policy is also a system-level reason to speak up.

**Clinical or academic reference:** [Direct source](https://www.icn.ch/sites/default/files/2024-12/ICN_Code-of-Ethics_EN_Web.pdf) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q006. A competent patient consents to use of their genetic result for a defined care purpose but explicitly declines unrelated optional training use. No legal exception applies. Which action best respects the stated scope?

**Question ID:** ETH-M01-021 | **Difficulty:** Difficult | **Topic:** Ethical use of patient information | **Priority:** Important (editorial)

- **A.** Treat care consent as permission for every secondary purpose
- **B.** Ignore the patient's stated limit because the sample has already been tested
- **C.** Share the identifiable result with the entire training class if it is interesting
- **D.** Restrict routine use to the authorized care purpose and do not use it for the optional training

<details><summary>Answer and explanation</summary>

**Correct: D. Restrict routine use to the authorized care purpose and do not use it for the optional training**

- **A.** Incorrect: Consent for a particular care purpose does not authorize unlimited secondary use.
- **B.** Incorrect: Completing a test does not automatically remove the patient's stated limits on information use.
- **C.** Incorrect: Sharing identifiable information beyond authorized purposes violates privacy and consent boundaries.
- **D.** Correct: Care permission is limited to the specific purpose. Genetic results are sensitive, and permission for optional training must not be inferred.

**Exam clue / memory trick:** Identify the purpose and scope of consent.

**Clinical or academic reference:** [Direct source](https://www.icn.ch/sites/default/files/2024-12/ICN_Code-of-Ethics_EN_Web.pdf) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q007. An AI-supported healthcare program evaluates whether people across different social and geographic groups can access its benefits. Which WHO ethical principle is most directly addressed?

**Question ID:** ETH-M01-058 | **Difficulty:** Easy | **Topic:** AI ethics | **Priority:** Important (editorial)

- **A.** Unrestricted secondary data use
- **B.** Inclusiveness and equity
- **C.** Elimination of professional judgement
- **D.** Exclusive access for one group

<details><summary>Answer and explanation</summary>

**Correct: B. Inclusiveness and equity**

- **A.** Incorrect: Secondary use of data requires consideration of consent and applicable legal context.
- **B.** Correct: Inclusiveness and equity focus on avoiding unfair barriers to access and to the benefits of AI.
- **C.** Incorrect: Removing professional judgment is not a measure of equity.
- **D.** Incorrect: Restricting access to one group may increase inequity.

**Exam clue / memory trick:** Ask whether benefits are distributed fairly.

**Clinical or academic reference:** [Direct source](https://www.who.int/news/item/28-06-2021-who-issues-first-global-report-on-ai-in-health-and-six-guiding-principles-for-its-design-and-use/) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q008. A patient seeks a second clinical opinion at another hospital. Which service best supports the WHO patient safety right concerning continuity of information?

**Question ID:** ETH-M01-004 | **Difficulty:** Easy | **Topic:** Patient rights | **Priority:** Important (editorial)

- **A.** Send only an unsigned appointment reminder
- **B.** Refuse all transfers to discourage second opinions
- **C.** Require the patient to reproduce every investigation from memory
- **D.** Facilitate authorized transfer of usable medical records

<details><summary>Answer and explanation</summary>

**Correct: D. Facilitate authorized transfer of usable medical records**

- **A.** Incorrect: An appointment reminder does not contain the clinical findings needed for a second opinion.
- **B.** Incorrect: Denying records to discourage second opinions undermines patient rights.
- **C.** Incorrect: Memory cannot reliably reconstruct a complete medical history.
- **D.** Correct: Authorized record transfer provides the next care team with accurate information and may reduce unnecessary repeated work.

**Exam clue / memory trick:** Access to usable records supports a second opinion.

**Clinical or academic reference:** [Direct source](https://www.who.int/publications/i/item/9789240093249) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q009. A patient asks which health professional will perform an upcoming procedure and what relevant qualifications that person has. What is the most appropriate response?

**Question ID:** ETH-M01-013 | **Difficulty:** Medium | **Topic:** Patient safety rights | **Priority:** Important (editorial)

- **A.** Provide or facilitate accurate information about the care team and relevant credentials
- **B.** Offer an unrelated staff attendance record
- **C.** Give a guarantee about the clinical outcome instead
- **D.** Say that patients may not ask about professional qualifications

<details><summary>Answer and explanation</summary>

**Correct: A. Provide or facilitate accurate information about the care team and relevant credentials**

- **A.** Correct: Relevant information about the care team and their credentials supports informed, safe patient participation.
- **B.** Incorrect: An attendance record does not establish professional qualifications.
- **C.** Incorrect: Guaranteeing an outcome does not answer the question about qualifications and may mislead the patient.
- **D.** Incorrect: Patients are entitled to relevant information about who provides their care.

**Exam clue / memory trick:** Be transparent about care-team identity and competence.

**Clinical or academic reference:** [Direct source](https://www.who.int/publications/i/item/9789240093249) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q010. A district reviews 60 submitted facility reports. The forms contain entries for a required indicator in 54 reports, including some valid zeros. What is the indicator field completeness among submitted reports?

**Question ID:** ETH-M01-116 | **Difficulty:** Difficult | **Topic:** Health information quality | **Priority:** Important (editorial)

- **A.** 90%, counting valid zero as a completed entry
- **B.** 100%, because all 60 reports were submitted
- **C.** Only the percentage of nonzero entries, irrespective of whether zero is valid
- **D.** 0%, because at least one required field is missing

<details><summary>Answer and explanation</summary>

**Correct: A. 90%, counting valid zero as a completed entry**

- **A.** Correct: The required field is completed in 54 of 60 submitted reports. 54 ÷ 60 × 100 = 90%. A valid zero is data, not a missing entry.
- **B.** Incorrect: Submission of all reports does not mean every required field is complete.
- **C.** Incorrect: Counting only nonzero entries incorrectly excludes valid no-event reports.
- **D.** Incorrect: Six reports have missing fields, not all 60.

**Exam clue / memory trick:** Report completeness and indicator completeness are distinct.

**Clinical or academic reference:** [Direct source](https://cdn.who.int/media/docs/default-source/data-quality-pages/2021_dqa_module-1-framework-and-metrics-19-04-21.pdf) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q011. A hospital is assessing the enacted wording of DPDP section 8(3) for a digital dataset used to make decisions affecting individual patients. Which data-quality properties are explicitly required in this situation?

**Question ID:** ETH-M01-039 | **Difficulty:** Medium | **Topic:** Data protection law | **Priority:** Important (editorial)

- **A.** Only storage speed, irrespective of correctness
- **B.** Completeness, accuracy and consistency
- **C.** Commercial popularity and advertising reach
- **D.** Visual colour, font size and screen animation

<details><summary>Answer and explanation</summary>

**Correct: B. Completeness, accuracy and consistency**

- **A.** Incorrect: Fast retrieval does not make incorrect or inconsistent data safe.
- **B.** Correct: The enacted section 8(3) specifies completeness, accuracy and consistency for data used in decisions affecting individuals or disclosed to another Data Fiduciary.
- **C.** Incorrect: Advertising metrics do not measure data correctness.
- **D.** Incorrect: Display appearance does not replace substantive data quality.

**Exam clue / memory trick:** Decision-affecting data needs substantive quality.

**Clinical or academic reference:** [Direct source](https://www.indiacode.nic.in/bitstream/123456789/22037/1/a2023-22.pdf) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q012. Under the 2021 National Council for Clinical Establishments patient charter, which information relating to service charges should be made visible to patients?

**Question ID:** ETH-M01-073 | **Difficulty:** Easy | **Topic:** Indian patient charter | **Priority:** Important (editorial)

- **A.** The salaries of individual visiting relatives
- **B.** Unpublished staff performance remarks
- **C.** Personal contact details of all previous patients
- **D.** The rates for types of services and available facilities

<details><summary>Answer and explanation</summary>

**Correct: D. The rates for types of services and available facilities**

- **A.** Incorrect: The salaries of relatives are unrelated to hospital service charges.
- **B.** Incorrect: Staff performance appraisals are not information about charges for services.
- **C.** Incorrect: Previous patients' contact details are private and unrelated to billing transparency.
- **D.** Correct: The charter specifies conspicuous display of service rates and available facilities so patients can access cost information.

**Exam clue / memory trick:** Patients are entitled to transparent service rates.

**Clinical or academic reference:** [Direct source](https://clinicalestablishments.mohfw.gov.in/sites/default/files/2023-06/3181.pdf) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q013. In the enacted 2023 nursing commission law, which defining feature distinguishes the nurse practitioner role described in section 2(k)?

**Question ID:** ETH-M01-026 | **Difficulty:** Easy | **Topic:** Nursing regulation | **Priority:** Important (editorial)

- **A.** Completion of a short equipment orientation alone
- **B.** Formally recognized advanced education and specialty competence
- **C.** Employment in a hospital accounts office
- **D.** Membership in a general patient support group

<details><summary>Answer and explanation</summary>

**Correct: B. Formally recognized advanced education and specialty competence**

- **A.** Incorrect: A short orientation does not replace a formally recognized advanced qualification.
- **B.** Correct: The enacted law defines the role through recognized advanced nursing education and training, appropriate qualification and licensing, and specialty-level clinical competence.
- **C.** Incorrect: Employment in hospital accounts does not establish a nurse practitioner's clinical scope.
- **D.** Incorrect: Support group membership does not establish professional clinical competence.

**Exam clue / memory trick:** Look for recognized advanced education and specialty-level competence in the definition.

**Clinical or academic reference:** [Direct source](https://upload.indiacode.nic.in/view-casepdf?id=AC_CEN_12_13_00025_202326_1710407531189&type=act) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q014. In section 2(m) of the enacted Digital Personal Data Protection Act, 2023, what does the term digital office refer to?

**Question ID:** ETH-M01-028 | **Difficulty:** Easy | **Topic:** Data protection law | **Priority:** Important (editorial)

- **A.** An office that stocks computers without processing any proceeding
- **B.** A physical ward containing only digital thermometers
- **C.** An office using online procedures for its proceedings
- **D.** A website that publishes only general health news

<details><summary>Answer and explanation</summary>

**Correct: C. An office using online procedures for its proceedings**

- **A.** Incorrect: Stocking computers alone does not establish online proceedings.
- **B.** Incorrect: Using digital thermometers does not meet the statutory definition.
- **C.** Correct: The definition concerns arrangements for conducting proceedings online from receipt to disposal.
- **D.** Incorrect: A health news site is not a mechanism for conducting proceedings.

**Exam clue / memory trick:** Digital office is about online proceedings, not equipment ownership.

**Clinical or academic reference:** [Direct source](https://www.indiacode.nic.in/bitstream/123456789/22037/1/a2023-22.pdf) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q015. A facility's critical electronic clinical service uses network redundancy, but both communication links depend on the same physical connection point. What is the main resilience concern?

**Question ID:** ETH-M01-067 | **Difficulty:** Medium | **Topic:** Health system resilience | **Priority:** Important (editorial)

- **A.** Alternate paths are unnecessary if users have passwords
- **B.** Two link labels prove independence
- **C.** A common dependency may cause both links to fail together
- **D.** The risk is limited only to screen colour

<details><summary>Answer and explanation</summary>

**Correct: C. A common dependency may cause both links to fail together**

- **A.** Incorrect: Passwords concern access control rather than network availability.
- **B.** Incorrect: Separate labels do not demonstrate physically independent pathways.
- **C.** Correct: A shared dependency can cause both nominally redundant links to fail when a single physical point fails. Assess whether paths are genuinely independent.
- **D.** Incorrect: Screen color has no bearing on the shared infrastructure failure.

**Exam clue / memory trick:** Redundancy should address shared failure points.

**Clinical or academic reference:** [Direct source](https://www.healthit.gov/wp-content/uploads/2025/06/SAFER-Guide-2.-Contingency-Planning-Final.pdf) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q016. In a hypothetical proceeding governed by enacted DPDP section 6(10), consent is asserted as the basis of a hospital's personal-data processing. Who must prove that compliant notice and consent were provided?

**Question ID:** ETH-M01-038 | **Difficulty:** Medium | **Topic:** Data protection law | **Priority:** Important (editorial)

- **A.** The hospital acting as Data Fiduciary
- **B.** The patient acting as Data Principal in every case
- **C.** The manufacturer of the patient's phone by default
- **D.** An unrelated healthcare provider

<details><summary>Answer and explanation</summary>

**Correct: A. The hospital acting as Data Fiduciary**

- **A.** Correct: Under the enacted section 6(10), the Data Fiduciary carries the specified burden of proving compliant notice and consent when asserting consent-based processing.
- **B.** Incorrect: The provision does not place the burden of proving the hospital's notice and consent on the patient in every case.
- **C.** Incorrect: Manufacturing the patient's phone does not establish a proof obligation in this proceeding.
- **D.** Incorrect: An unrelated provider does not assume responsibility for the hospital's processing.

**Exam clue / memory trick:** Consent proof duty processing decision maker se linked.

**Clinical or academic reference:** [Direct source](https://www.indiacode.nic.in/bitstream/123456789/22037/1/a2023-22.pdf) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q017. A repository's ingestion process is corrected after discovering that dates from one source had been interpreted using the wrong locale. Historical summaries may have used misread dates. Which recovery plan is most defensible?

**Question ID:** ETH-M01-120 | **Difficulty:** Difficult | **Topic:** Health data governance | **Priority:** Important (editorial)

- **A.** Remove date fields from every unaffected source
- **B.** Preserve source data, document the corrected mapping, identify affected outputs, and regenerate and verify them
- **C.** Overwrite the raw input without an audit trail
- **D.** Change only future dates and silently leave all affected historical summaries as accurate

<details><summary>Answer and explanation</summary>

**Correct: B. Preserve source data, document the corrected mapping, identify affected outputs, and regenerate and verify them**

- **A.** Incorrect: Removing unaffected information creates unnecessary data loss.
- **B.** Correct: Preserving source material, documenting the corrected transformation, and regenerating affected summaries support traceable repair.
- **C.** Incorrect: Overwriting raw inputs without documentation can prevent investigation of the underlying cause and comparison of results.
- **D.** Incorrect: Silently retaining known inaccurate historical outputs can mislead readers.

**Exam clue / memory trick:** Correction must address downstream affected outputs and traceability.

**Clinical or academic reference:** [Direct source](https://openstax.org/books/foundations-information-systems/pages/2-1-practices-and-frameworks-for-data-management) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q018. Which practice helps an alert patient take an active role in identifying potential errors in medicines?

**Question ID:** ETH-M01-006 | **Difficulty:** Easy | **Topic:** Patient participation | **Priority:** Important (editorial)

- **A.** Encourage questions about the medicine's purpose and expected use
- **B.** Discourage questions during all rounds
- **C.** Provide information only after the treatment course ends
- **D.** Require memorization of internal pharmacy codes

<details><summary>Answer and explanation</summary>

**Correct: A. Encourage questions about the medicine's purpose and expected use**

- **A.** Correct: When patients understand a medicine, they can raise timely questions about unfamiliar items or possible discrepancies.
- **B.** Incorrect: Discouraging questions may cause safety concerns to be missed.
- **C.** Incorrect: Giving information only after treatment prevents participation in current care.
- **D.** Incorrect: Internal pharmacy codes do not replace patient-friendly explanations.

**Exam clue / memory trick:** The patient is a partner in medication safety.

**Clinical or academic reference:** [Direct source](https://www.who.int/publications/i/item/9789240093249) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q019. A coding field has a required binding to a defined FHIR R4 value set. The implementer proposes adding an unrelated local code that is not in that set. What is the correct interpretation of the required binding?

**Question ID:** ETH-M01-107-R1 | **Difficulty:** Medium | **Topic:** FHIR terminology | **Priority:** Important (editorial)

- **A.** The value set controls only screen colour
- **B.** Any local code is automatically permitted without review
- **C.** The coded value must conform to the specified value-set binding
- **D.** The binding is irrelevant whenever the display text looks familiar

<details><summary>Answer and explanation</summary>

**Correct: C. The coded value must conform to the specified value-set binding**

- **A.** Incorrect: A value set describes permitted coded concepts rather than screen appearance.
- **B.** Incorrect: An unrelated local code is not automatically allowed.
- **C.** Correct: A required binding demands conformance to the specified value set under the relevant datatype-specific binding rules.
- **D.** Incorrect: Familiar display text does not establish terminology conformance.

**Exam clue / memory trick:** Required binding is not optional terminology guidance.

**Clinical or academic reference:** [Direct source](https://hl7.org/fhir/R4/terminologies.html) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q020. Which practice most directly protects a patient's physical privacy during a non-emergency examination in a shared ward?

**Question ID:** ETH-M01-005 | **Difficulty:** Easy | **Topic:** Patient dignity | **Priority:** Important (editorial)

- **A.** Announce examination findings to the entire ward
- **B.** Invite unrelated visitors to observe
- **C.** Use an appropriate screen or private examination area
- **D.** Leave the patient exposed while collecting supplies

<details><summary>Answer and explanation</summary>

**Correct: C. Use an appropriate screen or private examination area**

- **A.** Incorrect: Publicly announcing examination findings may breach confidentiality.
- **B.** Incorrect: Unrelated visitors have no clinical need to observe the examination.
- **C.** Correct: A screen or private area limits exposure of the patient's body to what care requires and protects dignity.
- **D.** Incorrect: Unnecessary exposure may violate the patient's physical privacy.

**Exam clue / memory trick:** Both physical privacy and information confidentiality matter.

**Clinical or academic reference:** [Direct source](https://www.who.int/publications/i/item/9789240093249) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

## Practice block 2 (20 questions)

### Q021. Which Excel function finds the middle value of a numerical dataset after ordering its values?

**Question ID:** ETH-M01-010 | **Difficulty:** Easy | **Topic:** Spreadsheet functions | **Priority:** Important (editorial)

- **A.** COUNTBLANK
- **B.** TODAY
- **C.** MEDIAN
- **D.** AVERAGEIF

<details><summary>Answer and explanation</summary>

**Correct: C. MEDIAN**

- **A.** Incorrect: COUNTBLANK counts empty cells.
- **B.** Incorrect: TODAY returns the current date.
- **C.** Correct: MEDIAN returns the middle value of an ordered dataset. For an even number of observations, it averages the two central values.
- **D.** Incorrect: AVERAGEIF calculates a mean based on a condition, rather than finding the middle position.

**Exam clue / memory trick:** The median is a position-based measure.

**Clinical or academic reference:** [Direct source](https://support.microsoft.com/en-us/excel/functions/median-function) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q022. An exhausted nurse notices that severe sleepiness is interfering with safe concentration before a shift. Which responsibility is directly relevant?

**Question ID:** ETH-M01-002 | **Difficulty:** Easy | **Topic:** Professional conduct | **Priority:** Important (editorial)

- **A.** Transfer all professional responsibility to patients
- **B.** Maintain fitness to practise and promptly seek appropriate support
- **C.** Hide the concern until the shift ends
- **D.** Treat fatigue as a measure of clinical expertise

<details><summary>Answer and explanation</summary>

**Correct: B. Maintain fitness to practise and promptly seek appropriate support**

- **A.** Incorrect: Patients cannot take over a nurse's professional responsibilities.
- **B.** Correct: Fitness to practise means that a nurse's physical and mental condition supports safe care. Raising concerns promptly helps protect patients.
- **C.** Incorrect: Hiding the concern leaves the safety risk unresolved.
- **D.** Incorrect: Fatigue does not demonstrate clinical skill and can reduce attention.

**Exam clue / memory trick:** Alertness supports safe care.

**Clinical or academic reference:** [Direct source](https://www.icn.ch/sites/default/files/2024-12/ICN_Code-of-Ethics_EN_Web.pdf) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q023. During planning of a routine care discussion, a patient requests that a trusted support person join the conversation. What should the nurse do when the patient can decide and the arrangement is safe?

**Question ID:** ETH-M01-012 | **Difficulty:** Medium | **Topic:** Patient rights | **Priority:** Important (editorial)

- **A.** Facilitate the patient's chosen support while preserving their decision-making role
- **B.** Require the patient to surrender access to their own records
- **C.** Give the support person authority to override the patient
- **D.** Exclude the support person solely because they are not hospital staff

<details><summary>Answer and explanation</summary>

**Correct: A. Facilitate the patient's chosen support while preserving their decision-making role**

- **A.** Correct: A chosen support person may help the patient understand information. Final decisions remain with the patient who has capacity.
- **B.** Incorrect: Making access to records conditional on choosing support is inappropriate.
- **C.** Incorrect: A support role does not automatically grant decision-making authority.
- **D.** Incorrect: Not being hospital staff is not by itself a valid reason to exclude the chosen person.

**Exam clue / memory trick:** Supported decision-making does not replace the patient's own decision.

**Clinical or academic reference:** [Direct source](https://www.who.int/publications/i/item/9789240093249) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q024. Which content feature provides a text equivalent of a meaningful image for users who cannot see it?

**Question ID:** ETH-M01-101 | **Difficulty:** Easy | **Topic:** Accessible digital systems | **Priority:** Important (editorial)

- **A.** Filename extension alone
- **B.** Automatic sound level control
- **C.** Alternative text
- **D.** A higher screen refresh rate

<details><summary>Answer and explanation</summary>

**Correct: C. Alternative text**

- **A.** Incorrect: A filename extension identifies the file type only.
- **B.** Incorrect: Sound level does not communicate the image's meaning.
- **C.** Correct: Alternative text conveys the purpose or information of a meaningful image and can be read by assistive technologies.
- **D.** Incorrect: Refresh rate is a display property, not a text alternative.

**Exam clue / memory trick:** Meaningful non-text content needs a text alternative.

**Clinical or academic reference:** [Direct source](https://www.w3.org/WAI/fundamentals/accessibility-principles/) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q025. Which security service verifies the identity claimed by a user before granting access to an electronic system?

**Question ID:** ETH-M01-050 | **Difficulty:** Easy | **Topic:** Cybersecurity | **Priority:** Important (editorial)

- **A.** File sorting
- **B.** Authentication
- **C.** Screen mirroring
- **D.** Data compression

<details><summary>Answer and explanation</summary>

**Correct: B. Authentication**

- **A.** Incorrect: Sorting changes the order of records rather than verifying identity.
- **B.** Correct: Authentication verifies a user's claimed identity, for example using approved credentials.
- **C.** Incorrect: Screen mirroring duplicates visual content.
- **D.** Incorrect: Compression reduces the file size rather than verifying identity.

**Exam clue / memory trick:** Authentication asks who are you.

**Clinical or academic reference:** [Direct source](https://www.nccoe.nist.gov/publication/1800-28/VolB/vol-b-appendix.html) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q026. A patient is medically stable for referral, and several facilities can provide the needed care. One referring staff member proposes choosing a distant unsuitable facility because of a private commercial incentive. What does the 2021 charter emphasize?

**Question ID:** ETH-M01-085 | **Difficulty:** Medium | **Topic:** Indian patient charter | **Priority:** Important (editorial)

- **A.** Mandatory referral to a facility without required capability
- **B.** Referral to whichever facility pays the largest incentive
- **C.** Appropriate referral free from improper commercial influence
- **D.** Delay solely until a commercial agreement is signed

<details><summary>Answer and explanation</summary>

**Correct: C. Appropriate referral free from improper commercial influence**

- **A.** Incorrect: Referral to a facility without required capability may compromise safety.
- **B.** Incorrect: A financial incentive is not a substitute for clinical suitability.
- **C.** Correct: Referrals should be based on patient needs, timely care and appropriate facilities rather than improper personal commercial incentives.
- **D.** Incorrect: Unnecessary delay for a commercial agreement works against patient interests.

**Exam clue / memory trick:** Referral criteria are appropriateness and timely care, not kickbacks.

**Clinical or academic reference:** [Direct source](https://clinicalestablishments.mohfw.gov.in/sites/default/files/2023-06/3181.pdf) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q027. Which WHO AI-for-health principle is directly reflected when an approved clinical AI tool gives patients and users understandable information about important limitations?

**Question ID:** ETH-M01-057 | **Difficulty:** Easy | **Topic:** AI ethics | **Priority:** Important (editorial)

- **A.** Maximizing the number of hidden outputs
- **B.** Restricting information to advertising slogans
- **C.** Transparency and intelligibility
- **D.** Replacing patient participation

<details><summary>Answer and explanation</summary>

**Correct: C. Transparency and intelligibility**

- **A.** Incorrect: Maximizing hidden outputs is the opposite of transparency.
- **B.** Incorrect: Advertising slogans do not explain actual limitations.
- **C.** Correct: Transparency and intelligibility help people understand a tool's capabilities and limitations and apply appropriate judgment.
- **D.** Incorrect: Removing patient participation is not a goal of ethical healthcare AI.

**Exam clue / memory trick:** Transparent AI communicates limitations clearly.

**Clinical or academic reference:** [Direct source](https://www.who.int/news/item/28-06-2021-who-issues-first-global-report-on-ai-in-health-and-six-guiding-principles-for-its-design-and-use/) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q028. Two authorized clinical systems exchange a named category, but use different underlying coding systems. A receiving application's label appears similar even though the coded concept has a different clinical meaning. Which safeguard is most important before using the mapping?

**Question ID:** ETH-M01-118 | **Difficulty:** Difficult | **Topic:** Interoperability and integrity | **Priority:** Important (editorial)

- **A.** Validate concept equivalence using the specified coding systems and approved mapping, not labels alone
- **B.** Treat matching visible text as proof of semantic equivalence
- **C.** Remove all codes and rely permanently on visual labels
- **D.** Choose the source code with the lowest numeric value

<details><summary>Answer and explanation</summary>

**Correct: A. Validate concept equivalence using the specified coding systems and approved mapping, not labels alone**

- **A.** Correct: Similar display labels can conceal different meanings. Verify the identity of each coding system and approved concept mappings to protect clinical safety.
- **B.** Incorrect: Matching text does not establish identical clinical meaning.
- **C.** Incorrect: Removing structured codes may worsen reliable information exchange.
- **D.** Incorrect: Numeric order does not establish equivalent clinical meaning.

**Exam clue / memory trick:** Semantic interoperability needs verified concept meaning.

**Clinical or academic reference:** [Direct source](https://hl7.org/fhir/R4/conceptmap.html) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q029. What is the principal purpose of a patient safety incident learning system?

**Question ID:** ETH-M01-007 | **Difficulty:** Easy | **Topic:** Incident learning | **Priority:** Important (editorial)

- **A.** Produce a public ranking of individual staff errors
- **B.** Replace urgent clinical management of affected patients
- **C.** Prevent all staff from discussing system weaknesses
- **D.** Identify preventable risks and improve future care processes

<details><summary>Answer and explanation</summary>

**Correct: D. Identify preventable risks and improve future care processes**

- **A.** Incorrect: Publishing individual rankings may increase blame rather than promote learning.
- **B.** Incorrect: Incident reporting does not replace urgent patient assessment and treatment.
- **C.** Incorrect: Suppressing discussion of weaknesses prevents corrective learning.
- **D.** Correct: A learning system uses incident information to identify recurring hazards and guide preventive actions.

**Exam clue / memory trick:** The goal of reporting is safer care in the future.

**Clinical or academic reference:** [Direct source](https://www.who.int/publications/i/item/9789240010338) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q030. Under section 19(1)(e) of the enacted 2023 nursing commission law, an institution asks how its formal assessments and ratings will be made accessible. Which channel is named in that provision?

**Question ID:** ETH-M01-035 | **Difficulty:** Medium | **Topic:** Nursing regulation | **Priority:** Important (editorial)

- **A.** Display only in a closed classroom
- **B.** Disclosure only to the institution's private owners
- **C.** Publication on the responsible board's website or in the public domain
- **D.** Verbal disclosure only during private inspections

<details><summary>Answer and explanation</summary>

**Correct: C. Publication on the responsible board's website or in the public domain**

- **A.** Incorrect: A closed classroom is not the public domain.
- **B.** Incorrect: Restricting disclosure to private owners does not meet the public-access requirement.
- **C.** Correct: The enacted provision specifies regular public availability of assessments and ratings through the website or public domain, in the manner set out in applicable regulations.
- **D.** Incorrect: A verbal discussion during inspection does not substitute for publication.

**Exam clue / memory trick:** Connect rating transparency with publication on the board website or in the public domain.

**Clinical or academic reference:** [Direct source](https://upload.indiacode.nic.in/view-casepdf?id=AC_CEN_12_13_00025_202326_1710407531189&type=act) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q031. An approved EHR patch is proposed to make a mandatory nursing assessment field optional. The field feeds a safety summary used by another unit. What should the informatics team examine before approving the change?

**Question ID:** ETH-M01-024 | **Difficulty:** Difficult | **Topic:** Health IT configuration | **Priority:** Important (editorial)

- **A.** Approve solely because the assessment screen has fewer clicks
- **B.** Test only the successful case where the field already contains data
- **C.** Assume an optional field always produces zero in every connected report
- **D.** Assess downstream summary behavior with populated and missing values using representative safe test scenarios

<details><summary>Answer and explanation</summary>

**Correct: D. Assess downstream summary behavior with populated and missing values using representative safe test scenarios**

- **A.** Incorrect: Fewer clicks do not establish that downstream information remains accurate.
- **B.** Incorrect: Testing only populated values misses failures caused by missing data.
- **C.** Incorrect: An optional field and numeric zero are different concepts. Verify how connected systems really handle missing fields.
- **D.** Correct: A configuration change may affect downstream logic. Test the safety summary using both present and missing-value scenarios.

**Exam clue / memory trick:** Check downstream safety effects of local UI changes.

**Clinical or academic reference:** [Direct source](https://healthit.gov/clinical-quality-and-safety/safer-guides/) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q032. Which FHIR R4 resource describes medication that is reported to be taken by a patient, even when a formal medication order is unavailable?

**Question ID:** ETH-M01-034 | **Difficulty:** Easy | **Topic:** FHIR resources | **Priority:** Important (editorial)

- **A.** MedicationDispense
- **B.** MedicationRequest
- **C.** MedicationAdministration
- **D.** MedicationStatement

<details><summary>Answer and explanation</summary>

**Correct: D. MedicationStatement**

- **A.** Incorrect: MedicationDispense describes supplying medication.
- **B.** Incorrect: MedicationRequest describes an order or supply request.
- **C.** Incorrect: MedicationAdministration describes an actual administration event.
- **D.** Correct: MedicationStatement can capture medication-use information reported by a patient or another source.

**Exam clue / memory trick:** Reported intake is not necessarily direct administration evidence.

**Clinical or academic reference:** [Direct source](https://www.hl7.org/fhir/R4/valueset-resource-types.html) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q033. What is the general term for software intentionally designed to compromise computer security or cause unauthorized harmful effects?

**Question ID:** ETH-M01-055 | **Difficulty:** Easy | **Topic:** Cybersecurity | **Priority:** Important (editorial)

- **A.** Malware
- **B.** Device driver
- **C.** Spreadsheet workbook
- **D.** Data dictionary

<details><summary>Answer and explanation</summary>

**Correct: A. Malware**

- **A.** Correct: Malware is a broad term for malicious software capable of unauthorized harmful activity.
- **B.** Incorrect: A device driver supports hardware communication and is not necessarily malware.
- **C.** Incorrect: A spreadsheet workbook is a file rather than a general class of intentionally harmful software.
- **D.** Incorrect: A data dictionary describes the definitions of data fields.

**Exam clue / memory trick:** Malicious software = malware.

**Clinical or academic reference:** [Direct source](https://csrc.nist.gov/glossary/term/malware) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q034. Assuming enacted section 21(5) of the National Nursing and Midwifery Commission Act, 2023 applies, an applicant receives no decision from the assessment board within six months of submitting its proposal. Which appeal pathway does the provision specify?

**Question ID:** ETH-M01-045 | **Difficulty:** Difficult | **Topic:** Nursing regulation | **Priority:** Important (editorial)

- **A.** Automatic approval of the proposal without any appeal
- **B.** First appeal to the National Commission within fifteen days of the lapse
- **C.** Immediate appeal directly to the Central Government within ninety days
- **D.** First appeal to a hospital nursing superintendent

<details><summary>Answer and explanation</summary>

**Correct: B. First appeal to the National Commission within fifteen days of the lapse**

- **A.** Incorrect: The enacted provision does not describe automatic approval after a six-month delay.
- **B.** Correct: Section 21(5) specifies an appeal to the National Commission within fifteen days after disapproval or the specified six-month period of inaction.
- **C.** Incorrect: An appeal to the Central Government may be a later stage as specified, rather than the first appeal here.
- **D.** Incorrect: A hospital nursing superintendent is not the statutory appeal authority.

**Exam clue / memory trick:** Both no decision and disapproval can trigger the first appeal.

**Clinical or academic reference:** [Direct source](https://upload.indiacode.nic.in/view-casepdf?id=AC_CEN_12_13_00025_202326_1710407531189&type=act) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q035. An approved teaching dataset replaces patient names with study codes, but the link table is stored beside the dataset with identical unrestricted access. Which issue remains?

**Question ID:** ETH-M01-061 | **Difficulty:** Medium | **Topic:** Data privacy | **Priority:** Important (editorial)

- **A.** Replacing names guarantees anonymity in every context
- **B.** The link table can enable identity recovery and needs separate restricted governance
- **C.** The issue is solved by sorting its rows alphabetically
- **D.** The dataset is safe because codes contain letters

<details><summary>Answer and explanation</summary>

**Correct: B. The link table can enable identity recovery and needs separate restricted governance**

- **A.** Incorrect: Pseudonymization cannot guarantee absolute anonymity.
- **B.** Correct: The code mapping can restore identities. Linkage information needs separate access controls and assessment of the full disclosure risk.
- **C.** Incorrect: Alphabetical sorting does not prevent unauthorized identification.
- **D.** Incorrect: Letter-based codes may still be connected with identities through a mapping table.

**Exam clue / memory trick:** Protect linkage information separately.

**Clinical or academic reference:** [Direct source](https://csrc.nist.gov/pubs/sp/800/188/final) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q036. A ward safety inspection finds that a blocked emergency exit is repeatedly used as a storage area. What action best reflects the patient safety right to secure facilities?

**Question ID:** ETH-M01-016 | **Difficulty:** Medium | **Topic:** Patient safety infrastructure | **Priority:** Important (editorial)

- **A.** Keep the exit blocked because an alternate route exists
- **B.** Wait until the next emergency drill to mention it
- **C.** Place an equipment inventory label on the obstruction
- **D.** Arrange prompt removal of the obstruction and escalate recurrent storage problems

<details><summary>Answer and explanation</summary>

**Correct: D. Arrange prompt removal of the obstruction and escalate recurrent storage problems**

- **A.** Incorrect: An alternative route does not make a blocked emergency exit acceptable.
- **B.** Incorrect: Delay leaves an avoidable risk during an emergency.
- **C.** Incorrect: An inventory label may identify the obstruction but does not remove it.
- **D.** Correct: A clear exit is necessary for evacuation. Escalating recurrent storage problems supports lasting prevention.

**Exam clue / memory trick:** Safe facilities require unobstructed evacuation routes.

**Clinical or academic reference:** [Direct source](https://www.who.int/publications/i/item/9789240093249) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q037. In a nonclinical course register, cell C4 contains 62. What does =IF(C4>=60,"Pass","Review") return?

**Question ID:** ETH-M01-018 | **Difficulty:** Medium | **Topic:** Spreadsheet conditional labels | **Priority:** Important (editorial)

- **A.** TRUE
- **B.** 62
- **C.** Review
- **D.** Pass

<details><summary>Answer and explanation</summary>

**Correct: D. Pass**

- **A.** Incorrect: The logical test is true, but the IF function returns the specified text rather than the Boolean value.
- **B.** Incorrect: 62 is the input, not the returned label.
- **C.** Incorrect: Review is the false-branch result, used for a score below the threshold.
- **D.** Correct: 62 exceeds the threshold of 60, so the IF function returns Pass.

**Exam clue / memory trick:** IF returns the specified output for either the true or false branch.

**Clinical or academic reference:** [Direct source](https://support.microsoft.com/en-us/excel/functions/if-function) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q038. Cells A2 and B2 contain Ward and 7 respectively. Which formula returns the text Ward-7 using an explicit delimiter?

**Question ID:** ETH-M01-019 | **Difficulty:** Medium | **Topic:** Spreadsheet text joining | **Priority:** Important (editorial)

- **A.** =CONCAT(A2,B2)
- **B.** =TEXTJOIN("-",TRUE,A2,B2)
- **C.** =SUM(A2,B2)
- **D.** =COUNTBLANK(A2:B2)

<details><summary>Answer and explanation</summary>

**Correct: B. =TEXTJOIN("-",TRUE,A2,B2)**

- **A.** Incorrect: CONCAT without an added separator would produce Ward7.
- **B.** Correct: TEXTJOIN inserts the specified hyphen between the two values, producing Ward-7.
- **C.** Incorrect: SUM performs numerical addition and does not create the required text.
- **D.** Incorrect: COUNTBLANK counts empty cells rather than combining text.

**Exam clue / memory trick:** Delimiter means separator inserted between values.

**Clinical or academic reference:** [Direct source](https://support.microsoft.com/en-us/excel/functions/textjoin-function) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q039. A patient dies in a hospital, and the administration proposes withholding release of the body solely because outstanding billing matters have not been resolved. Which position is specified by the 2021 charter?

**Question ID:** ETH-M01-083 | **Difficulty:** Medium | **Topic:** Indian patient charter | **Priority:** Important (editorial)

- **A.** The hospital should not deny release of the deceased patient's body for this reason
- **B.** The body should be retained until the family signs a new loan agreement
- **C.** Release should depend on whether relatives agree to publish the medical record
- **D.** The body should be retained to guarantee payment indefinitely

<details><summary>Answer and explanation</summary>

**Correct: A. The hospital should not deny release of the deceased patient's body for this reason**

- **A.** Correct: The 2021 charter says release of a deceased patient's body should not be denied for this reason. Billing and other lawful processes should be handled separately.
- **B.** Incorrect: Requiring a new loan agreement imposes an inappropriate condition on release.
- **C.** Incorrect: Linking release to unrelated publication consent creates privacy concerns.
- **D.** Incorrect: Indefinite retention for payment conflicts with the specified charter position.

**Exam clue / memory trick:** Distinguish body release from billing dispute.

**Clinical or academic reference:** [Direct source](https://clinicalestablishments.mohfw.gov.in/sites/default/files/2023-06/3181.pdf) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q040. Two separately authorized systems display different second-line contact details for the same patient. The older contact value is still cached at the receiving service. Before a planned routine notification, which response best protects data quality and privacy?

**Question ID:** ETH-M01-048 | **Difficulty:** Difficult | **Topic:** Health information safety | **Priority:** Important (editorial)

- **A.** Verify the active contact using an authorized process and reconcile the discrepancy before relying on it
- **B.** Send the notification to both numbers to maximize delivery
- **C.** Assume the shorter number is newer
- **D.** Delete the entire patient record from both systems

<details><summary>Answer and explanation</summary>

**Correct: A. Verify the active contact using an authorized process and reconcile the discrepancy before relying on it**

- **A.** Correct: Verifying the authorized current contact reduces accidental disclosure and missed notifications. Investigate and reconcile the discrepancy before relying on the value.
- **B.** Incorrect: Sending to both numbers may disclose information to an unauthorized person.
- **C.** Incorrect: The length of a number does not establish which contact is current.
- **D.** Incorrect: Removing the entire record would be disproportionate and could destroy care history.

**Exam clue / memory trick:** Conflict in identity/contact data requires verification before use.

**Clinical or academic reference:** [Direct source](https://healthit.gov/clinical-quality-and-safety/safer-guides/using-health-it/) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

## Practice block 3 (20 questions)

### Q041. In an extract-transform-load process, which stage moves the prepared data into the intended destination repository?

**Question ID:** ETH-M01-104 | **Difficulty:** Easy | **Topic:** Data processing workflow | **Priority:** Important (editorial)

- **A.** Display refresh
- **B.** Physical inventory count
- **C.** Authentication
- **D.** Load

<details><summary>Answer and explanation</summary>

**Correct: D. Load**

- **A.** Incorrect: A display refresh updates the interface, not necessarily the destination repository.
- **B.** Incorrect: A physical inventory count verifies stock, not data ingestion.
- **C.** Incorrect: Authentication verifies identity.
- **D.** Correct: The load stage stores the transformed dataset in the destination system.

**Exam clue / memory trick:** ETL final L is load.

**Clinical or academic reference:** [Direct source](https://openstax.org/books/foundations-information-systems/pages/8-4-web-analytics) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q042. What is the purpose of the final review step in the MORAL ethical decision-making framework?

**Question ID:** ETH-M01-080 | **Difficulty:** Easy | **Topic:** Ethical decision-making | **Priority:** Important (editorial)

- **A.** Choose the action before exploring the problem
- **B.** Reflect on the action taken and assess whether it was appropriate
- **C.** Ignore the outcome after selecting an option
- **D.** Remove every alternative from the record

<details><summary>Answer and explanation</summary>

**Correct: B. Reflect on the action taken and assess whether it was appropriate**

- **A.** Incorrect: Choosing before exploring the problem skips earlier framework steps.
- **B.** Correct: The final look-back allows nurses to evaluate whether the action and its result addressed the ethical concern appropriately and whether improvements are needed.
- **C.** Incorrect: Ignoring outcomes prevents reflective learning.
- **D.** Incorrect: Removing alternatives may reduce transparency about the ethical reasoning used.

**Exam clue / memory trick:** Ethical decision-making includes retrospective reflection.

**Clinical or academic reference:** [Direct source](https://openstax.org/books/fundamentals-nursing/pages/16-2-ethics-in-nursing-practice) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q043. Which FHIR R4 resource is designed to represent a vaccine administration event?

**Question ID:** ETH-M01-030 | **Difficulty:** Easy | **Topic:** FHIR resources | **Priority:** Important (editorial)

- **A.** Immunization
- **B.** Specimen
- **C.** Organization
- **D.** Location

<details><summary>Answer and explanation</summary>

**Correct: A. Immunization**

- **A.** Correct: Immunization represents relevant details of a vaccination event.
- **B.** Incorrect: Specimen represents a biological sample.
- **C.** Incorrect: Organization represents an institutional entity.
- **D.** Incorrect: Location describes a physical place associated with care.

**Exam clue / memory trick:** Vaccination event = Immunization.

**Clinical or academic reference:** [Direct source](https://www.hl7.org/fhir/R4/valueset-resource-types.html) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q044. Under section 22 of the enacted 2023 Nursing and Midwifery Commission Act, which factor is explicitly considered when assessing a proposal for a new nursing institution?

**Question ID:** ETH-M01-027 | **Difficulty:** Easy | **Topic:** Nursing regulation | **Priority:** Important (editorial)

- **A.** Exterior paint colour of the institution
- **B.** Number of social media followers
- **C.** Number of advertisements placed by the applicant
- **D.** Adequacy of academic faculty and facilities

<details><summary>Answer and explanation</summary>

**Correct: D. Adequacy of academic faculty and facilities**

- **A.** Incorrect: Paint color does not demonstrate academic capacity.
- **B.** Incorrect: Social media followers are not a statutory educational standard.
- **C.** Incorrect: Advertising does not establish teaching capability.
- **D.** Correct: Adequate faculty and facilities are statutory considerations for assessing education quality in the specified enacted law.

**Exam clue / memory trick:** Institution approval concerns genuine educational capacity.

**Clinical or academic reference:** [Direct source](https://upload.indiacode.nic.in/view-casepdf?id=AC_CEN_12_13_00025_202326_1710407531189&type=act) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q045. An approved clinical portal suddenly presents a certificate warning indicating that the server identity cannot be validated. Before entering patient information, what should the nurse do?

**Question ID:** ETH-M01-108-R1 | **Difficulty:** Medium | **Topic:** Digital security | **Priority:** Important (editorial)

- **A.** Stop and contact authorized IT support to verify the portal and restore a trusted connection
- **B.** Share portal credentials with unrelated users to see if they have the same warning
- **C.** Enter patient data first and investigate later
- **D.** Ignore the warning because the site looks familiar

<details><summary>Answer and explanation</summary>

**Correct: A. Stop and contact authorized IT support to verify the portal and restore a trusted connection**

- **A.** Correct: A certificate warning may indicate a problem with server identity or a trusted connection. Seek authorized investigation before entering patient data.
- **B.** Incorrect: Sharing credentials creates unnecessary access risks.
- **C.** Incorrect: Submitting data may expose it while the security concern remains unresolved.
- **D.** Incorrect: Familiar appearance does not verify server identity.

**Exam clue / memory trick:** Verify unexpected trust warnings before transmitting sensitive data.

**Clinical or academic reference:** [Direct source](https://csrc.nist.gov/glossary/term/certificate) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q046. Which accessibility feature lets a user operate a web form without being required to use a mouse?

**Question ID:** ETH-M01-100 | **Difficulty:** Easy | **Topic:** Accessible digital systems | **Priority:** Important (editorial)

- **A.** Automatic video playback
- **B.** Decorative animations
- **C.** Keyboard operability
- **D.** Hidden form controls

<details><summary>Answer and explanation</summary>

**Correct: C. Keyboard operability**

- **A.** Incorrect: Automatic playback does not establish accessibility of form controls.
- **B.** Incorrect: Decorative animations cannot replace keyboard access.
- **C.** Correct: Keyboard operability allows controls to be navigated and activated using a keyboard.
- **D.** Incorrect: Hiding controls can make them difficult or impossible for users to access.

**Exam clue / memory trick:** All important controls need keyboard access.

**Clinical or academic reference:** [Direct source](https://www.w3.org/WAI/fundamentals/accessibility-principles/) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q047. A remote care program wants to know whether appointments are actually reaching patients who previously had poor access. Which monitoring metric directly addresses participation rather than only technical deployment?

**Question ID:** ETH-M01-112 | **Difficulty:** Medium | **Topic:** Telemedicine implementation | **Priority:** Important (editorial)

- **A.** Completed consultations among the intended underserved population
- **B.** Colour options in the software interface
- **C.** Total number of devices unpacked
- **D.** Number of cables purchased

<details><summary>Answer and explanation</summary>

**Correct: A. Completed consultations among the intended underserved population**

- **A.** Correct: Completed consultations among the intended population directly reflect service reach. Other quality, safety and equity measures may also be needed.
- **B.** Incorrect: Interface color does not establish participation.
- **C.** Incorrect: Counting unpacked devices may describe resources deployed rather than completed care.
- **D.** Incorrect: Cable purchases are infrastructure inputs rather than a measure of actual access.

**Exam clue / memory trick:** Measure service use, not hardware count alone.

**Clinical or academic reference:** [Direct source](https://www.who.int/publications/i/item/9789240059184) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q048. An approved security patch must be applied to a clinical workstation pool that supports continuous patient care. What should the implementation team plan?

**Question ID:** ETH-M01-064 | **Difficulty:** Medium | **Topic:** Software maintenance | **Priority:** Important (editorial)

- **A.** Permit each nurse to download any matching software independently
- **B.** A controlled rollout with clinical coverage, compatibility checks and verification
- **C.** Install on all critical computers simultaneously without a continuity plan
- **D.** Delay all approved fixes indefinitely because updates can fail

<details><summary>Answer and explanation</summary>

**Correct: B. A controlled rollout with clinical coverage, compatibility checks and verification**

- **A.** Incorrect: Unapproved downloads create security and configuration-consistency risks.
- **B.** Correct: A controlled rollout supports both continuity of care and technical verification.
- **C.** Incorrect: Unplanned simultaneous changes may amplify service disruption.
- **D.** Incorrect: Indefinite delay leaves known vulnerabilities unresolved.

**Exam clue / memory trick:** Patch management is a planned safety process.

**Clinical or academic reference:** [Direct source](https://csrc.nist.gov/glossary/term/patch_management) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q049. An intake interview reveals that a patient reports previously experiencing itching after a particular medicine. Which FHIR R4 resource is specifically designed to document an assessed susceptibility to an adverse reaction to a substance?

**Question ID:** ETH-M01-041 | **Difficulty:** Medium | **Topic:** FHIR data integrity | **Priority:** Important (editorial)

- **A.** DeviceMetric
- **B.** Appointment
- **C.** AllergyIntolerance
- **D.** ExplanationOfBenefit

<details><summary>Answer and explanation</summary>

**Correct: C. AllergyIntolerance**

- **A.** Incorrect: DeviceMetric represents details of an equipment measurement capability.
- **B.** Incorrect: Appointment describes a scheduled interaction.
- **C.** Correct: AllergyIntolerance represents information about susceptibility or risk of an adverse reaction to a substance. Clinical verification and recording its status accurately are separate responsibilities.
- **D.** Incorrect: ExplanationOfBenefit represents claims and payment-related information.

**Exam clue / memory trick:** Assess a reported reaction; choosing the resource does not confirm an allergy.

**Clinical or academic reference:** [Direct source](https://www.hl7.org/fhir/R4/valueset-resource-types.html) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q050. An AI-supported research project is being designed to use patient data in a new way. Before routine deployment, the team seeks the perspective of affected patients and clinicians about acceptable uses and risks. Which ethical design approach is illustrated?

**Question ID:** ETH-M01-066 | **Difficulty:** Medium | **Topic:** AI ethics | **Priority:** Important (editorial)

- **A.** Making the tool independent of all oversight
- **B.** Avoiding discussion of foreseeable harms
- **C.** Relying only on software marketing claims
- **D.** Stakeholder engagement in responsible governance

<details><summary>Answer and explanation</summary>

**Correct: D. Stakeholder engagement in responsible governance**

- **A.** Incorrect: Removing oversight weakens accountability.
- **B.** Incorrect: Avoiding discussion of foreseeable harms conflicts with informed governance.
- **C.** Incorrect: Marketing material does not provide independent stakeholder input.
- **D.** Correct: Perspectives from affected people and healthcare professionals can reveal relevant concerns, acceptability and real workflow effects.

**Exam clue / memory trick:** Include affected stakeholders during development and evaluation.

**Clinical or academic reference:** [Direct source](https://www.who.int/publications/i/item/9789240029200) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q051. A committee has identified two ethically plausible approaches and listed their potential outcomes. Before selecting one, which next activity most directly reflects the review phase of the MORAL framework?

**Question ID:** ETH-M01-092 | **Difficulty:** Difficult | **Topic:** Ethical decision-making | **Priority:** Important (editorial)

- **A.** Stop considering obligations because outcomes were already listed
- **B.** Compare the options with relevant ethical obligations and values
- **C.** Implement both options simultaneously without assessing conflicts
- **D.** Choose by random selection to avoid responsibility

<details><summary>Answer and explanation</summary>

**Correct: B. Compare the options with relevant ethical obligations and values**

- **A.** Incorrect: Listing outcomes does not replace reviewing ethical duties and values.
- **B.** Correct: In the MORAL framework, after identifying options, review them using relevant criteria and ethical obligations before making a choice.
- **C.** Incorrect: Implementing conflicting actions simultaneously does not constitute safe ethical evaluation.
- **D.** Incorrect: A random choice bypasses ethical deliberation.

**Exam clue / memory trick:** Explore, outline, review, affirm, look back.

**Clinical or academic reference:** [Direct source](https://openstax.org/books/fundamentals-nursing/pages/16-2-ethics-in-nursing-practice) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q052. Assuming enacted DPDP section 9(2) applies, an optional children’s health application proposes a personal-data processing feature that is likely to harm children's well-being. What does that provision require?

**Question ID:** ETH-M01-015-R1 | **Difficulty:** Medium | **Topic:** Data protection law | **Priority:** Important (editorial)

- **A.** Treat children's well-being as irrelevant to data processing
- **B.** Proceed if a marketing team prefers the feature
- **C.** Proceed whenever the feature increases engagement
- **D.** Do not undertake processing likely to cause such detrimental effects

<details><summary>Answer and explanation</summary>

**Correct: D. Do not undertake processing likely to cause such detrimental effects**

- **A.** Incorrect: Children's well-being is a central consideration of this provision.
- **B.** Incorrect: Marketing preferences cannot replace statutory safeguards.
- **C.** Incorrect: Increased engagement does not override concerns about harm.
- **D.** Correct: Enacted section 9(2) prohibits processing likely to have detrimental effects on children's well-being. Check applicable commencement and scope.

**Exam clue / memory trick:** Child data protection extends to likely harm.

**Clinical or academic reference:** [Direct source](https://www.indiacode.nic.in/bitstream/123456789/22037/1/a2023-22.pdf) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q053. A legacy health file records a person's historical procedure date only as March 2024. When exchanging the information in a compatible FHIR R4 date-type field, which representation preserves the known precision without inventing the day?

**Question ID:** ETH-M01-106-R1 | **Difficulty:** Medium | **Topic:** FHIR data precision | **Priority:** Important (editorial)

- **A.** 2024-01-01, treated as confirmed
- **B.** 2024-03-01, treated as confirmed
- **C.** 2024-03
- **D.** 2024-03-31, treated as confirmed

<details><summary>Answer and explanation</summary>

**Correct: C. 2024-03**

- **A.** Incorrect: January differs even from the recorded month.
- **B.** Incorrect: Assuming the first day adds unsupported precision to the original information.
- **C.** Correct: The FHIR R4 date type permits partial year-month precision. 2024-03 preserves the known information without inventing a day.
- **D.** Incorrect: Assuming the final day of the month is equally unsupported.

**Exam clue / memory trick:** Preserve the precision actually recorded.

**Clinical or academic reference:** [Direct source](https://hl7.org/fhir/R4/datatypes.html) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q054. Which ethical approach primarily asks what a morally good professional character would do, emphasizing traits developed through practice?

**Question ID:** ETH-M01-079 | **Difficulty:** Easy | **Topic:** Ethical reasoning | **Priority:** Important (editorial)

- **A.** Virtue ethics
- **B.** Licensing inspection
- **C.** Algorithmic compression
- **D.** Randomized sampling

<details><summary>Answer and explanation</summary>

**Correct: A. Virtue ethics**

- **A.** Correct: Virtue ethics emphasizes professional character and developed qualities such as courage and compassion.
- **B.** Incorrect: Licensing inspection assesses institutional standards rather than moral character as an ethical approach.
- **C.** Incorrect: Compression reduces file size.
- **D.** Incorrect: Random sampling is a research selection technique.

**Exam clue / memory trick:** Virtue ethics focuses on character.

**Clinical or academic reference:** [Direct source](https://openstax.org/books/fundamentals-nursing/pages/16-2-ethics-in-nursing-practice) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q055. In the enacted National Nursing and Midwifery Commission Act, 2023, which organization is designated as responsible for constituting the National Commission under section 3?

**Question ID:** ETH-M01-025 | **Difficulty:** Easy | **Topic:** Nursing regulation | **Priority:** Important (editorial)

- **A.** Individual registered nurses
- **B.** District nursing superintendent
- **C.** A private nursing college
- **D.** Central Government

<details><summary>Answer and explanation</summary>

**Correct: D. Central Government**

- **A.** Incorrect: Individual professional registration does not constitute a statutory institution.
- **B.** Incorrect: A district nursing superintendent may have a local administrative role, not responsibility for constituting the national body.
- **C.** Incorrect: The enacted law does not grant a private nursing college this statutory authority.
- **D.** Correct: Section 3 assigns constitution of the National Commission to the Central Government.

**Exam clue / memory trick:** Constituting the statutory national body is the Central Government's role.

**Clinical or academic reference:** [Direct source](https://upload.indiacode.nic.in/view-casepdf?id=AC_CEN_12_13_00025_202326_1710407531189&type=act) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q056. An approved health exchange message uses named fields and nested objects in JSON but does not require the fixed table layout of a relational database. What general data category does this example illustrate?

**Question ID:** ETH-M01-105 | **Difficulty:** Medium | **Topic:** Data representation | **Priority:** Important (editorial)

- **A.** Entirely unstructured physical equipment
- **B.** A compulsory single-column relational table
- **C.** Semistructured data
- **D.** A printed photograph only

<details><summary>Answer and explanation</summary>

**Correct: C. Semistructured data**

- **A.** Incorrect: Physical equipment is not a data format, and the message has a clear degree of structure.
- **B.** Incorrect: JSON does not require a fixed single-column relational schema.
- **C.** Correct: JSON uses named keys and nested objects with flexible structure, making it a common semistructured data example.
- **D.** Incorrect: A photograph may represent unstructured content, but it is not a JSON object.

**Exam clue / memory trick:** Named keys and flexible structure = semistructured.

**Clinical or academic reference:** [Direct source](https://openstax.org/books/foundations-information-systems/pages/3-1-data-types-database-management-systems-and-tools-for-managing-data) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q057. Which document structure helps assistive-technology users jump directly between major sections of a long electronic education page?

**Question ID:** ETH-M01-102 | **Difficulty:** Easy | **Topic:** Accessible digital systems | **Priority:** Important (editorial)

- **A.** An image of the entire page without text alternative
- **B.** Semantically marked headings
- **C.** Repeated decorative borders
- **D.** Random bold styling without structure

<details><summary>Answer and explanation</summary>

**Correct: B. Semantically marked headings**

- **A.** Incorrect: An image-only page without alternatives can prevent effective screen-reader access.
- **B.** Correct: Semantic headings communicate page structure and help screen-reader users navigate between sections.
- **C.** Incorrect: Borders provide visual decoration rather than semantic structure.
- **D.** Incorrect: Bold text alone does not reliably provide semantic heading navigation.

**Exam clue / memory trick:** Headings encode page structure, not just appearance.

**Clinical or academic reference:** [Direct source](https://www.w3.org/WAI/tips/writing/) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q058. A clinical establishment governed by the 2021 patient charter is arranging emergency referral transport. The patient has immediate clinical need, but relatives are temporarily unable to pay. Which response best matches the charter's stated referral safeguard?

**Question ID:** ETH-M01-091 | **Difficulty:** Difficult | **Topic:** Indian patient charter | **Priority:** Important (editorial)

- **A.** Do not refuse emergency referral transport solely for absent payment, and provide it free as far as possible
- **B.** Refuse all transport until payment is received regardless of immediate need
- **C.** Delay the referral until a commercial transport incentive is negotiated
- **D.** Send the patient without any arrangement simply because payment is unavailable

<details><summary>Answer and explanation</summary>

**Correct: A. Do not refuse emergency referral transport solely for absent payment, and provide it free as far as possible**

- **A.** Correct: The specified charter says emergency referral transport should not be refused for inability to pay, and should be provided free as far as possible. Safe clinical transport and handover remain necessary.
- **B.** Incorrect: Financial delay may compromise emergency care and conflicts with the stated safeguard.
- **C.** Incorrect: Commercial incentives are not a valid priority over immediate patient needs.
- **D.** Incorrect: Sending a patient without appropriate arrangements may be unsafe.

**Exam clue / memory trick:** Emergency referral cannot be withheld for inability to pay under the stated charter.

**Clinical or academic reference:** [Direct source](https://clinicalestablishments.mohfw.gov.in/sites/default/files/2023-06/3181.pdf) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q059. An authorized training dashboard must flag a person only when BOTH the assessment score in B2 is below 60 and the practical score in C2 is below 70. Which formula correctly returns TRUE for that condition?

**Question ID:** ETH-M01-023 | **Difficulty:** Difficult | **Topic:** Spreadsheet data interpretation | **Priority:** Important (editorial)

- **A.** =AND(B2<=60,C2<=70)
- **B.** =AND(B2<60,C2<70)
- **C.** =AND(B2>60,C2>70)
- **D.** =OR(B2<60,C2<70)

<details><summary>Answer and explanation</summary>

**Correct: B. =AND(B2<60,C2<70)**

- **A.** Incorrect: Less than or equal would also flag values exactly at the threshold.
- **B.** Correct: AND returns TRUE only when both strictly lower conditions are true. Values equal to the thresholds are excluded.
- **C.** Incorrect: Greater than reverses the intended comparisons.
- **D.** Incorrect: OR returns TRUE when either condition is true, not necessarily both.

**Exam clue / memory trick:** Both means AND, below means strictly less.

**Clinical or academic reference:** [Direct source](https://support.microsoft.com/en-us/excel/using-if-with-and-or-and-not-functions-in-excel) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q060. After a planned downtime exercise, staff can access the alternate system but discover that records generated during downtime are not incorporated into the restored primary record. Which evaluation criterion has not been met?

**Question ID:** ETH-M01-071 | **Difficulty:** Difficult | **Topic:** Contingency planning | **Priority:** Important (editorial)

- **A.** Only successful log-in to the alternate system
- **B.** The ability to print general administrative notices
- **C.** End-to-end recovery and reconciliation of downtime-generated information
- **D.** Only successful power restoration

<details><summary>Answer and explanation</summary>

**Correct: C. End-to-end recovery and reconciliation of downtime-generated information**

- **A.** Incorrect: Successful alternate log-in has already been demonstrated. Missing clinical records are a separate continuity problem.
- **B.** Incorrect: Printing administrative notices does not establish that clinical records have been integrated.
- **C.** Correct: Continuity requires not only access to the alternate system but also reconciliation of its entries into the restored primary record. Missing downtime information may affect later care decisions.
- **D.** Incorrect: Power restoration enables operation but does not reconcile missing information.

**Exam clue / memory trick:** Recovery includes data reconciliation, not merely restart.

**Clinical or academic reference:** [Direct source](https://www.healthit.gov/wp-content/uploads/2025/06/SAFER-Guide-2.-Contingency-Planning-Final.pdf) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

## Practice block 4 (20 questions)

### Q061. A clinical software upgrade is scheduled for tonight. Which nursing informatics preparation best protects care if the installation temporarily interrupts access?

**Question ID:** ETH-M01-020 | **Difficulty:** Medium | **Topic:** Safer system management | **Priority:** Important (editorial)

- **A.** Tell staff to reconstruct all records from memory
- **B.** Assume a software upgrade cannot affect bedside access
- **C.** Disable unrelated clinical systems before the change without approval
- **D.** Confirm the approved continuity plan, accessible downtime resources and staff readiness

<details><summary>Answer and explanation</summary>

**Correct: D. Confirm the approved continuity plan, accessible downtime resources and staff readiness**

- **A.** Incorrect: Memory is not a reliable substitute for clinical records.
- **B.** Incorrect: Even a planned upgrade can cause disruption.
- **C.** Incorrect: Disabling systems without approval creates unnecessary care risks.
- **D.** Correct: An approved continuity plan and accessible downtime resources help staff manage essential care and documentation during interruptions.

**Exam clue / memory trick:** Planned downtime still requires contingency planning.

**Clinical or academic reference:** [Direct source](https://healthit.gov/clinical-quality-and-safety/safer-guides/) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q062. A health service expects a prolonged emergency that may exhaust routine clinical supplies. The nursing department proposes that individual nurses alone should bear responsibility for all planning, supplies and continuity decisions. Which interpretation best reflects the ICN Code?

**Question ID:** ETH-M01-094 | **Difficulty:** Difficult | **Topic:** Professional disaster preparedness | **Priority:** Important (editorial)

- **A.** Nurses have no preparedness role until a disaster begins
- **B.** Responsibility for preparedness and protection is shared between nurses and organizational health-system leaders
- **C.** Emergency planning is solely an optional research activity
- **D.** System leaders may transfer every resourcing duty to one bedside nurse

<details><summary>Answer and explanation</summary>

**Correct: B. Responsibility for preparedness and protection is shared between nurses and organizational health-system leaders**

- **A.** Incorrect: Preparedness is a professional responsibility before an emergency begins.
- **B.** Correct: The ICN Code recognizes shared responsibilities for nurse preparedness and organizational leadership during emergencies and resource scarcity. Risk assessment, resources and plans should be coordinated.
- **C.** Incorrect: Planning is a practical requirement for safe continuity of care, not simply a research activity.
- **D.** Incorrect: Bedside nurses alone do not control procurement and system resources. Responsibility is shared.

**Exam clue / memory trick:** Disaster readiness combines individual preparation and system resourcing.

**Clinical or academic reference:** [Direct source](https://www.icn.ch/sites/default/files/2024-12/ICN_Code-of-Ethics_EN_Web.pdf) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q063. An appointment portal marks invalid entries only by turning their borders red. Some users cannot distinguish the colour change. Which accessibility adjustment directly addresses the problem?

**Question ID:** ETH-M01-109 | **Difficulty:** Medium | **Topic:** Accessible digital systems | **Priority:** Important (editorial)

- **A.** Increase the saturation of red while retaining colour as the sole indicator
- **B.** Provide a clear text error message and an additional non-colour cue
- **C.** Make the page refresh automatically every second
- **D.** Remove every explanation of the validation problem

<details><summary>Answer and explanation</summary>

**Correct: B. Provide a clear text error message and an additional non-colour cue**

- **A.** Incorrect: Brighter red still relies on color alone and retains the barrier.
- **B.** Correct: Text and a second non-color cue communicate essential information even when users cannot distinguish colors.
- **C.** Incorrect: Frequent refreshing does not explain the cause of an error.
- **D.** Incorrect: Removing error explanations makes correction harder.

**Exam clue / memory trick:** Never rely only on colour to communicate errors.

**Clinical or academic reference:** [Direct source](https://www.w3.org/WAI/fundamentals/accessibility-principles/) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q064. Which Excel function returns the current date without a time component?

**Question ID:** ETH-M01-008 | **Difficulty:** Easy | **Topic:** Spreadsheet functions | **Priority:** Important (editorial)

- **A.** MEDIAN()
- **B.** COUNTBLANK()
- **C.** TODAY()
- **D.** AVERAGEIF()

<details><summary>Answer and explanation</summary>

**Correct: C. TODAY()**

- **A.** Incorrect: MEDIAN calculates the middle numerical value.
- **B.** Incorrect: COUNTBLANK counts empty cells in a range.
- **C.** Correct: TODAY() returns the current date as a date serial value, which can be displayed using date formatting.
- **D.** Incorrect: AVERAGEIF calculates the mean of values meeting the specified condition.

**Exam clue / memory trick:** TODAY date, NOW date plus time.

**Clinical or academic reference:** [Direct source](https://support.microsoft.com/en-gb/excel/functions/today-function) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q065. A hospital is revising a nursing-specific practice standard. The proposal is drafted solely by staff who do not provide or study nursing care, with no review of nursing evidence. What step best reflects ICN's stated role for nurses in the profession?

**Question ID:** ETH-M01-093 | **Difficulty:** Difficult | **Topic:** Professional standards development | **Priority:** Important (editorial)

- **A.** Treat the vendor's marketing material as the sole nursing standard
- **B.** Ask bedside nurses to implement an unwritten alternative independently
- **C.** Include nursing expertise in the leadership, evidence assessment and implementation of the standard
- **D.** Accept the proposal because professional standards should exclude nursing expertise

<details><summary>Answer and explanation</summary>

**Correct: C. Include nursing expertise in the leadership, evidence assessment and implementation of the standard**

- **A.** Incorrect: Marketing material should not be the sole source of an evidence-informed clinical standard.
- **B.** Incorrect: Unwritten individual changes can undermine consistency of care and accountability.
- **C.** Correct: The ICN Code gives nurses a leadership role in developing and implementing evidence-informed nursing standards. Multidisciplinary input can also be valuable.
- **D.** Incorrect: Excluding nursing expertise undermines meaningful development of professional nursing standards.

**Exam clue / memory trick:** Nursing standards should be led with relevant nursing evidence.

**Clinical or academic reference:** [Direct source](https://www.icn.ch/sites/default/files/2024-12/ICN_Code-of-Ethics_EN_Web.pdf) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q066. According to the 2021 National Council for Clinical Establishments charter, a female patient undergoing physical examination by a male practitioner has which specifically stated safeguard?

**Question ID:** ETH-M01-076 | **Difficulty:** Easy | **Topic:** Indian patient charter | **Priority:** Important (editorial)

- **A.** Mandatory exclusion of all other staff regardless of patient wishes
- **B.** Presence of a female person
- **C.** Examination in a public corridor
- **D.** Mandatory video recording of every examination

<details><summary>Answer and explanation</summary>

**Correct: B. Presence of a female person**

- **A.** Incorrect: Excluding all staff is not the stated safeguard.
- **B.** Correct: The 2021 charter specifies the presence of a female person during this type of examination. Patient dignity and privacy must also be maintained.
- **C.** Incorrect: A public corridor is inappropriate for a confidential examination.
- **D.** Incorrect: Mandatory video recording may introduce privacy risks and is not the specified safeguard.

**Exam clue / memory trick:** Chaperone safeguard is specific to the stated charter context.

**Clinical or academic reference:** [Direct source](https://clinicalestablishments.mohfw.gov.in/sites/default/files/2023-06/3181.pdf) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q067. A training record has ward names in A2:A11 and quiz scores in B2:B11. Which Excel formula calculates the average score for rows belonging to Ward B?

**Question ID:** ETH-M01-017 | **Difficulty:** Medium | **Topic:** Spreadsheet conditional averages | **Priority:** Important (editorial)

- **A.** =AVERAGEIF(B2:B11,"Ward B",A2:A11)
- **B.** =AVERAGEIF(A2:A11,"Ward B",B2:B11)
- **C.** =COUNTBLANK(B2:B11)
- **D.** =MEDIAN(B2:B11)

<details><summary>Answer and explanation</summary>

**Correct: B. =AVERAGEIF(A2:A11,"Ward B",B2:B11)**

- **A.** Incorrect: This formula incorrectly applies a text ward condition to the numeric score column.
- **B.** Correct: AVERAGEIF checks the ward column for the specified condition and averages the scores in matching rows.
- **C.** Incorrect: COUNTBLANK does not calculate an average score.
- **D.** Incorrect: MEDIAN calculates the median of the entire score range without filtering for Ward B.

**Exam clue / memory trick:** The criteria range and the average range may be different.

**Clinical or academic reference:** [Direct source](https://support.microsoft.com/en-us/excel/functions/averageif-function) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q068. A vendor proposes a new EHR module that meets administrative reporting specifications. Which additional procurement evaluation best checks whether it fits bedside nursing work?

**Question ID:** ETH-M01-068 | **Difficulty:** Medium | **Topic:** Health IT procurement | **Priority:** Important (editorial)

- **A.** Select solely on the visual appearance of sales slides
- **B.** Assume the reporting features meet every clinical requirement
- **C.** Exclude nurses from workflow evaluation
- **D.** Review representative clinical tasks with frontline nursing users before selection

<details><summary>Answer and explanation</summary>

**Correct: D. Review representative clinical tasks with frontline nursing users before selection**

- **A.** Incorrect: Sales slides do not establish how a module works in clinical practice.
- **B.** Incorrect: Administrative reporting and bedside nursing workflows have different requirements.
- **C.** Incorrect: Excluding nurses can leave important everyday care requirements unidentified.
- **D.** Correct: Frontline users performing representative bedside tasks can help detect workflow, safety and usability problems before selection.

**Exam clue / memory trick:** Evaluate clinical workflow fit before technology procurement.

**Clinical or academic reference:** [Direct source](https://healthit.gov/clinical-quality-and-safety/safer-guides/) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q069. Which ethical approach primarily examines the consequences of alternative actions when judging which action is preferable?

**Question ID:** ETH-M01-077 | **Difficulty:** Easy | **Topic:** Ethical reasoning | **Priority:** Important (editorial)

- **A.** Virtue ethics
- **B.** Formal legal registration
- **C.** Deontology
- **D.** Consequentialism

<details><summary>Answer and explanation</summary>

**Correct: D. Consequentialism**

- **A.** Incorrect: Virtue ethics focuses on character and dispositions.
- **B.** Incorrect: Legal registration is a professional authorization process rather than an ethical theory.
- **C.** Incorrect: Deontology emphasizes duties and moral rules.
- **D.** Correct: Consequentialism evaluates the possible outcomes of actions and places consequences at the center of ethical judgment.

**Exam clue / memory trick:** Consequences focus = consequentialist reasoning.

**Clinical or academic reference:** [Direct source](https://openstax.org/books/fundamentals-nursing/pages/16-2-ethics-in-nursing-practice) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q070. Which network security control restricts traffic between network segments according to configured rules?

**Question ID:** ETH-M01-049 | **Difficulty:** Easy | **Topic:** Cybersecurity | **Priority:** Important (editorial)

- **A.** Keyboard
- **B.** Monitor
- **C.** Spreadsheet filter
- **D.** Firewall

<details><summary>Answer and explanation</summary>

**Correct: D. Firewall**

- **A.** Incorrect: A keyboard is an input device.
- **B.** Incorrect: A monitor displays visual output without applying network traffic rules.
- **C.** Incorrect: A spreadsheet filter controls display of worksheet rows rather than network packets.
- **D.** Correct: A firewall permits or denies network communications according to configured security rules.

**Exam clue / memory trick:** Network boundary policy = firewall.

**Clinical or academic reference:** [Direct source](https://csrc.nist.gov/glossary/term/firewall) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q071. Which feature helps assistive technology pronounce text using the appropriate language rules?

**Question ID:** ETH-M01-103 | **Difficulty:** Easy | **Topic:** Accessible digital systems | **Priority:** Important (editorial)

- **A.** Correct programmatic language identification
- **B.** A larger mouse cursor
- **C.** An unrelated watermark
- **D.** Additional empty rows

<details><summary>Answer and explanation</summary>

**Correct: A. Correct programmatic language identification**

- **A.** Correct: Programmatic language identification can help screen readers use suitable pronunciation rules.
- **B.** Incorrect: Cursor size concerns visual pointing rather than language metadata.
- **C.** Incorrect: A watermark may provide a visual ownership cue, but it does not identify the content language.
- **D.** Incorrect: Empty rows change layout rather than identify language.

**Exam clue / memory trick:** Declare the language of the content.

**Clinical or academic reference:** [Direct source](https://www.w3.org/WAI/fundamentals/accessibility-principles/) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q072. Which FHIR R4 resource is intended to represent a healthcare-related organization such as a hospital?

**Question ID:** ETH-M01-032 | **Difficulty:** Easy | **Topic:** FHIR resources | **Priority:** Important (editorial)

- **A.** Observation
- **B.** Patient
- **C.** CarePlan
- **D.** Organization

<details><summary>Answer and explanation</summary>

**Correct: D. Organization**

- **A.** Incorrect: Observation represents measurements or findings.
- **B.** Incorrect: Patient represents a person receiving care.
- **C.** Incorrect: CarePlan describes intended care activities.
- **D.** Correct: Organization describes the identity of an institution or organized group.

**Exam clue / memory trick:** Organization institution, Location actual place.

**Clinical or academic reference:** [Direct source](https://www.hl7.org/fhir/R4/valueset-resource-types.html) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q073. In a hypothetical data-protection arrangement subject to enacted section 8(10) of the DPDP Act, a hospital provides no method for people to raise processing grievances. Which statutory requirement is missing?

**Question ID:** ETH-M01-040 | **Difficulty:** Medium | **Topic:** Data protection law | **Priority:** Important (editorial)

- **A.** A department for unrelated clinical device sales
- **B.** An effective grievance-redress mechanism
- **C.** A published list of all patient diagnoses
- **D.** A mandatory paid subscription for every patient

<details><summary>Answer and explanation</summary>

**Correct: B. An effective grievance-redress mechanism**

- **A.** Incorrect: A clinical sales department is not a mechanism for receiving and resolving personal-data grievances.
- **B.** Correct: Enacted section 8(10) specifies an effective mechanism to redress Data Principal grievances.
- **C.** Incorrect: Disclosing diagnoses may violate privacy and is not grievance redress.
- **D.** Incorrect: A paid subscription is not the stated requirement for grievance resolution.

**Exam clue / memory trick:** Data-related grievances require an effective redress mechanism.

**Clinical or academic reference:** [Direct source](https://www.indiacode.nic.in/bitstream/123456789/22037/1/a2023-22.pdf) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q074. A report of possible unsafe care contains identifying patient information. The nurse must raise the concern through an appropriate internal route. Which approach best addresses both professional advocacy and confidentiality?

**Question ID:** ETH-M01-096 | **Difficulty:** Difficult | **Topic:** Ethical governance | **Priority:** Important (editorial)

- **A.** Send the report to unrelated people to maximize its visibility
- **B.** Post the entire record publicly before the concern is evaluated
- **C.** Report the necessary facts through the authorized channel with access limited to appropriate recipients
- **D.** Suppress all reporting because confidentiality always overrides patient safety

<details><summary>Answer and explanation</summary>

**Correct: C. Report the necessary facts through the authorized channel with access limited to appropriate recipients**

- **A.** Incorrect: Sharing with unrelated people goes beyond the legitimate reporting need.
- **B.** Incorrect: Public disclosure of the entire record compromises patient privacy.
- **C.** Correct: Use the authorized safety channel to share necessary information for evaluating the concern while limiting unnecessary disclosure. Follow applicable legal and reporting duties.
- **D.** Incorrect: Confidentiality does not categorically prohibit appropriate authorized safety reporting.

**Exam clue / memory trick:** Speak up through an appropriate route with proportionate information.

**Clinical or academic reference:** [Direct source](https://www.icn.ch/sites/default/files/2024-12/ICN_Code-of-Ethics_EN_Web.pdf) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q075. Assuming enacted DPDP section 6(6) applies, a patient withdraws consent for an optional digital service. The provider's contractor continues the same consent-based processing and no independent legal authority to continue exists. Which response matches the provision?

**Question ID:** ETH-M01-047 | **Difficulty:** Difficult | **Topic:** Data protection law | **Priority:** Important (editorial)

- **A.** The fiduciary must arrange for both itself and its processor to stop within a reasonable time
- **B.** The contractor may continue solely because processing began before withdrawal
- **C.** Only the fiduciary must stop while the processor may continue indefinitely
- **D.** Withdrawal is ineffective until the contractor agrees

<details><summary>Answer and explanation</summary>

**Correct: A. The fiduciary must arrange for both itself and its processor to stop within a reasonable time**

- **A.** Correct: Enacted section 6(6) requires the fiduciary to stop processing within a reasonable time and cause its processor to stop, unless law authorizes or requires continued processing.
- **B.** Incorrect: Earlier lawful processing does not justify indefinite future use after consent is withdrawn.
- **C.** Incorrect: Ignoring continued processing by the contractor does not meet the fiduciary's stated responsibility.
- **D.** Incorrect: Contractor agreement is not described as a condition of statutory withdrawal.

**Exam clue / memory trick:** Withdrawal affects continuing processing, including processors.

**Clinical or academic reference:** [Direct source](https://www.indiacode.nic.in/bitstream/123456789/22037/1/a2023-22.pdf) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q076. In FHIR R4, which resource represents a physical place at which healthcare services may be delivered?

**Question ID:** ETH-M01-031 | **Difficulty:** Easy | **Topic:** FHIR resources | **Priority:** Important (editorial)

- **A.** Location
- **B.** DeviceRequest
- **C.** Goal
- **D.** Practitioner

<details><summary>Answer and explanation</summary>

**Correct: A. Location**

- **A.** Correct: Location can describe a room, ward, clinic or other physical place of service.
- **B.** Incorrect: DeviceRequest represents a request for device supply or use.
- **C.** Incorrect: Goal represents an intended outcome.
- **D.** Incorrect: Practitioner represents a healthcare professional.

**Exam clue / memory trick:** A service location and a care provider are separate entities.

**Clinical or academic reference:** [Direct source](https://www.hl7.org/fhir/R4/valueset-resource-types.html) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q077. An authorized electronic care record needs to represent an intended set of future healthcare activities for a person rather than a single completed procedure. Which FHIR R4 resource fits this representation?

**Question ID:** ETH-M01-042 | **Difficulty:** Medium | **Topic:** FHIR care coordination | **Priority:** Important (editorial)

- **A.** Encounter
- **B.** DiagnosticReport
- **C.** CarePlan
- **D.** Procedure

<details><summary>Answer and explanation</summary>

**Correct: C. CarePlan**

- **A.** Incorrect: Encounter represents a healthcare interaction.
- **B.** Incorrect: DiagnosticReport organizes findings and related observations from diagnostic tests.
- **C.** Correct: CarePlan describes a structured patient-specific plan for intended care.
- **D.** Incorrect: Procedure represents an action performed or being performed rather than a complete intended care plan.

**Exam clue / memory trick:** Distinguish planned care activities from performed events.

**Clinical or academic reference:** [Direct source](https://www.hl7.org/fhir/R4/valueset-resource-types.html) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q078. An institution obstructs an inspection by an inspection body lawfully authorized under enacted section 19(1)(c) of the 2023 nursing commission Act. Which statement matches that section's proviso?

**Question ID:** ETH-M01-036 | **Difficulty:** Medium | **Topic:** Nursing regulation | **Priority:** Important (editorial)

- **A.** It must allow the authorized body access for the inspection
- **B.** Access is always optional if the institution is privately owned
- **C.** Only the institution's own staff may carry out every inspection
- **D.** Inspection authority depends on student consent

<details><summary>Answer and explanation</summary>

**Correct: A. It must allow the authorized body access for the inspection**

- **A.** Correct: The proviso of enacted section 19(1)(c) requires access for the authorized inspection body.
- **B.** Incorrect: Private ownership does not remove the specified duty to permit inspection.
- **C.** Incorrect: The enacted law allows authorized external inspection arrangements.
- **D.** Incorrect: Institutional inspection authority is not defined by student consent.

**Exam clue / memory trick:** Distinguish inspection authority from the institution's duty to provide access.

**Clinical or academic reference:** [Direct source](https://upload.indiacode.nic.in/view-casepdf?id=AC_CEN_12_13_00025_202326_1710407531189&type=act) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q079. A hospital requires an adult outpatient to buy an ordinary prescribed medicine only from its own pharmacy, although an equivalent legitimate outside source is available and no specific safety restriction applies. What does the 2021 charter support?

**Question ID:** ETH-M01-082 | **Difficulty:** Medium | **Topic:** Indian patient charter | **Priority:** Important (editorial)

- **A.** Mandatory purchase exclusively at the highest-priced hospital counter
- **B.** Changing the prescription without clinical authorization to match hospital stock
- **C.** The patient's choice of an appropriate medicine source rather than compulsory hospital purchase
- **D.** Refusal of all future clinical appointments if the patient uses another pharmacy

<details><summary>Answer and explanation</summary>

**Correct: C. The patient's choice of an appropriate medicine source rather than compulsory hospital purchase**

- **A.** Incorrect: Higher prices or hospital ownership do not by themselves justify compulsory purchasing.
- **B.** Incorrect: Prescription changes are within the authorized clinician's scope and should not be made arbitrarily to match stock.
- **C.** Correct: The charter recognizes the patient's choice of an appropriate medicine source. Verify equivalent authorized medicines and maintain safe care.
- **D.** Incorrect: Refusing future care to force a particular purchase may be inappropriate coercion.

**Exam clue / memory trick:** Choice of source does not mean unverified or inappropriate medicines.

**Clinical or academic reference:** [Direct source](https://clinicalestablishments.mohfw.gov.in/sites/default/files/2023-06/3181.pdf) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q080. Which activity best illustrates a nurse's ethical responsibility toward novice colleagues?

**Question ID:** ETH-M01-003 | **Difficulty:** Easy | **Topic:** Professional development | **Priority:** Important (editorial)

- **A.** Offer constructive feedback and supervised learning support
- **B.** Permit independent high-risk practice without competence checks
- **C.** Withhold useful knowledge to maintain seniority
- **D.** Discuss their mistakes publicly for embarrassment

<details><summary>Answer and explanation</summary>

**Correct: A. Offer constructive feedback and supervised learning support**

- **A.** Correct: Mentoring allows novice nurses to develop knowledge and safe clinical judgment.
- **B.** Incorrect: Allowing independent high-risk care without checking competence increases risk to patients.
- **C.** Incorrect: Withholding useful knowledge harms professional development and teamwork.
- **D.** Incorrect: Public humiliation does not create a safe learning environment.

**Exam clue / memory trick:** Mentorship should be supportive and accountable.

**Clinical or academic reference:** [Direct source](https://www.icn.ch/sites/default/files/2024-12/ICN_Code-of-Ethics_EN_Web.pdf) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

## Practice block 5 (20 questions)

### Q081. An approved model detects 18 of 20 confirmed cases in Group X and 18 of 40 confirmed cases in Group Y under the same evaluation protocol. What is the most defensible conclusion about sensitivity?

**Question ID:** ETH-M01-069 | **Difficulty:** Difficult | **Topic:** AI performance interpretation | **Priority:** Important (editorial)

- **A.** Group X sensitivity is 90% and Group Y sensitivity is 45%, warranting review of the disparity
- **B.** Both groups have 90% sensitivity because true-positive totals match
- **C.** Both groups have 45% sensitivity because Group Y has more cases
- **D.** Sensitivity cannot be compared because the numerator is equal

<details><summary>Answer and explanation</summary>

**Correct: A. Group X sensitivity is 90% and Group Y sensitivity is 45%, warranting review of the disparity**

- **A.** Correct: Sensitivity is true positives divided by all actual positive cases. X: 18/20 = 90%; Y: 18/40 = 45%. Review the disparity while also assessing sampling uncertainty and clinical context.
- **B.** Incorrect: Equal numerators with unequal denominators do not produce equal rates.
- **C.** Incorrect: Group Y's denominator cannot be used for Group X.
- **D.** Incorrect: Both actual-positive denominators are known, so each sensitivity estimate can be calculated.

**Exam clue / memory trick:** Use actual-positive denominators for sensitivity.

**Clinical or academic reference:** [Direct source](https://www.fda.gov/media/153486/download) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q082. What is the term for establishing a person's identity from records previously treated as de-identified?

**Question ID:** ETH-M01-059 | **Difficulty:** Easy | **Topic:** Data privacy | **Priority:** Important (editorial)

- **A.** Database normalization
- **B.** Re-identification
- **C.** Data compression
- **D.** Data visualization

<details><summary>Answer and explanation</summary>

**Correct: B. Re-identification**

- **A.** Incorrect: Normalization manages redundancy in database structure.
- **B.** Correct: Re-identification links previously de-identified information back to an identifiable person.
- **C.** Incorrect: Compression reduces storage size.
- **D.** Incorrect: Visualization presents data in graphical form.

**Exam clue / memory trick:** Removing names alone does not prove zero identification risk.

**Clinical or academic reference:** [Direct source](https://csrc.nist.gov/pubs/sp/800/188/final) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q083. Several nurses from different hospitals identify a common occupational safety concern that cannot be addressed through one hospital alone. Which collective action best reflects the ICN Code's role for professional nursing associations?

**Question ID:** ETH-M01-087 | **Difficulty:** Medium | **Topic:** Professional associations | **Priority:** Important (editorial)

- **A.** Publish individual staff medical records without approval
- **B.** Coordinate evidence-informed advocacy for safer working conditions through appropriate professional channels
- **C.** Create a private rule that binds every hospital without legal authority
- **D.** Ignore the concern because only international agencies may address it

<details><summary>Answer and explanation</summary>

**Correct: B. Coordinate evidence-informed advocacy for safer working conditions through appropriate professional channels**

- **A.** Incorrect: Disclosing individual staff medical records creates privacy risks and is not necessary for collective advocacy.
- **B.** Correct: Professional associations can support solidarity and collective, evidence-informed advocacy for safer working conditions, in keeping with the ICN role.
- **C.** Incorrect: Advocacy does not automatically create legally binding private rules.
- **D.** Incorrect: Common professional concerns can be addressed through collective professional action rather than exclusively through an international agency.

**Exam clue / memory trick:** Professional association collective advocacy supports safe work.

**Clinical or academic reference:** [Direct source](https://www.icn.ch/sites/default/files/2024-12/ICN_Code-of-Ethics_EN_Web.pdf) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q084. What responsibility does the 2021 clinical-establishment patient charter explicitly place on patients in their conduct toward healthcare workers?

**Question ID:** ETH-M01-075 | **Difficulty:** Easy | **Topic:** Indian patient charter | **Priority:** Important (editorial)

- **A.** Approve changes to clinical staffing ratios
- **B.** Assign duties to nurses independently
- **C.** Respect the dignity of healthcare staff and avoid violence
- **D.** Publish other patients' records

<details><summary>Answer and explanation</summary>

**Correct: C. Respect the dignity of healthcare staff and avoid violence**

- **A.** Incorrect: Approving staffing ratios is not one of the stated patient responsibilities.
- **B.** Incorrect: Nursing assignments are managed through appropriate governance and clinical competence arrangements.
- **C.** Correct: The charter places responsibility on patients to respect the dignity of doctors and other healthcare staff and avoid violence.
- **D.** Incorrect: Publishing other patients' records is not an authorized patient responsibility.

**Exam clue / memory trick:** Rights come with respectful conduct responsibilities.

**Clinical or academic reference:** [Direct source](https://clinicalestablishments.mohfw.gov.in/sites/default/files/2023-06/3181.pdf) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q085. According to the updated 2021 clinical-establishment patient charter, what type of bill should a patient be able to obtain?

**Question ID:** ETH-M01-074 | **Difficulty:** Easy | **Topic:** Indian patient charter | **Priority:** Important (editorial)

- **A.** Only an unsigned total written on scrap paper
- **B.** Only a staff duty roster
- **C.** An itemized bill
- **D.** Only a card-payment receipt showing the transaction ID

<details><summary>Answer and explanation</summary>

**Correct: C. An itemized bill**

- **A.** Incorrect: An unsigned total does not provide a breakdown of charges.
- **B.** Incorrect: A staff roster is not a billing record.
- **C.** Correct: An itemized bill lists individual services and charges so patients can understand their costs.
- **D.** Incorrect: A payment receipt may document a transaction without detailing service charges.

**Exam clue / memory trick:** Detailed bill means item-wise charges.

**Clinical or academic reference:** [Direct source](https://clinicalestablishments.mohfw.gov.in/sites/default/files/2023-06/3181.pdf) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q086. Assuming enacted DPDP section 7(g) applies, a health authority needs certain personal information specifically to provide medical services during a confirmed disease outbreak. Which interpretation of the stated legitimate-use provision is most defensible?

**Question ID:** ETH-M01-022-R1 | **Difficulty:** Difficult | **Topic:** Data protection law | **Priority:** Important (editorial)

- **A.** All personal information may be publicly released for any purpose during an outbreak
- **B.** Necessary processing for outbreak-related health services is a specified purpose, not unlimited permission for unrelated use
- **C.** No outbreak-related processing is mentioned in section 7
- **D.** The provision authorizes permanent marketing lists based on outbreak attendance

<details><summary>Answer and explanation</summary>

**Correct: B. Necessary processing for outbreak-related health services is a specified purpose, not unlimited permission for unrelated use**

- **A.** Incorrect: The provision does not authorize unrestricted public release of personal data.
- **B.** Correct: Enacted section 7(g) includes measures for treatment or health services during an epidemic, outbreak, or other public health threat as a specified legitimate use. Unrelated secondary uses are not automatically authorized.
- **C.** Incorrect: Outbreak response is explicitly addressed by the stated provision.
- **D.** Incorrect: Marketing databases are unrelated to providing outbreak-related health services.

**Exam clue / memory trick:** Distinguish legitimate health-service purpose from unrestricted secondary use.

**Clinical or academic reference:** [Direct source](https://www.indiacode.nic.in/bitstream/123456789/22037/1/a2023-22.pdf) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q087. A nursing analytics table contains a fixed column for encounter identifier, date and numeric duration. Which data category best describes this organized tabular content?

**Question ID:** ETH-M01-097 | **Difficulty:** Easy | **Topic:** Data representation | **Priority:** Important (editorial)

- **A.** Unrelated raw audio
- **B.** Unformatted handwritten narrative
- **C.** Physical examination equipment
- **D.** Structured data

<details><summary>Answer and explanation</summary>

**Correct: D. Structured data**

- **A.** Incorrect: Raw audio is generally unstructured content rather than a defined table.
- **B.** Incorrect: Free handwritten narrative differs from fixed tabular fields.
- **C.** Incorrect: Equipment is a physical object, not the described data category.
- **D.** Correct: Defined rows and consistent columns illustrate structured data and can make organized queries easier.

**Exam clue / memory trick:** Defined schema and tabular fields = structured data.

**Clinical or academic reference:** [Direct source](https://openstax.org/books/foundations-information-systems/pages/3-1-data-types-database-management-systems-and-tools-for-managing-data) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q088. A patient using a wheelchair cannot reach the designated feedback terminal because its controls are mounted too high. What is the best institutional response?

**Question ID:** ETH-M01-011 | **Difficulty:** Medium | **Topic:** Patient rights | **Priority:** Important (editorial)

- **A.** Ask the patient to submit feedback through a stranger
- **B.** Provide an accessible feedback mechanism and address the physical barrier
- **C.** Record the inaccessible terminal as sufficient provision
- **D.** Exclude patients who cannot use that terminal

<details><summary>Answer and explanation</summary>

**Correct: B. Provide an accessible feedback mechanism and address the physical barrier**

- **A.** Incorrect: Dependence on a stranger can compromise privacy and autonomy.
- **B.** Correct: An accessible alternative enables immediate participation, while correcting the design barrier supports equitable access.
- **C.** Incorrect: The presence of a terminal alone does not demonstrate effective access.
- **D.** Incorrect: Exclusion based on disability is inequitable.

**Exam clue / memory trick:** Equal access may require appropriate accommodation.

**Clinical or academic reference:** [Direct source](https://www.who.int/publications/i/item/9789240093249) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q089. A proposed clinical AI system is highly accurate in a retrospective dataset, but clinicians cannot find clear documented instructions on when its output should not be used or what to do if an unexpected failure occurs. Which governance requirement is most important before routine use?

**Question ID:** ETH-M01-072 | **Difficulty:** Difficult | **Topic:** Responsible AI governance | **Priority:** Important (editorial)

- **A.** Hide limitations to avoid reducing staff confidence
- **B.** Permit each individual user to invent a separate failure pathway
- **C.** Provide clear user-facing limits, failure handling and accountable escalation arrangements
- **D.** Use accuracy alone to replace all implementation safeguards

<details><summary>Answer and explanation</summary>

**Correct: C. Provide clear user-facing limits, failure handling and accountable escalation arrangements**

- **A.** Incorrect: Concealing limitations undermines informed reliance on the system.
- **B.** Incorrect: Individual improvised failure pathways can increase inconsistency and safety risks.
- **C.** Correct: Safe deployment requires clear intended-use limits, instructions for unexpected failures and accountable escalation arrangements. Retrospective performance alone does not establish safe routine use.
- **D.** Incorrect: Accuracy is one part of statistical performance, whereas safe failure handling and clinical governance are separate requirements.

**Exam clue / memory trick:** Successful model evaluation does not replace safe-use instructions.

**Clinical or academic reference:** [Direct source](https://www.who.int/publications/i/item/9789240029200) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q090. Two departments disagree about who is authorized to correct a shared equipment-status field. What governance improvement most directly resolves the recurring ambiguity?

**Question ID:** ETH-M01-113 | **Difficulty:** Medium | **Topic:** Data governance | **Priority:** Important (editorial)

- **A.** Remove all correction possibilities even when a genuine error exists
- **B.** Allow anyone to alter the field without records
- **C.** Resolve each disagreement through an undocumented password share
- **D.** Assign an accountable data owner and document authorized correction responsibilities

<details><summary>Answer and explanation</summary>

**Correct: D. Assign an accountable data owner and document authorized correction responsibilities**

- **A.** Incorrect: Refusing to correct genuine errors preserves inaccurate operational data.
- **B.** Incorrect: Unlimited unrecorded alterations create integrity risks.
- **C.** Incorrect: Password sharing compromises accountability and access security.
- **D.** Correct: A named accountable data owner, documented correction roles and escalation routes support consistent data stewardship.

**Exam clue / memory trick:** Clear ownership and authorized correction routes support governance.

**Clinical or academic reference:** [Direct source](https://openstax.org/books/foundations-information-systems/pages/2-1-practices-and-frameworks-for-data-management) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q091. A proposed nursing college has adequate classrooms but no evidence that sufficient hospital-based clinical facilities will be provided within the proposal's stated time. Which enacted section 22 criterion remains unsupported?

**Question ID:** ETH-M01-037 | **Difficulty:** Medium | **Topic:** Nursing regulation | **Priority:** Important (editorial)

- **A.** The college's preferred dress code
- **B.** The personal preferences of the building architect
- **C.** The institution's advertising expenditure
- **D.** Adequacy and timely provision of hospital facilities

<details><summary>Answer and explanation</summary>

**Correct: D. Adequacy and timely provision of hospital facilities**

- **A.** Incorrect: A dress code does not establish clinical learning facilities.
- **B.** Incorrect: Architectural preferences are not the specified educational criterion.
- **C.** Incorrect: Advertising expenditure does not establish hospital capacity or clinical placements.
- **D.** Correct: Enacted section 22(c) requires assessment of adequate hospital facilities already provided or to be provided within the stipulated time.

**Exam clue / memory trick:** Classroom resources and hospital training facilities require separate assessment.

**Clinical or academic reference:** [Direct source](https://upload.indiacode.nic.in/view-casepdf?id=AC_CEN_12_13_00025_202326_1710407531189&type=act) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q092. Which FHIR R4 resource represents a desired health outcome that a care team aims to achieve?

**Question ID:** ETH-M01-033 | **Difficulty:** Easy | **Topic:** FHIR resources | **Priority:** Important (editorial)

- **A.** ImagingStudy
- **B.** Specimen
- **C.** AuditEvent
- **D.** Goal

<details><summary>Answer and explanation</summary>

**Correct: D. Goal**

- **A.** Incorrect: ImagingStudy describes the structure of a diagnostic imaging study.
- **B.** Incorrect: Specimen represents sample information.
- **C.** Incorrect: AuditEvent represents a security or audit-related event.
- **D.** Correct: Goal records an intended objective, such as an expected functional recovery outcome.

**Exam clue / memory trick:** Represent a desired outcome with Goal.

**Clinical or academic reference:** [Direct source](https://www.hl7.org/fhir/R4/valueset-resource-types.html) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q093. According to the enacted wording of section 6(9) of the DPDP Act, 2023, with which body must a Consent Manager be registered?

**Question ID:** ETH-M01-029 | **Difficulty:** Easy | **Topic:** Data protection law | **Priority:** Important (editorial)

- **A.** Data Protection Board of India
- **B.** Indian Nursing Council
- **C.** District hospital pharmacy committee
- **D.** Medical equipment purchase committee

<details><summary>Answer and explanation</summary>

**Correct: A. Data Protection Board of India**

- **A.** Correct: Enacted section 6(9) specifies registration with the Data Protection Board of India. The commencement of that provision must be checked separately.
- **B.** Incorrect: The nursing education regulator is not the specified registration body for Consent Managers.
- **C.** Incorrect: A pharmacy committee manages medicines governance, not statutory registration of data-related intermediaries.
- **D.** Incorrect: A purchasing committee handles procurement rather than statutory Consent Manager registration.

**Exam clue / memory trick:** The enacted law specifies registration with the Data Protection Board.

**Clinical or academic reference:** [Direct source](https://www.indiacode.nic.in/bitstream/123456789/22037/1/a2023-22.pdf) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q094. A policy committee considers whether aggregate benefits of a program are achieved by placing disproportionate burdens on a vulnerable minority. Which ethical perspective directly encourages examining the effects of power and systemic disadvantage?

**Question ID:** ETH-M01-089 | **Difficulty:** Medium | **Topic:** Ethical reasoning | **Priority:** Important (editorial)

- **A.** Document formatting conventions
- **B.** Only numerical output maximization regardless of distribution
- **C.** Hardware asset accounting
- **D.** Social justice-informed feminist ethics

<details><summary>Answer and explanation</summary>

**Correct: D. Social justice-informed feminist ethics**

- **A.** Incorrect: Document formatting does not address the ethical distribution of benefits and burdens.
- **B.** Incorrect: Maximizing a total without considering distribution can overlook unequal burdens.
- **C.** Incorrect: Hardware accounting concerns financial tracking rather than social justice.
- **D.** Correct: Social justice-informed feminist ethics examines power differences, structural inequity and the experiences of marginalized groups.

**Exam clue / memory trick:** Ethics can examine distribution of burdens and power.

**Clinical or academic reference:** [Direct source](https://openstax.org/books/fundamentals-nursing/pages/16-2-ethics-in-nursing-practice) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q095. Which category best describes a free-text narrative not organized into predefined fields for each clinical observation?

**Question ID:** ETH-M01-098 | **Difficulty:** Easy | **Topic:** Data representation | **Priority:** Important (editorial)

- **A.** Unstructured data
- **B.** Network configuration hardware
- **C.** Fixed numerical table
- **D.** Mandatory relational keys

<details><summary>Answer and explanation</summary>

**Correct: A. Unstructured data**

- **A.** Correct: A narrative can contain free text without a predefined structured schema, making systematic extraction more complex.
- **B.** Incorrect: Network hardware is a physical component rather than a narrative data type.
- **C.** Incorrect: A fixed numerical table illustrates structured data.
- **D.** Incorrect: Relational keys define links between structured tables.

**Exam clue / memory trick:** Narrative text without predefined fields is unstructured.

**Clinical or academic reference:** [Direct source](https://openstax.org/books/foundations-information-systems/pages/3-1-data-types-database-management-systems-and-tools-for-managing-data) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q096. A hospital says it will convert paper medical records into digital files and assumes the 2021 National Council charter contains no guidance about patient consent to that process. Which statement reflects the charter's wording without making a broader claim about every legal regime?

**Question ID:** ETH-M01-095 | **Difficulty:** Difficult | **Topic:** Indian patient charter | **Priority:** Important (editorial)

- **A.** The charter specifies obtaining informed patient consent before digitization of medical records
- **B.** The charter prohibits all digitization of records
- **C.** The charter replaces all other statutory and regulatory data-processing rules
- **D.** The charter states that digital records must always be published online

<details><summary>Answer and explanation</summary>

**Correct: A. The charter specifies obtaining informed patient consent before digitization of medical records**

- **A.** Correct: The 2021 charter includes an informed-consent provision before digitization of records. Operational applicability and other relevant legal requirements must be assessed separately.
- **B.** Incorrect: The charter does not prohibit all digitization.
- **C.** Incorrect: The charter should not be treated as a universal replacement for every applicable law.
- **D.** Incorrect: The charter does not require public online publication, which may breach confidentiality.

**Exam clue / memory trick:** Question tests the expressly stated charter provision, not all current law.

**Clinical or academic reference:** [Direct source](https://clinicalestablishments.mohfw.gov.in/sites/default/files/2023-06/3181.pdf) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q097. A capable patient signs an elective consent form while privately reporting pressure from another person. What should the nurse recognize about the signature?

**Question ID:** ETH-M01-088 | **Difficulty:** Medium | **Topic:** Legal and ethical care | **Priority:** Important (editorial)

- **A.** A signed form always proves free choice regardless of coercion
- **B.** Pressure can be ignored if treatment is scheduled
- **C.** A signature alone does not establish voluntary informed consent
- **D.** Another person's preferences automatically override the capable patient's choice

<details><summary>Answer and explanation</summary>

**Correct: C. A signature alone does not establish voluntary informed consent**

- **A.** Incorrect: A signature records documentation but does not exclude coercion.
- **B.** Incorrect: The convenience of a scheduled procedure does not replace voluntary consent.
- **C.** Correct: Voluntariness is a key element of consent. Privately assess the concern about pressure and escalate appropriately.
- **D.** Incorrect: The capable patient's decision-making authority does not automatically transfer to another person.

**Exam clue / memory trick:** Informed consent requires voluntariness, not just paperwork.

**Clinical or academic reference:** [Direct source](https://openstax.org/books/fundamentals-nursing/pages/16-3-legal-dimensions-of-care) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q098. An engineer needs to record who contributed to creating a clinical resource and the activity that led to its current state. Which FHIR R4 resource directly addresses this origin and derivation information?

**Question ID:** ETH-M01-043 | **Difficulty:** Medium | **Topic:** FHIR accountability | **Priority:** Important (editorial)

- **A.** Appointment
- **B.** Location
- **C.** Provenance
- **D.** Coverage

<details><summary>Answer and explanation</summary>

**Correct: C. Provenance**

- **A.** Incorrect: Appointment describes a scheduled service interaction.
- **B.** Incorrect: Location describes a physical place.
- **C.** Correct: Provenance supports traceability of resource origin, participating agents and relevant creation or update activities.
- **D.** Incorrect: Coverage represents insurance or payment coverage information.

**Exam clue / memory trick:** Provenance tells how data came into existence.

**Clinical or academic reference:** [Direct source](https://www.hl7.org/fhir/R4/valueset-resource-types.html) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q099. A nurse is nearing the end of an assigned shift, but the receiving nurse has not arrived and patients still need care. What is the most appropriate professional action rather than leaving without an arranged transfer of responsibility?

**Question ID:** ETH-M01-090 | **Difficulty:** Medium | **Topic:** Ethical practice | **Priority:** Important (editorial)

- **A.** Notify the responsible supervisor and arrange safe continuity and handover
- **B.** Delete pending duties so that no handover is required
- **C.** Leave without telling anyone because the scheduled shift has ended
- **D.** Ask an unrelated visitor to assume nursing responsibility

<details><summary>Answer and explanation</summary>

**Correct: A. Notify the responsible supervisor and arrange safe continuity and handover**

- **A.** Correct: Ensuring a safe handover and notifying the supervisor about the staffing gap reduces the risk of abandonment. Appropriate workload and occupational support are also management responsibilities.
- **B.** Incorrect: Deleting pending duties is unsafe and misleading.
- **C.** Incorrect: Leaving without communication can interrupt essential care.
- **D.** Incorrect: An unrelated visitor cannot automatically assume qualified nursing responsibilities.

**Exam clue / memory trick:** End of schedule does not by itself transfer care responsibility.

**Clinical or academic reference:** [Direct source](https://openstax.org/books/fundamentals-nursing/pages/16-2-ethics-in-nursing-practice) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q100. Which digital document binds a named entity to a public key through a trusted certification authority?

**Question ID:** ETH-M01-060 | **Difficulty:** Easy | **Topic:** Cybersecurity | **Priority:** Important (editorial)

- **A.** Plain-text note
- **B.** Digital certificate
- **C.** Screen capture
- **D.** Spreadsheet worksheet

<details><summary>Answer and explanation</summary>

**Correct: B. Digital certificate**

- **A.** Incorrect: An ordinary plain-text note is not a certification-authority-signed document.
- **B.** Correct: A digital certificate binds an identifier to a public key through signed information from the issuing authority.
- **C.** Incorrect: A screen capture is visual evidence but does not establish a trusted identity-key binding.
- **D.** Incorrect: A spreadsheet supports calculation and tabular information rather than trusted certification.

**Exam clue / memory trick:** Certificate binds identity to its public key.

**Clinical or academic reference:** [Direct source](https://csrc.nist.gov/glossary/term/certificate) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

## Practice block 6 (20 questions)

### Q101. Which practice establishes organizational decision rights, roles and rules for how data are managed across a healthcare institution?

**Question ID:** ETH-M01-099 | **Difficulty:** Easy | **Topic:** Data governance | **Priority:** Important (editorial)

- **A.** Data governance
- **B.** Medication packaging
- **C.** Image brightness adjustment
- **D.** Monitor calibration

<details><summary>Answer and explanation</summary>

**Correct: A. Data governance**

- **A.** Correct: Data governance defines responsibilities, decision-making authority, and rules for data quality and use.
- **B.** Incorrect: Medicine packaging relates to medication supply and safety.
- **C.** Incorrect: Brightness changes display appearance rather than data management rules.
- **D.** Incorrect: Monitor calibration is a technical procedure for display accuracy.

**Exam clue / memory trick:** Governance defines who is responsible for data and decisions.

**Clinical or academic reference:** [Direct source](https://openstax.org/books/foundations-information-systems/pages/2-1-practices-and-frameworks-for-data-management) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q102. Which term addresses the permissions a successfully identified user has to perform particular actions inside an information system?

**Question ID:** ETH-M01-051 | **Difficulty:** Easy | **Topic:** Cybersecurity | **Priority:** Important (editorial)

- **A.** Data compression
- **B.** Digitization
- **C.** Resolution
- **D.** Authorization

<details><summary>Answer and explanation</summary>

**Correct: D. Authorization**

- **A.** Incorrect: Compression reduces storage size.
- **B.** Incorrect: Digitization converts information to a digital representation.
- **C.** Incorrect: Resolution may refer to image detail or problem resolution, depending on the context; it does not determine user permissions.
- **D.** Correct: Authorization determines which actions an authenticated user is allowed to perform.

**Exam clue / memory trick:** Authorization asks what can you do.

**Clinical or academic reference:** [Direct source](https://csrc.nist.gov/glossary/term/authorization) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q103. A rural telemedicine program is being planned across sites with different internet reliability and local staffing capabilities. Which planning activity best addresses these differences before launching?

**Question ID:** ETH-M01-111 | **Difficulty:** Medium | **Topic:** Telemedicine implementation | **Priority:** Important (editorial)

- **A.** Assess site-level readiness and design service pathways suited to local infrastructure and workforce
- **B.** Evaluate only the vendor's promotional material
- **C.** Use a single workflow without checking whether sites can support it
- **D.** Require patients to solve every connectivity problem themselves

<details><summary>Answer and explanation</summary>

**Correct: A. Assess site-level readiness and design service pathways suited to local infrastructure and workforce**

- **A.** Correct: Local readiness assessment can identify connectivity, staffing and care-workflow requirements. Adapting services to those needs helps maintain continuity.
- **B.** Incorrect: Vendor promotional materials do not establish local operational readiness.
- **C.** Incorrect: A single unchecked workflow may ignore site-level limitations.
- **D.** Incorrect: Transferring every technical burden to patients may create inequitable barriers.

**Exam clue / memory trick:** Telemedicine requires implementation readiness, not just software.

**Clinical or academic reference:** [Direct source](https://www.who.int/publications/i/item/9789240059184) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q104. A patient experiencing a hospital billing grievance asks how to contact the designated person for resolution. What should the establishment make accessible according to the updated 2021 charter?

**Question ID:** ETH-M01-084 | **Difficulty:** Medium | **Topic:** Indian patient charter | **Priority:** Important (editorial)

- **A.** Only an internal extension hidden from patients
- **B.** A blank feedback form with no way to contact anyone
- **C.** The private home numbers of every nurse
- **D.** The designated grievance officer's contact details in local language and English at a visible place

<details><summary>Answer and explanation</summary>

**Correct: D. The designated grievance officer's contact details in local language and English at a visible place**

- **A.** Incorrect: A contact hidden from patients makes grievance access ineffective.
- **B.** Incorrect: A blank form does not establish a way to reach the responsible person.
- **C.** Incorrect: Disclosing every nurse's private telephone number is unnecessary and inappropriate.
- **D.** Correct: The specified charter requires visible contact details for the designated grievance officer in the local language and English.

**Exam clue / memory trick:** Grievance process needs an accessible designated contact.

**Clinical or academic reference:** [Direct source](https://clinicalestablishments.mohfw.gov.in/sites/default/files/2023-06/3181.pdf) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q105. An approved file-transfer workflow produces a different checksum at the receiving end from the one generated before transmission. What should a nurse informatics reviewer do before using the file?

**Question ID:** ETH-M01-063 | **Difficulty:** Medium | **Topic:** Digital integrity | **Priority:** Important (editorial)

- **A.** Edit its data until the checksum appears familiar
- **B.** Assume integrity because the filename matches
- **C.** Use it as authoritative if its icon opens
- **D.** Treat the file as unverified and arrange integrity investigation or authorized retransmission

<details><summary>Answer and explanation</summary>

**Correct: D. Treat the file as unverified and arrange integrity investigation or authorized retransmission**

- **A.** Incorrect: Arbitrary editing may destroy evidence and make the file unsafe to use.
- **B.** Incorrect: A matching name does not establish matching file contents.
- **C.** Incorrect: Simply opening a file does not verify accuracy.
- **D.** Correct: A checksum mismatch may indicate alteration or a transfer issue. The file should not be treated as reliable until appropriately investigated or retransmitted and verified.

**Exam clue / memory trick:** Mismatch means investigate rather than assume.

**Clinical or academic reference:** [Direct source](https://csrc.nist.gov/glossary/term/checksum) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q106. A security monitoring system needs a structured record of an access-related event in the clinical information environment. Which FHIR R4 resource specifically represents such audit-relevant events?

**Question ID:** ETH-M01-044 | **Difficulty:** Medium | **Topic:** FHIR accountability | **Priority:** Important (editorial)

- **A.** FamilyMemberHistory
- **B.** NutritionOrder
- **C.** CommunicationRequest
- **D.** AuditEvent

<details><summary>Answer and explanation</summary>

**Correct: D. AuditEvent**

- **A.** Incorrect: FamilyMemberHistory represents a person's family health history.
- **B.** Incorrect: NutritionOrder describes a diet or feeding order.
- **C.** Incorrect: CommunicationRequest represents a request to communicate something, not a security audit record.
- **D.** Correct: AuditEvent can represent events relevant to security, privacy and operational auditing.

**Exam clue / memory trick:** AuditEvent logs event for accountability.

**Clinical or academic reference:** [Direct source](https://www.hl7.org/fhir/R4/valueset-resource-types.html) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q107. A portal passes an automated scan for contrast and label presence, but several users cannot complete a key task with keyboard navigation because focus becomes trapped in a dialog. What is the most defensible release decision?

**Question ID:** ETH-M01-117 | **Difficulty:** Difficult | **Topic:** Digital accessibility review | **Priority:** Important (editorial)

- **A.** Change only the colour contrast and leave keyboard behavior unchanged
- **B.** Treat the barrier as unresolved and validate the complete keyboard workflow after correction
- **C.** Declare full accessibility because every automated scan passed
- **D.** Tell users to avoid the only available workflow

<details><summary>Answer and explanation</summary>

**Correct: B. Treat the barrier as unresolved and validate the complete keyboard workflow after correction**

- **A.** Incorrect: Changing contrast cannot directly fix a keyboard focus trap.
- **B.** Correct: Automated scans perform limited checks. Failure to complete a genuine keyboard task is an important accessibility defect that requires correction and validation of the entire workflow.
- **C.** Incorrect: Passing automated tests does not guarantee successful real interaction.
- **D.** Incorrect: Avoiding the only available workflow excludes users rather than correcting the barrier.

**Exam clue / memory trick:** Accessibility requires functional interaction testing.

**Clinical or academic reference:** [Direct source](https://www.w3.org/WAI/test-evaluate/preliminary/) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q108. What is the term for an attribute such as a broad demographic field that may help distinguish a person when combined with other information, even without a name?

**Question ID:** ETH-M01-053 | **Difficulty:** Easy | **Topic:** Data privacy | **Priority:** Important (editorial)

- **A.** Display unit
- **B.** Quasi-identifier
- **C.** Formula operator
- **D.** Password hint

<details><summary>Answer and explanation</summary>

**Correct: B. Quasi-identifier**

- **A.** Incorrect: A display unit concerns presentation format.
- **B.** Correct: A quasi-identifier can contribute to identifying someone when combined with other information.
- **C.** Incorrect: A formula operator defines a calculation relationship.
- **D.** Incorrect: A password hint is a credential recovery aid rather than a demographic indirect identifier.

**Exam clue / memory trick:** Indirect attributes in combination can identify people.

**Clinical or academic reference:** [Direct source](https://csrc.nist.gov/glossary/term/quasi_identifier) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q109. Which function counts blank cells in an Excel range?

**Question ID:** ETH-M01-009 | **Difficulty:** Easy | **Topic:** Spreadsheet functions | **Priority:** Important (editorial)

- **A.** AVERAGE
- **B.** SUM
- **C.** MEDIAN
- **D.** COUNTBLANK

<details><summary>Answer and explanation</summary>

**Correct: D. COUNTBLANK**

- **A.** Incorrect: AVERAGE calculates an arithmetic mean.
- **B.** Incorrect: SUM returns a numerical total.
- **C.** Incorrect: MEDIAN calculates the middle of ordered numerical values.
- **D.** Correct: COUNTBLANK counts blank cells in the specified range. Cells with formulas returning empty text can also be counted.

**Exam clue / memory trick:** Do not confuse blank cells with zero values.

**Clinical or academic reference:** [Direct source](https://support.microsoft.com/en-us/excel/functions/countblank-function) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q110. Which term describes replacing direct personal identifiers with alternative codes to reduce immediate identification while a linkage may still exist?

**Question ID:** ETH-M01-052 | **Difficulty:** Easy | **Topic:** Data privacy | **Priority:** Important (editorial)

- **A.** Unrestricted publication
- **B.** Index sorting
- **C.** Pseudonymization
- **D.** Lossless compression

<details><summary>Answer and explanation</summary>

**Correct: C. Pseudonymization**

- **A.** Incorrect: Publication means sharing data rather than replacing identifiers.
- **B.** Incorrect: Sorting changes record order rather than concealing identifiers.
- **C.** Correct: Pseudonymization replaces direct identifiers to reduce immediate exposure, but linkage and re-identification may still be possible.
- **D.** Incorrect: Lossless compression reduces data size while allowing the original information to be recovered. It does not automatically protect privacy.

**Exam clue / memory trick:** Pseudonymized does not automatically mean anonymous.

**Clinical or academic reference:** [Direct source](https://csrc.nist.gov/glossary/term/pseudonymization) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q111. Which mechanism provides assurance about the origin and integrity of a signed digital document when correctly implemented and verified?

**Question ID:** ETH-M01-054 | **Difficulty:** Easy | **Topic:** Electronic record safety | **Priority:** Important (editorial)

- **A.** Changing its display colour
- **B.** Cryptographic digital signature
- **C.** Changing its filename
- **D.** Making an additional printed copy

<details><summary>Answer and explanation</summary>

**Correct: B. Cryptographic digital signature**

- **A.** Incorrect: Changing color only affects appearance.
- **B.** Correct: Correct verification of a cryptographic digital signature can help authenticate the signing origin and detect alteration of the document.
- **C.** Incorrect: Changing a filename cannot establish the origin or integrity of data.
- **D.** Incorrect: A printed copy does not provide cryptographic verification of origin.

**Exam clue / memory trick:** Signature verification is different from appearance.

**Clinical or academic reference:** [Direct source](https://csrc.nist.gov/glossary/term/digital_signature) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q112. An approved health AI system gives a single overall validation accuracy, but the review committee needs to assess whether its performance is acceptable across relevant patient age groups. Which additional evidence best addresses that need?

**Question ID:** ETH-M01-065 | **Difficulty:** Medium | **Topic:** AI ethics | **Priority:** Important (editorial)

- **A.** Number of software developers at the vendor
- **B.** Validation results separately for the relevant age groups with adequate sample information
- **C.** Only the system's installation date
- **D.** Overall accuracy repeated in a larger font

<details><summary>Answer and explanation</summary>

**Correct: B. Validation results separately for the relevant age groups with adequate sample information**

- **A.** Incorrect: The number of developers does not describe performance for patient groups.
- **B.** Correct: Group-specific validation metrics and adequate information about the samples can help reveal unequal error patterns.
- **C.** Incorrect: Installation date does not establish group-specific performance.
- **D.** Incorrect: Repeating the overall score does not add subgroup evidence.

**Exam clue / memory trick:** Overall performance can conceal subgroup differences.

**Clinical or academic reference:** [Direct source](https://www.fda.gov/media/153486/download) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q113. An authorized referral is arranged for a person who needs monitoring during transport. According to the 2021 charter, which accompanying arrangement should the referring hospital organize?

**Question ID:** ETH-M01-086 | **Difficulty:** Medium | **Topic:** Indian patient charter | **Priority:** Important (editorial)

- **A.** An untrained driver as the only clinical attendant regardless of care needs
- **B.** A suitably qualified and trained person to monitor and manage the patient's condition until handover
- **C.** No trained assistance because a referral letter was issued
- **D.** A billing clerk to perform all clinical monitoring

<details><summary>Answer and explanation</summary>

**Correct: B. A suitably qualified and trained person to monitor and manage the patient's condition until handover**

- **A.** Incorrect: A driver's role and clinical competence are separate considerations. Necessary monitoring requires a suitably trained person.
- **B.** Correct: The specified charter describes arranging a qualified and trained person to monitor and manage the patient's condition during referral transport until handover.
- **C.** Incorrect: A referral letter does not provide continuous clinical care during travel.
- **D.** Incorrect: Working as a billing clerk does not establish clinical monitoring competence.

**Exam clue / memory trick:** Safe referral includes appropriate trained escort and handover.

**Clinical or academic reference:** [Direct source](https://clinicalestablishments.mohfw.gov.in/sites/default/files/2023-06/3181.pdf) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q114. What is the term for identifying, acquiring, installing and verifying approved software updates that address defects or vulnerabilities?

**Question ID:** ETH-M01-056 | **Difficulty:** Easy | **Topic:** Maintenance safety | **Priority:** Important (editorial)

- **A.** Patch management
- **B.** Barcode generation
- **C.** Text indexing
- **D.** Data entry

<details><summary>Answer and explanation</summary>

**Correct: A. Patch management**

- **A.** Correct: Patch management covers the controlled lifecycle of approved updates, including installation and verification.
- **B.** Incorrect: Barcode generation creates machine-readable labels.
- **C.** Incorrect: Text indexing supports efficient lookup.
- **D.** Incorrect: Data entry records information.

**Exam clue / memory trick:** Patch updates need managed verification.

**Clinical or academic reference:** [Direct source](https://csrc.nist.gov/glossary/term/patch_management) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q115. An authorized system records the same clinical event as 2026-12-24T14:00:00Z and another system records it as 2026-12-24T19:30:00+05:30. What should the informatics reviewer conclude?

**Question ID:** ETH-M01-115-R1 | **Difficulty:** Difficult | **Topic:** Clinical timestamp integrity | **Priority:** Important (editorial)

- **A.** The first event necessarily occurred the previous day
- **B.** The second event necessarily occurred five and a half hours later
- **C.** They represent the same instant when the stated offsets are interpreted correctly
- **D.** The two records are incomparable solely because one uses a Z suffix

<details><summary>Answer and explanation</summary>

**Correct: C. They represent the same instant when the stated offsets are interpreted correctly**

- **A.** Incorrect: The given time-zone conversion does not cross into the preceding day.
- **B.** Incorrect: Different local clock values are not necessarily different absolute times.
- **C.** Correct: Z indicates UTC. 19:30 at UTC+05:30 equals 14:00 UTC on the same date. The timestamps therefore represent the same instant. Confirm clinical event identity and record linkage separately.
- **D.** Incorrect: The Z suffix indicates UTC, allowing comparison after offset normalization.

**Exam clue / memory trick:** Normalize time zone before interpreting event order.

**Clinical or academic reference:** [Direct source](https://hl7.org/fhir/R4/datatypes.html) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q116. An authorized extraction contains dates in multiple text formats and ward names with inconsistent case. Before loading them into an analysis repository, which ETL stage should convert these fields into agreed representations?

**Question ID:** ETH-M01-114 | **Difficulty:** Medium | **Topic:** Data processing workflow | **Priority:** Important (editorial)

- **A.** Transform
- **B.** Load without validation
- **C.** Print
- **D.** Authenticate the final reader only

<details><summary>Answer and explanation</summary>

**Correct: A. Transform**

- **A.** Correct: The transform stage cleans and standardizes data according to defined rules. Preserve the original source and traceability of the change logic.
- **B.** Incorrect: Loading without checking can propagate inconsistent fields.
- **C.** Incorrect: Printing does not standardize data representations.
- **D.** Incorrect: Authentication concerns access control, not transformation of data formats.

**Exam clue / memory trick:** Transform before loading standardized data.

**Clinical or academic reference:** [Direct source](https://openstax.org/books/foundations-information-systems/pages/8-4-web-analytics) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q117. A hypothetical hospital's vendor agreement states that the hospital has no legal responsibility for personal-data processing performed on its behalf. Assuming enacted DPDP section 8(1) applies, what is the best interpretation?

**Question ID:** ETH-M01-046 | **Difficulty:** Difficult | **Topic:** Data protection law | **Priority:** Important (editorial)

- **A.** The contract automatically overrides the statute
- **B.** Responsibility shifts entirely to the affected patients
- **C.** The Data Fiduciary remains responsible for statutory compliance notwithstanding the contrary agreement
- **D.** The hospital's responsibility exists only if all processing is performed manually

<details><summary>Answer and explanation</summary>

**Correct: C. The Data Fiduciary remains responsible for statutory compliance notwithstanding the contrary agreement**

- **A.** Incorrect: Under the stated enacted provision, a contract does not remove statutory responsibility.
- **B.** Incorrect: Patients are not responsible for compliance in place of the hospital processing their data.
- **C.** Correct: Enacted section 8(1) retains the Data Fiduciary's responsibility for processing by itself or on its behalf, notwithstanding a contrary agreement.
- **D.** Incorrect: The provision concerns digital personal-data processing rather than only manual work.

**Exam clue / memory trick:** Outsourcing processing does not outsource accountability.

**Clinical or academic reference:** [Direct source](https://www.indiacode.nic.in/bitstream/123456789/22037/1/a2023-22.pdf) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q118. An adult asks for the expected costs and possible complications of a proposed elective investigation before deciding. Which response best reflects the 2021 clinical-establishment charter?

**Question ID:** ETH-M01-081 | **Difficulty:** Medium | **Topic:** Indian patient charter | **Priority:** Important (editorial)

- **A.** Explain the charges only after the investigation is completed
- **B.** Direct the patient to accept the procedure without questions
- **C.** Facilitate understandable and relevant information about the procedure, risks and expected charges before decision
- **D.** Provide a payment demand without clinical information

<details><summary>Answer and explanation</summary>

**Correct: C. Facilitate understandable and relevant information about the procedure, risks and expected charges before decision**

- **A.** Incorrect: Information provided only after a procedure does not support the earlier decision.
- **B.** Incorrect: Preventing questions conflicts with informed participation.
- **C.** Correct: The specified charter recognizes the patient's right to adequate relevant information about investigations, expected results, possible complications and expected costs before making a decision.
- **D.** Incorrect: A payment demand alone omits relevant clinical and risk information.

**Exam clue / memory trick:** Information before nonurgent decision includes clinical and cost context.

**Clinical or academic reference:** [Direct source](https://clinicalestablishments.mohfw.gov.in/sites/default/files/2023-06/3181.pdf) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q119. Which term describes an information-system weakness that a threat source could exploit, even when no harmful event has yet occurred?

**Question ID:** ETH-M01-001-R1 | **Difficulty:** Easy | **Topic:** Cybersecurity | **Priority:** Important (editorial)

- **A.** Data visualization
- **B.** Clinical outcome
- **C.** Vulnerability
- **D.** Software user role

<details><summary>Answer and explanation</summary>

**Correct: C. Vulnerability**

- **A.** Incorrect: Data visualization presents information visually.
- **B.** Incorrect: A clinical outcome is a result of care rather than a system weakness.
- **C.** Correct: A vulnerability is a weakness in a system or its controls that a threat could exploit. Exploitation need not have already occurred.
- **D.** Incorrect: User roles define responsibilities and access rather than weaknesses.

**Exam clue / memory trick:** Vulnerability is a weakness, not proof of an incident.

**Clinical or academic reference:** [Direct source](https://csrc.nist.gov/glossary/term/vulnerability) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q120. An authorized training dashboard initially imports one row per participant per session. After a transformation update, multiple sessions are collapsed into one row per participant, but the dashboard still calls its row count total sessions. What is the correct review?

**Question ID:** ETH-M01-119 | **Difficulty:** Difficult | **Topic:** Data processing workflow | **Priority:** Important (editorial)

- **A.** The aggregation changed the unit of analysis, so the session measure must be recalculated from appropriate session-level data
- **B.** The row-count metric remains valid because participant names are unchanged
- **C.** Multiply the new row count by an arbitrary constant
- **D.** Change the dashboard heading font and approve the result

<details><summary>Answer and explanation</summary>

**Correct: A. The aggregation changed the unit of analysis, so the session measure must be recalculated from appropriate session-level data**

- **A.** Correct: Aggregation at participant level changes each row's meaning from session to participant. Recalculate session totals from appropriate detailed data or a valid aggregation.
- **B.** Incorrect: Unchanged names do not mean the row definition has stayed the same.
- **C.** Incorrect: An arbitrary multiplier cannot represent actual differences in session attendance.
- **D.** Incorrect: Formatting does not correct a wrongly defined metric.

**Exam clue / memory trick:** Always verify the unit of observation after aggregation.

**Clinical or academic reference:** [Direct source](https://openstax.org/books/foundations-information-systems/pages/3-1-data-types-database-management-systems-and-tools-for-managing-data) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>
