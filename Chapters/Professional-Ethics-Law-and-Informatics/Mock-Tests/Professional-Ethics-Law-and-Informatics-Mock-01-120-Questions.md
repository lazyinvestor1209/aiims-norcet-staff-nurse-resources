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

<details><summary>Answer aur explanation</summary>

**Correct: D. Assess linkage risk with the planned audience and release environment, then modify or restrict access if needed**

- **A.** Galat: Encryption transmission or storage protect kar sakti hai, everyone decrypt kar sake to released data disclosure risk remains.
- **B.** Galat: Direct identifiers delete karne ke baad bhi indirect linkage possible hai.
- **C.** Galat: After-release review harm prevent karne ke liye too late ho sakti hai.
- **D.** Sahi: Uniqueness with external reference data potential re-identification indicate karti hai. Audience, data access and contextual risk ko pre-release assess karna chahiye.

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

<details><summary>Answer aur explanation</summary>

**Correct: C. Give each control an associated clear and programmatically available label**

- **A.** Galat: Controls hide karne se form inaccessible ho jata hai.
- **B.** Galat: Shape se required information type reliably samajh nahi aata.
- **C.** Sahi: Associated label field ka purpose assistive technology and visual users ko communicate karne mein help karta hai.
- **D.** Galat: Identical placeholder se individual field ka purpose identify nahi hota.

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

<details><summary>Answer aur explanation</summary>

**Correct: B. Review small-cell disclosure risk and apply suitable suppression or aggregation**

- **A.** Galat: Font change actual data disclosure ko alter nahi karta.
- **B.** Sahi: Rare category combination individual ko reveal kar sakti hai. Suppression ya coarser aggregation approved disclosure review ke through risk reduce kar sakti hai.
- **C.** Galat: Names remove karne se rare attributes ka linkage risk eliminate nahi hota.
- **D.** Galat: Personal identifiers add karna privacy harm badha sakta hai.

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

<details><summary>Answer aur explanation</summary>

**Correct: D. Deontology**

- **A.** Galat: Normalization database structure improve karta hai.
- **B.** Galat: Statistical inference data se population-related conclusion assess karta hai.
- **C.** Galat: Depreciation asset value accounting concept hai.
- **D.** Sahi: Deontology rule, duty and obligation ko ethical evaluation mein central rakhta hai.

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

<details><summary>Answer aur explanation</summary>

**Correct: A. Raise the concern through appropriate safety and governance channels with factual evidence**

- **A.** Sahi: Unsafe policy bhi harm cause kar sakti hai. Evidence-based escalation se authorized correction possible hota hai.
- **B.** Galat: Public identifiable details share karna confidentiality breach ho sakta hai.
- **C.** Galat: Policy follow karne se uski safety automatically prove nahi hoti.
- **D.** Galat: Undocumented private change inconsistent practice create kar sakta hai.

**Exam clue / memory trick:** System-level unsafe policy bhi speak-up concern hai.

**Clinical or academic reference:** [Direct source](https://www.icn.ch/sites/default/files/2024-12/ICN_Code-of-Ethics_EN_Web.pdf) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q006. A competent patient consents to use of their genetic result for a defined care purpose but explicitly declines unrelated optional training use. No legal exception applies. Which action best respects the stated scope?

**Question ID:** ETH-M01-021 | **Difficulty:** Difficult | **Topic:** Ethical use of patient information | **Priority:** Important (editorial)

- **A.** Treat care consent as permission for every secondary purpose
- **B.** Ignore the patient's stated limit because the sample has already been tested
- **C.** Share the identifiable result with the entire training class if it is interesting
- **D.** Restrict routine use to the authorized care purpose and do not use it for the optional training

<details><summary>Answer aur explanation</summary>

**Correct: D. Restrict routine use to the authorized care purpose and do not use it for the optional training**

- **A.** Galat: Ek care consent unlimited secondary uses authorize nahi karta.
- **B.** Galat: Test complete hone se patient ki stated information-use preference automatically khatam nahi hoti.
- **C.** Galat: Identifiable sharing privacy aur consent boundaries violate karta hai.
- **D.** Sahi: Care permission specific purpose ke liye hai. Genetic result sensitive hai aur optional training ke liye permission infer nahi karna chahiye.

**Exam clue / memory trick:** Consent ka purpose aur scope identify karo.

**Clinical or academic reference:** [Direct source](https://www.icn.ch/sites/default/files/2024-12/ICN_Code-of-Ethics_EN_Web.pdf) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q007. An AI-supported healthcare program evaluates whether people across different social and geographic groups can access its benefits. Which WHO ethical principle is most directly addressed?

**Question ID:** ETH-M01-058 | **Difficulty:** Easy | **Topic:** AI ethics | **Priority:** Important (editorial)

- **A.** Unrestricted secondary data use
- **B.** Inclusiveness and equity
- **C.** Elimination of professional judgement
- **D.** Exclusive access for one group

<details><summary>Answer aur explanation</summary>

**Correct: B. Inclusiveness and equity**

- **A.** Galat: Secondary data use consent and legal context ke bina justified nahi.
- **B.** Sahi: Inclusiveness aur equity AI benefits aur access mein unjust barriers avoid karne par focus karte hain.
- **C.** Galat: Professional judgement remove karna equity measure nahi hai.
- **D.** Galat: Exclusive access inequity badha sakta hai.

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

<details><summary>Answer aur explanation</summary>

**Correct: D. Facilitate authorized transfer of usable medical records**

- **A.** Galat: Appointment reminder clinical findings nahi deta.
- **B.** Galat: Second opinion ko rokne ke liye record deny karna patient rights ko undermine karta hai.
- **C.** Galat: Memory se full medical history reliably recreate nahi hoti.
- **D.** Sahi: Authorized record transfer se next team ko accurate care information milti hai aur unnecessary repeat work kam ho sakta hai.

**Exam clue / memory trick:** Second opinion ke liye usable record access.

**Clinical or academic reference:** [Direct source](https://www.who.int/publications/i/item/9789240093249) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q009. A patient asks which health professional will perform an upcoming procedure and what relevant qualifications that person has. What is the most appropriate response?

**Question ID:** ETH-M01-013 | **Difficulty:** Medium | **Topic:** Patient safety rights | **Priority:** Important (editorial)

- **A.** Provide or facilitate accurate information about the care team and relevant credentials
- **B.** Offer an unrelated staff attendance record
- **C.** Give a guarantee about the clinical outcome instead
- **D.** Say that patients may not ask about professional qualifications

<details><summary>Answer aur explanation</summary>

**Correct: A. Provide or facilitate accurate information about the care team and relevant credentials**

- **A.** Sahi: Care team aur credentials ki relevant information patient ko informed aur safe participation mein help karti hai.
- **B.** Galat: Attendance record professional qualification ka substitute nahi hai.
- **C.** Galat: Outcome guarantee qualification question ka answer nahi aur misleading ho sakti hai.
- **D.** Galat: Patient ko care provider ke baare mein relevant information poochne ka right hai.

**Exam clue / memory trick:** Care team ki identity aur competence transparency.

**Clinical or academic reference:** [Direct source](https://www.who.int/publications/i/item/9789240093249) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q010. A district reviews 60 submitted facility reports. The forms contain entries for a required indicator in 54 reports, including some valid zeros. What is the indicator field completeness among submitted reports?

**Question ID:** ETH-M01-116 | **Difficulty:** Difficult | **Topic:** Health information quality | **Priority:** Important (editorial)

- **A.** 90%, counting valid zero as a completed entry
- **B.** 100%, because all 60 reports were submitted
- **C.** Only the percentage of nonzero entries, irrespective of whether zero is valid
- **D.** 0%, because at least one required field is missing

<details><summary>Answer aur explanation</summary>

**Correct: A. 90%, counting valid zero as a completed entry**

- **A.** Sahi: 54 of 60 reports mein required field filled hai. 54/60 x100 =90%. Valid zero is data, not a blank.
- **B.** Galat: Report submission complete hona each required field complete hone ke equal nahi.
- **C.** Galat: Nonzero-only calculation valid no-event reports incorrectly exclude karegi.
- **D.** Galat: Missing fields 6 hain, not all 60.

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

<details><summary>Answer aur explanation</summary>

**Correct: B. Completeness, accuracy and consistency**

- **A.** Galat: Fast retrieval wrong or inconsistent data ko safe nahi banata.
- **B.** Sahi: Section 8(3) decision-affecting ya other fiduciary disclosure data mein completeness accuracy consistency specify karta hai.
- **C.** Galat: Advertising metrics data correctness nahi measure karte.
- **D.** Galat: Display aesthetics substantive data quality ka substitute nahi hai.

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

<details><summary>Answer aur explanation</summary>

**Correct: D. The rates for types of services and available facilities**

- **A.** Galat: Visiting relatives ki salaries hospital charges se related nahi.
- **B.** Galat: Staff appraisal patient service charges ka information nahi hai.
- **C.** Galat: Previous patients ke contacts private hain aur billing transparency se unrelated hain.
- **D.** Sahi: Charter service rates aur facilities ka conspicuous display specify karta hai, taaki patient cost information access kar sake.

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

<details><summary>Answer aur explanation</summary>

**Correct: B. Formally recognized advanced education and specialty competence**

- **A.** Galat: Short orientation formal advanced qualification ka substitute nahi.
- **B.** Sahi: Act ki definition advanced recognized nursing qualification aur specialty-level clinical competency ko specify karti hai.
- **C.** Galat: Accounts office employment NP clinical scope establish nahi karta.
- **D.** Galat: Support group membership professional clinical competence establish nahi karta.

**Exam clue / memory trick:** Definition mein advanced education plus speciality scope identify karo.

**Clinical or academic reference:** [Direct source](https://upload.indiacode.nic.in/view-casepdf?id=AC_CEN_12_13_00025_202326_1710407531189&type=act) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q014. In section 2(m) of the enacted Digital Personal Data Protection Act, 2023, what does the term digital office refer to?

**Question ID:** ETH-M01-028 | **Difficulty:** Easy | **Topic:** Data protection law | **Priority:** Important (editorial)

- **A.** An office that stocks computers without processing any proceeding
- **B.** A physical ward containing only digital thermometers
- **C.** An office using online procedures for its proceedings
- **D.** A website that publishes only general health news

<details><summary>Answer aur explanation</summary>

**Correct: C. An office using online procedures for its proceedings**

- **A.** Galat: Sirf computers stock karne se online proceedings establish nahi hoti.
- **B.** Galat: Digital thermometer use statutory digital office ko define nahi karta.
- **C.** Sahi: Digital office ka definition proceedings ko online mode mein receipt se disposal tak conduct karne ki arrangement se related hai.
- **D.** Galat: News website proceedings mechanism nahi hai.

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

<details><summary>Answer aur explanation</summary>

**Correct: C. A common dependency may cause both links to fail together**

- **A.** Galat: Passwords access control se related hain, network availability se nahi.
- **B.** Galat: Separate labels independent physical pathways prove nahi karte.
- **C.** Sahi: Shared dependency se ek physical failure dono nominally redundant links ko interrupt kar sakta hai. Actual independence assess karna important hai.
- **D.** Galat: Colour display ka shared infrastructure failure se relation nahi.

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

<details><summary>Answer aur explanation</summary>

**Correct: A. The hospital acting as Data Fiduciary**

- **A.** Sahi: Section 6(10) mein consent-based processing justify karne ka specified proof burden Data Fiduciary par hai.
- **B.** Galat: Patient ko har case mein hospital ke notice and consent prove karne ka statutory burden nahi diya gaya.
- **C.** Galat: Phone manufacturer ka device role is proceeding ka proof burden establish nahi karta.
- **D.** Galat: Unrelated provider processing responsibility assume nahi karta.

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

<details><summary>Answer aur explanation</summary>

**Correct: B. Preserve source data, document the corrected mapping, identify affected outputs, and regenerate and verify them**

- **A.** Galat: Unaffected data remove karna unnecessary information loss hai.
- **B.** Sahi: Source preserve karke corrected transformation document karna and affected summary regeneration traceable repair support karta hai.
- **C.** Galat: Raw overwrite root cause audit aur comparison impossible bana sakta hai.
- **D.** Galat: Historical outputs known inaccurate ho sakte hain, silent retention misleading hai.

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

<details><summary>Answer aur explanation</summary>

**Correct: A. Encourage questions about the medicine's purpose and expected use**

- **A.** Sahi: Patient ko medicine samajh aaye to unfamiliar item ya discrepancy ke baare mein timely question kar sakta hai.
- **B.** Galat: Questions discourage karne se safety concern miss ho sakta hai.
- **C.** Galat: Late information patient ko current care mein participate nahi karne deti.
- **D.** Galat: Internal codes patient-friendly explanation ka replacement nahi hain.

**Exam clue / memory trick:** Patient bhi safety partner hai.

**Clinical or academic reference:** [Direct source](https://www.who.int/publications/i/item/9789240093249) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q019. A coding field has a required binding to a defined FHIR R4 value set. The implementer proposes adding an unrelated local code that is not in that set. What is the correct interpretation of the required binding?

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

### Q020. Which practice most directly protects a patient's physical privacy during a non-emergency examination in a shared ward?

**Question ID:** ETH-M01-005 | **Difficulty:** Easy | **Topic:** Patient dignity | **Priority:** Important (editorial)

- **A.** Announce examination findings to the entire ward
- **B.** Invite unrelated visitors to observe
- **C.** Use an appropriate screen or private examination area
- **D.** Leave the patient exposed while collecting supplies

<details><summary>Answer aur explanation</summary>

**Correct: C. Use an appropriate screen or private examination area**

- **A.** Galat: Public announcement confidentiality ko harm karta hai.
- **B.** Galat: Unrelated visitors ko clinical need nahi hai.
- **C.** Sahi: Screen ya private area body exposure ko sirf zaroori care tak limit karta hai aur dignity protect karta hai.
- **D.** Galat: Unnecessary exposure patient ki privacy violate kar sakta hai.

**Exam clue / memory trick:** Physical privacy aur information privacy dono important hain.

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

<details><summary>Answer aur explanation</summary>

**Correct: C. MEDIAN**

- **A.** Galat: COUNTBLANK empty cells count karta hai.
- **B.** Galat: TODAY current date deta hai.
- **C.** Sahi: MEDIAN middle value deta hai. Even count par central do numbers ka mean leta hai.
- **D.** Galat: AVERAGEIF condition based mean hai, middle position nahi.

**Exam clue / memory trick:** Median position-based measure hai.

**Clinical or academic reference:** [Direct source](https://support.microsoft.com/en-us/excel/functions/median-function) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q022. An exhausted nurse notices that severe sleepiness is interfering with safe concentration before a shift. Which responsibility is directly relevant?

**Question ID:** ETH-M01-002 | **Difficulty:** Easy | **Topic:** Professional conduct | **Priority:** Important (editorial)

- **A.** Transfer all professional responsibility to patients
- **B.** Maintain fitness to practise and promptly seek appropriate support
- **C.** Hide the concern until the shift ends
- **D.** Treat fatigue as a measure of clinical expertise

<details><summary>Answer aur explanation</summary>

**Correct: B. Maintain fitness to practise and promptly seek appropriate support**

- **A.** Galat: Patient professional responsibility assume nahi kar sakta.
- **B.** Sahi: Fitness to practise ka matlab hai ki nurse ki physical aur mental condition safe care ko support kare. Concern ko timely raise karna protective hai.
- **C.** Galat: Chup rehne se patient safety risk unresolved reh jata hai.
- **D.** Galat: Fatigue se skill prove nahi hoti, attention kam ho sakti hai.

**Exam clue / memory trick:** Alertness aur safe care ka connection yaad rakho.

**Clinical or academic reference:** [Direct source](https://www.icn.ch/sites/default/files/2024-12/ICN_Code-of-Ethics_EN_Web.pdf) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q023. During planning of a routine care discussion, a patient requests that a trusted support person join the conversation. What should the nurse do when the patient can decide and the arrangement is safe?

**Question ID:** ETH-M01-012 | **Difficulty:** Medium | **Topic:** Patient rights | **Priority:** Important (editorial)

- **A.** Facilitate the patient's chosen support while preserving their decision-making role
- **B.** Require the patient to surrender access to their own records
- **C.** Give the support person authority to override the patient
- **D.** Exclude the support person solely because they are not hospital staff

<details><summary>Answer aur explanation</summary>

**Correct: A. Facilitate the patient's chosen support while preserving their decision-making role**

- **A.** Sahi: Chosen support person information samajhne mein madad kar sakta hai. Final decision capable patient ka hi rehta hai.
- **B.** Galat: Record access ko support choice ki condition banana inappropriate hai.
- **C.** Galat: Support hona automatic decision authority nahi deta.
- **D.** Galat: Nonstaff hona apne aap valid exclusion reason nahi hai.

**Exam clue / memory trick:** Supported decision-making, substituted decision nahi.

**Clinical or academic reference:** [Direct source](https://www.who.int/publications/i/item/9789240093249) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q024. Which content feature provides a text equivalent of a meaningful image for users who cannot see it?

**Question ID:** ETH-M01-101 | **Difficulty:** Easy | **Topic:** Accessible digital systems | **Priority:** Important (editorial)

- **A.** Filename extension alone
- **B.** Automatic sound level control
- **C.** Alternative text
- **D.** A higher screen refresh rate

<details><summary>Answer aur explanation</summary>

**Correct: C. Alternative text**

- **A.** Galat: Filename extension only file type batata hai.
- **B.** Galat: Sound level image meaning communicate nahi karta.
- **C.** Sahi: Alternative text meaningful image ka purpose ya information communicate karta hai, assistive technologies use kar sakti hain.
- **D.** Galat: Refresh rate screen property hai, alternative content nahi.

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

<details><summary>Answer aur explanation</summary>

**Correct: B. Authentication**

- **A.** Galat: Sorting record order badalta hai, identity check nahi.
- **B.** Sahi: Authentication user ki claimed identity verify karti hai, jaise approved credential se.
- **C.** Galat: Mirroring screen content duplicate karta hai.
- **D.** Galat: Compression file ka size reduce karta hai, identity verify nahi.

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

<details><summary>Answer aur explanation</summary>

**Correct: C. Appropriate referral free from improper commercial influence**

- **A.** Galat: Required capability absent ho to safe referral compromise ho sakta hai.
- **B.** Galat: Financial incentive clinical suitability ka substitute nahi.
- **C.** Sahi: Referral patient ke needs and timely appropriate facilities based hona chahiye, improper personal commercial incentive nahi.
- **D.** Galat: Commercial agreement ke liye unnecessary delay patient interests ke against hai.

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

<details><summary>Answer aur explanation</summary>

**Correct: C. Transparency and intelligibility**

- **A.** Galat: Hidden outputs ko maximize karna transparency ke opposite hai.
- **B.** Galat: Advertising slogans actual limitations explain nahi karte.
- **C.** Sahi: Transparency aur intelligibility se users tool ki capabilities aur limits samajh kar appropriate judgement use kar sakte hain.
- **D.** Galat: Patient participation remove karna ethical AI ka purpose nahi.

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

<details><summary>Answer aur explanation</summary>

**Correct: A. Validate concept equivalence using the specified coding systems and approved mapping, not labels alone**

- **A.** Sahi: Same display label different concept meaning hide kar sakta hai. Coding system identity and equivalence map verify karna clinical safety ke liye important hai.
- **B.** Galat: Matching text semantic identity prove nahi karta.
- **C.** Galat: Codes remove karne se structured meaning and reliable exchange worsen ho sakte hain.
- **D.** Galat: Numeric order clinical equivalence establish nahi karta.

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

<details><summary>Answer aur explanation</summary>

**Correct: D. Identify preventable risks and improve future care processes**

- **A.** Galat: Individual ranking blame ko badha sakti hai aur learning purpose nahi hai.
- **B.** Galat: Report se immediate assessment ya treatment replace nahi hota.
- **C.** Galat: Weakness discuss na karne se corrective learning rukti hai.
- **D.** Sahi: Learning system incident details se recurring hazards identify karke prevention actions guide karta hai.

**Exam clue / memory trick:** Report ka goal future safety hai.

**Clinical or academic reference:** [Direct source](https://www.who.int/publications/i/item/9789240010338) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q030. Under section 19(1)(e) of the enacted 2023 nursing commission law, an institution asks how its formal assessments and ratings will be made accessible. Which channel is named in that provision?

**Question ID:** ETH-M01-035 | **Difficulty:** Medium | **Topic:** Nursing regulation | **Priority:** Important (editorial)

- **A.** Display only in a closed classroom
- **B.** Disclosure only to the institution's private owners
- **C.** Publication on the responsible board's website or in the public domain
- **D.** Verbal disclosure only during private inspections

<details><summary>Answer aur explanation</summary>

**Correct: C. Publication on the responsible board's website or in the public domain**

- **A.** Galat: Closed classroom public domain nahi hai.
- **B.** Galat: Private owners tak limited disclosure public access requirement meet nahi karta.
- **C.** Sahi: Provision regular public availability of assessment aur ratings specify karta hai, applicable regulations ke manner mein.
- **D.** Galat: Verbal inspection discussion public publication ka substitute nahi.

**Exam clue / memory trick:** Rating transparency ko website/public domain se link karo.

**Clinical or academic reference:** [Direct source](https://upload.indiacode.nic.in/view-casepdf?id=AC_CEN_12_13_00025_202326_1710407531189&type=act) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q031. An approved EHR patch is proposed to make a mandatory nursing assessment field optional. The field feeds a safety summary used by another unit. What should the informatics team examine before approving the change?

**Question ID:** ETH-M01-024 | **Difficulty:** Difficult | **Topic:** Health IT configuration | **Priority:** Important (editorial)

- **A.** Approve solely because the assessment screen has fewer clicks
- **B.** Test only the successful case where the field already contains data
- **C.** Assume an optional field always produces zero in every connected report
- **D.** Assess downstream summary behavior with populated and missing values using representative safe test scenarios

<details><summary>Answer aur explanation</summary>

**Correct: D. Assess downstream summary behavior with populated and missing values using representative safe test scenarios**

- **A.** Galat: Clicks kam hona downstream information accuracy prove nahi karta.
- **B.** Galat: Sirf populated happy path missing-data failure detect nahi karega.
- **C.** Galat: Optional aur numeric zero alag concepts hain. Connected system ka actual handling verify chahiye.
- **D.** Sahi: Configuration change downstream logic ko affect kar sakta hai. Missing aur present data scenarios se summary ki safety evaluate karni hogi.

**Exam clue / memory trick:** Local UI change ke downstream safety effects check karo.

**Clinical or academic reference:** [Direct source](https://healthit.gov/clinical-quality-and-safety/safer-guides/) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q032. Which FHIR R4 resource describes medication that is reported to be taken by a patient, even when a formal medication order is unavailable?

**Question ID:** ETH-M01-034 | **Difficulty:** Easy | **Topic:** FHIR resources | **Priority:** Important (editorial)

- **A.** MedicationDispense
- **B.** MedicationRequest
- **C.** MedicationAdministration
- **D.** MedicationStatement

<details><summary>Answer aur explanation</summary>

**Correct: D. MedicationStatement**

- **A.** Galat: MedicationDispense supplied medicine ka event describe karta hai.
- **B.** Galat: MedicationRequest order ya supply request describe karta hai.
- **C.** Galat: MedicationAdministration actual administration event describe karta hai.
- **D.** Sahi: MedicationStatement medication-use information capture kar sakta hai jo patient ya other source report kare.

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

<details><summary>Answer aur explanation</summary>

**Correct: A. Malware**

- **A.** Sahi: Malware malicious software ka broad term hai jo unauthorized harmful activity kar sakta hai.
- **B.** Galat: Device driver hardware communication support karta hai, har driver malware nahi.
- **C.** Galat: Workbook spreadsheet file hai, intentionally harmful software ki general category nahi.
- **D.** Galat: Data dictionary data fields ki definitions describe karta hai.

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

<details><summary>Answer aur explanation</summary>

**Correct: B. First appeal to the National Commission within fifteen days of the lapse**

- **A.** Galat: Six-month delay ko automatic approval ka rule nahi bataya gaya.
- **B.** Sahi: Section 21(5) disapproval ya specified six-month inaction ke baad National Commission ko fifteen-day appeal window describe karta hai.
- **C.** Galat: Central Government second-stage route ho sakta hai as specified, first appeal yeh nahi.
- **D.** Galat: Hospital superintendent statutory appeal authority nahi hai.

**Exam clue / memory trick:** No decision aur disapproval dono first appeal trigger ho sakte hain.

**Clinical or academic reference:** [Direct source](https://upload.indiacode.nic.in/view-casepdf?id=AC_CEN_12_13_00025_202326_1710407531189&type=act) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q035. An approved teaching dataset replaces patient names with study codes, but the link table is stored beside the dataset with identical unrestricted access. Which issue remains?

**Question ID:** ETH-M01-061 | **Difficulty:** Medium | **Topic:** Data privacy | **Priority:** Important (editorial)

- **A.** Replacing names guarantees anonymity in every context
- **B.** The link table can enable identity recovery and needs separate restricted governance
- **C.** The issue is solved by sorting its rows alphabetically
- **D.** The dataset is safe because codes contain letters

<details><summary>Answer aur explanation</summary>

**Correct: B. The link table can enable identity recovery and needs separate restricted governance**

- **A.** Galat: Pseudonymization absolute anonymity guarantee nahi karta.
- **B.** Sahi: Code mapping se direct identity restore ho sakti hai. Separate controlled access aur full disclosure-risk review needed hai.
- **C.** Galat: Sorting unauthorized identity recovery ko prevent nahi karta.
- **D.** Galat: Letter-based codes bhi mapping se link ho sakte hain.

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

<details><summary>Answer aur explanation</summary>

**Correct: D. Arrange prompt removal of the obstruction and escalate recurrent storage problems**

- **A.** Galat: Alternate route blocked exit ko acceptable nahi banata.
- **B.** Galat: Delay se emergency ke samay avoidable risk rahega.
- **C.** Galat: Label problem identify kar sakta hai lekin obstruction remove nahi karta.
- **D.** Sahi: Clear exit evacuation ke liye zaroori hai. Recurrent storage problem ko escalate karna durable prevention support karta hai.

**Exam clue / memory trick:** Safe facility mein unobstructed evacuation routes.

**Clinical or academic reference:** [Direct source](https://www.who.int/publications/i/item/9789240093249) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q037. In a nonclinical course register, cell C4 contains 62. What does =IF(C4>=60,"Pass","Review") return?

**Question ID:** ETH-M01-018 | **Difficulty:** Medium | **Topic:** Spreadsheet conditional labels | **Priority:** Important (editorial)

- **A.** TRUE
- **B.** 62
- **C.** Review
- **D.** Pass

<details><summary>Answer aur explanation</summary>

**Correct: D. Pass**

- **A.** Galat: Logical test true hai lekin IF output specified text hai.
- **B.** Galat: 62 input value hai, returned label nahi.
- **C.** Galat: Review false branch hai jo threshold se kam score par milta.
- **D.** Sahi: 62 condition ke threshold 60 se bada hai, IF true branch ka text Pass return karta hai.

**Exam clue / memory trick:** IF true aur false par specified outputs deta hai.

**Clinical or academic reference:** [Direct source](https://support.microsoft.com/en-us/excel/functions/if-function) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q038. Cells A2 and B2 contain Ward and 7 respectively. Which formula returns the text Ward-7 using an explicit delimiter?

**Question ID:** ETH-M01-019 | **Difficulty:** Medium | **Topic:** Spreadsheet text joining | **Priority:** Important (editorial)

- **A.** =CONCAT(A2,B2)
- **B.** =TEXTJOIN("-",TRUE,A2,B2)
- **C.** =SUM(A2,B2)
- **D.** =COUNTBLANK(A2:B2)

<details><summary>Answer aur explanation</summary>

**Correct: B. =TEXTJOIN("-",TRUE,A2,B2)**

- **A.** Galat: CONCAT bina additional separator ke Ward7 banayega.
- **B.** Sahi: TEXTJOIN specified hyphen delimiter dono values ke beech lagata hai aur Ward-7 banta hai.
- **C.** Galat: SUM numerical addition ke liye hai aur desired text label nahi banata.
- **D.** Galat: COUNTBLANK empty cells count karta hai, text join nahi karta.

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

<details><summary>Answer aur explanation</summary>

**Correct: A. The hospital should not deny release of the deceased patient's body for this reason**

- **A.** Sahi: Charter release ko deny na karne ki position specify karta hai. Billing or other lawful processes appropriately separate manage hone chahiye.
- **B.** Galat: New debt agreement body release ki inappropriate condition banata hai.
- **C.** Galat: Medical record publication consent ka unrelated condition privacy risk hai.
- **D.** Galat: Indefinite retention charter position ke against hai.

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

<details><summary>Answer aur explanation</summary>

**Correct: A. Verify the active contact using an authorized process and reconcile the discrepancy before relying on it**

- **A.** Sahi: Current authorized contact verify karne se wrong recipient disclosure aur missed notification ka risk kam hota hai. Discrepancy root cause ko reconcile karna important hai.
- **B.** Galat: Dono numbers par send karna anauthorized person ko data disclose kar sakta hai.
- **C.** Galat: Number length se currency establish nahi hoti.
- **D.** Galat: Entire record delete karna disproportionate hai aur care history lose kar sakta hai.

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

<details><summary>Answer aur explanation</summary>

**Correct: D. Load**

- **A.** Galat: Display refresh interface update karta hai, destination ingestion not necessarily.
- **B.** Galat: Physical inventory count stock verification action hai.
- **C.** Galat: Authentication identity verify karta hai.
- **D.** Sahi: Load stage transformed dataset ko destination system mein store karta hai.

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

<details><summary>Answer aur explanation</summary>

**Correct: B. Reflect on the action taken and assess whether it was appropriate**

- **A.** Galat: Problem explore kiye bina choice karna framework ke earlier steps bypass karta hai.
- **B.** Sahi: Final look-back se nurse evaluate karti hai ki choice aur result identified ethical concern ke relation mein appropriate the ya improvement chahiye.
- **C.** Galat: Outcome ignore karne se reflective learning nahi hoti.
- **D.** Galat: Alternatives remove karne se ethical reasoning transparency kam ho sakti hai.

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

<details><summary>Answer aur explanation</summary>

**Correct: A. Immunization**

- **A.** Sahi: Immunization resource vaccination event ki relevant details represent karta hai.
- **B.** Galat: Specimen biological sample ko represent karta hai.
- **C.** Galat: Organization institutional entity represent karta hai.
- **D.** Galat: Location care ki physical jagah describe karta hai.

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

<details><summary>Answer aur explanation</summary>

**Correct: D. Adequacy of academic faculty and facilities**

- **A.** Galat: Paint colour academic capacity prove nahi karta.
- **B.** Galat: Social followers education standard ka statutory criterion nahi hai.
- **C.** Galat: Advertisements proposal ki teaching capability prove nahi karte.
- **D.** Sahi: Adequate faculty aur learning facilities education quality assess karne ke statutory criteria mein hain.

**Exam clue / memory trick:** Institution approval ke liye genuine educational capacity.

**Clinical or academic reference:** [Direct source](https://upload.indiacode.nic.in/view-casepdf?id=AC_CEN_12_13_00025_202326_1710407531189&type=act) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q045. An approved clinical portal suddenly presents a certificate warning indicating that the server identity cannot be validated. Before entering patient information, what should the nurse do?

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

### Q046. Which accessibility feature lets a user operate a web form without being required to use a mouse?

**Question ID:** ETH-M01-100 | **Difficulty:** Easy | **Topic:** Accessible digital systems | **Priority:** Important (editorial)

- **A.** Automatic video playback
- **B.** Decorative animations
- **C.** Keyboard operability
- **D.** Hidden form controls

<details><summary>Answer aur explanation</summary>

**Correct: C. Keyboard operability**

- **A.** Galat: Auto playback form control accessibility ensure nahi karta.
- **B.** Galat: Animations keyboard access ka replacement nahi.
- **C.** Sahi: Keyboard operability keyboard input se controls navigate and activate karne ki facility deti hai.
- **D.** Galat: Hidden controls users ko access karne mein difficulty create kar sakte hain.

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

<details><summary>Answer aur explanation</summary>

**Correct: A. Completed consultations among the intended underserved population**

- **A.** Sahi: Target population mein completed consultations service reach ko more directly reflect karte hain. Other quality, safety and equity indicators bhi needed ho sakte hain.
- **B.** Galat: Interface colour participation establish nahi karta.
- **C.** Galat: Unpacked device count installed resources bata sakta hai, service completion nahi.
- **D.** Galat: Cable purchase infrastructure input hai, actual access measure nahi.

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

<details><summary>Answer aur explanation</summary>

**Correct: B. A controlled rollout with clinical coverage, compatibility checks and verification**

- **A.** Galat: Unapproved downloads security aur configuration consistency risk create karte hain.
- **B.** Sahi: Controlled rollout clinical continuity aur technical verification dono support karta hai.
- **C.** Galat: Simultaneous unplanned change service interruption amplify kar sakta hai.
- **D.** Galat: Indefinite delay known vulnerability ko unresolved rakhta hai.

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

<details><summary>Answer aur explanation</summary>

**Correct: C. AllergyIntolerance**

- **A.** Galat: DeviceMetric equipment measurement capability ki details represent karta hai.
- **B.** Galat: Appointment scheduled interaction describe karta hai.
- **C.** Sahi: AllergyIntolerance substance se adverse reaction risk ya propensity ki information represent karne ke liye designed hai. Clinical verification and status accurately record karna alag responsibility hai.
- **D.** Galat: ExplanationOfBenefit claim and payment-related information represent karta hai.

**Exam clue / memory trick:** Reported reaction ko assess karo, resource selection does not certify allergy.

**Clinical or academic reference:** [Direct source](https://www.hl7.org/fhir/R4/valueset-resource-types.html) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q050. An AI-supported research project is being designed to use patient data in a new way. Before routine deployment, the team seeks the perspective of affected patients and clinicians about acceptable uses and risks. Which ethical design approach is illustrated?

**Question ID:** ETH-M01-066 | **Difficulty:** Medium | **Topic:** AI ethics | **Priority:** Important (editorial)

- **A.** Making the tool independent of all oversight
- **B.** Avoiding discussion of foreseeable harms
- **C.** Relying only on software marketing claims
- **D.** Stakeholder engagement in responsible governance

<details><summary>Answer aur explanation</summary>

**Correct: D. Stakeholder engagement in responsible governance**

- **A.** Galat: Oversight remove karna accountability ko weak karta hai.
- **B.** Galat: Foreseeable harm avoid karna informed governance ke opposite hai.
- **C.** Galat: Marketing independent stakeholder input nahi provide karta.
- **D.** Sahi: Affected people aur care professionals ke perspectives se relevant concerns, acceptability aur real workflow impacts samajh aate hain.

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

<details><summary>Answer aur explanation</summary>

**Correct: B. Compare the options with relevant ethical obligations and values**

- **A.** Galat: Outcomes ethical duties and values ke review ka substitute nahi.
- **B.** Sahi: MORAL framework mein options identify karne ke baad relevant criteria aur ethical obligations evaluate karte hain, phir option choose hota hai.
- **C.** Galat: Conflicting actions simultaneous implement karna safe evaluation nahi.
- **D.** Galat: Random choice ethical deliberation ko bypass karta hai.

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

### Q053. A legacy health file records a person's historical procedure date only as March 2024. When exchanging the information in a compatible FHIR R4 date-type field, which representation preserves the known precision without inventing the day?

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

### Q054. Which ethical approach primarily asks what a morally good professional character would do, emphasizing traits developed through practice?

**Question ID:** ETH-M01-079 | **Difficulty:** Easy | **Topic:** Ethical reasoning | **Priority:** Important (editorial)

- **A.** Virtue ethics
- **B.** Licensing inspection
- **C.** Algorithmic compression
- **D.** Randomized sampling

<details><summary>Answer aur explanation</summary>

**Correct: A. Virtue ethics**

- **A.** Sahi: Virtue ethics professional character aur cultivated qualities, jaise courage and compassion, par focus karta hai.
- **B.** Galat: Inspection institutional standards assess karti hai, ethical character approach nahi.
- **C.** Galat: Compression file size optimize karta hai.
- **D.** Galat: Random sampling research selection method hai.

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

<details><summary>Answer aur explanation</summary>

**Correct: D. Central Government**

- **A.** Galat: Individual registration se statutory body create nahi hoti.
- **B.** Galat: District superintendent local administration ka role ho sakta hai, national body constitution nahi.
- **C.** Galat: Private college ko National Commission banane ki statutory power nahi di gayi hai.
- **D.** Sahi: Section 3 mein National Commission constitute karne ka statutory role Central Government ka hai.

**Exam clue / memory trick:** National statutory body ki constitution Central Government.

**Clinical or academic reference:** [Direct source](https://upload.indiacode.nic.in/view-casepdf?id=AC_CEN_12_13_00025_202326_1710407531189&type=act) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q056. An approved health exchange message uses named fields and nested objects in JSON but does not require the fixed table layout of a relational database. What general data category does this example illustrate?

**Question ID:** ETH-M01-105 | **Difficulty:** Medium | **Topic:** Data representation | **Priority:** Important (editorial)

- **A.** Entirely unstructured physical equipment
- **B.** A compulsory single-column relational table
- **C.** Semistructured data
- **D.** A printed photograph only

<details><summary>Answer aur explanation</summary>

**Correct: C. Semistructured data**

- **A.** Galat: Physical equipment format nahi, aur message mein some structure clearly present hai.
- **B.** Galat: JSON fixed single-column relational schema require nahi karta.
- **C.** Sahi: JSON named keys aur nested objects ka flexible structure use karta hai, isliye common semistructured example hai.
- **D.** Galat: Photograph unstructured content example ho sakti hai, JSON object nahi.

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

<details><summary>Answer aur explanation</summary>

**Correct: B. Semantically marked headings**

- **A.** Galat: Image-only page without alternatives screen reader access impede kar sakta hai.
- **B.** Sahi: Proper semantic headings page structure convey karte hain, screen reader users sections efficiently navigate kar sakte hain.
- **C.** Galat: Borders visual decoration hain.
- **D.** Galat: Only visual bold appearance semantic heading navigation reliably available nahi banata.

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

<details><summary>Answer aur explanation</summary>

**Correct: A. Do not refuse emergency referral transport solely for absent payment, and provide it free as far as possible**

- **A.** Sahi: Charter specifically emergency transport ko payment na hone par refuse na karne aur possible extent free provision ki position deta hai. Appropriate clinical transport and handover still necessary hain.
- **B.** Galat: Financial delay emergency clinical care ko compromise kar sakta hai aur stated safeguard ke against hai.
- **C.** Galat: Commercial incentive urgent patient need ka legitimate priority nahi.
- **D.** Galat: Without arrangement unsafe transfer ho sakta hai.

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

<details><summary>Answer aur explanation</summary>

**Correct: B. =AND(B2<60,C2<70)**

- **A.** Galat: Less than or equal threshold values ko galat flag karega.
- **B.** Sahi: AND dono strictly lower conditions true hone par hi TRUE deta hai. Equality threshold included nahi hai.
- **C.** Galat: Greater than comparisons direction reverse kar dete hain.
- **D.** Galat: OR mein ek condition true ho to bhi flag ho jayega.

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

<details><summary>Answer aur explanation</summary>

**Correct: C. End-to-end recovery and reconciliation of downtime-generated information**

- **A.** Galat: Alternate log-in already successful hai, record completeness problem alag hai.
- **B.** Galat: Administrative notices clinical documentation integration ka proof nahi.
- **C.** Sahi: Continuity recovery ka goal available alternate entry ke saath primary record mein information reconcile karna hai. Missing downtime entries future care decisions affect kar sakti hain.
- **D.** Galat: Power restoration system operation enable karta hai, missing data reconcile nahi.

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

<details><summary>Answer aur explanation</summary>

**Correct: D. Confirm the approved continuity plan, accessible downtime resources and staff readiness**

- **A.** Galat: Memory reliable clinical record replacement nahi hai.
- **B.** Galat: Planned upgrade mein bhi disruption possible hai.
- **C.** Galat: Unapproved disabling unnecessary care risk create karta hai.
- **D.** Sahi: Continuity plan aur available resources se outage ke dauran essential care aur documentation safely manage ho sakte hain.

**Exam clue / memory trick:** Planned downtime bhi contingency planning maangta hai.

**Clinical or academic reference:** [Direct source](https://healthit.gov/clinical-quality-and-safety/safer-guides/) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q062. A health service expects a prolonged emergency that may exhaust routine clinical supplies. The nursing department proposes that individual nurses alone should bear responsibility for all planning, supplies and continuity decisions. Which interpretation best reflects the ICN Code?

**Question ID:** ETH-M01-094 | **Difficulty:** Difficult | **Topic:** Professional disaster preparedness | **Priority:** Important (editorial)

- **A.** Nurses have no preparedness role until a disaster begins
- **B.** Responsibility for preparedness and protection is shared between nurses and organizational health-system leaders
- **C.** Emergency planning is solely an optional research activity
- **D.** System leaders may transfer every resourcing duty to one bedside nurse

<details><summary>Answer aur explanation</summary>

**Correct: B. Responsibility for preparedness and protection is shared between nurses and organizational health-system leaders**

- **A.** Galat: Preparedness emergency begin hone se pehle bhi professional role hai.
- **B.** Sahi: ICN emergencies aur scarce resources mein nurse preparation ke saath organizational leadership ki shared responsibility recognize karta hai. Risk assessment, resources and plans coordinated hone chahiye.
- **C.** Galat: Planning patient safety and continuity ka practical requirement hai, sirf research option nahi.
- **D.** Galat: Bedside nurse alone procurement and system resources control nahi kar sakti. Shared responsibility needed hai.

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

<details><summary>Answer aur explanation</summary>

**Correct: B. Provide a clear text error message and an additional non-colour cue**

- **A.** Galat: Brighter red bhi colour-only information barrier preserve karta hai.
- **B.** Sahi: Text and additional cue essential meaning ko colour perception ke beyond communicate karte hain.
- **C.** Galat: Frequent refresh error cause explain nahi karta.
- **D.** Galat: Error explanation remove karne se correction harder hoti hai.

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

<details><summary>Answer aur explanation</summary>

**Correct: C. TODAY()**

- **A.** Galat: MEDIAN numbers ka middle value nikalta hai.
- **B.** Galat: COUNTBLANK range ke blank cells count karta hai.
- **C.** Sahi: TODAY() current date ka serial value return karta hai, display formatting date dikha sakti hai.
- **D.** Galat: AVERAGEIF condition meet karne wale values ka average nikalta hai.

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

<details><summary>Answer aur explanation</summary>

**Correct: C. Include nursing expertise in the leadership, evidence assessment and implementation of the standard**

- **A.** Galat: Marketing material evidence-informed clinical standard ka sole basis nahi hona chahiye.
- **B.** Galat: Unwritten independent changes inconsistent care and accountability risk create karte hain.
- **C.** Sahi: ICN nursing profession ko evidence-informed nursing standards determine and implement karne mein major leadership role assign karta hai. Multidisciplinary input valuable ho sakta hai.
- **D.** Galat: Nursing expertise exclude karna meaningful professional standards development ko undermine karta hai.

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

<details><summary>Answer aur explanation</summary>

**Correct: B. Presence of a female person**

- **A.** Galat: All staff exclude karna specified safeguard nahi.
- **B.** Sahi: Charter is situation mein female person ki presence ensure karne ki safeguard list karta hai. Patient dignity aur privacy bhi maintain honi chahiye.
- **C.** Galat: Public corridor confidential examination ke liye appropriate nahi.
- **D.** Galat: Mandatory video recording privacy risk create kar sakti hai aur charter ka stated safeguard nahi.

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

<details><summary>Answer aur explanation</summary>

**Correct: B. =AVERAGEIF(A2:A11,"Ward B",B2:B11)**

- **A.** Galat: Is formula mein numeric score column par text ward condition lag rahi hai.
- **B.** Sahi: AVERAGEIF pehle ward column mein condition check karta hai, phir matching rows ke numeric scores average karta hai.
- **C.** Galat: COUNTBLANK scores ka average nahi nikalta.
- **D.** Galat: MEDIAN poore score range ka median deta hai, Ward B filter nahi lagata.

**Exam clue / memory trick:** Criteria range aur average range alag ho sakte hain.

**Clinical or academic reference:** [Direct source](https://support.microsoft.com/en-us/excel/functions/averageif-function) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q068. A vendor proposes a new EHR module that meets administrative reporting specifications. Which additional procurement evaluation best checks whether it fits bedside nursing work?

**Question ID:** ETH-M01-068 | **Difficulty:** Medium | **Topic:** Health IT procurement | **Priority:** Important (editorial)

- **A.** Select solely on the visual appearance of sales slides
- **B.** Assume the reporting features meet every clinical requirement
- **C.** Exclude nurses from workflow evaluation
- **D.** Review representative clinical tasks with frontline nursing users before selection

<details><summary>Answer aur explanation</summary>

**Correct: D. Review representative clinical tasks with frontline nursing users before selection**

- **A.** Galat: Sales slides real clinical use prove nahi karti.
- **B.** Galat: Administrative reporting aur bedside care workflows different requirements rakhte hain.
- **C.** Galat: Nurses ko exclude karne se important daily task needs miss ho sakti hain.
- **D.** Sahi: Representative bedside tasks aur frontline users se workflow fit, safety and usability ke issues early detect hote hain.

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

<details><summary>Answer aur explanation</summary>

**Correct: D. Consequentialism**

- **A.** Galat: Virtue ethics character and dispositions focus karta hai.
- **B.** Galat: Legal registration professional authorization process hai, ethical theory nahi.
- **C.** Galat: Deontology duties aur moral rules ko central importance deta hai.
- **D.** Sahi: Consequentialism action ke possible outcomes evaluate karta hai aur ethical judgement mein results central hote hain.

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

<details><summary>Answer aur explanation</summary>

**Correct: D. Firewall**

- **A.** Galat: Keyboard user input device hai.
- **B.** Galat: Monitor visual output device hai, network traffic rules apply nahi karta.
- **C.** Galat: Spreadsheet filter worksheet rows ko display condition se filter karta hai, packets ko nahi.
- **D.** Sahi: Firewall network communications ko security policy rules ke according permit ya deny kar sakta hai.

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

<details><summary>Answer aur explanation</summary>

**Correct: A. Correct programmatic language identification**

- **A.** Sahi: Language identification screen reader ko suitable pronunciation rules select karne mein support kar sakti hai.
- **B.** Galat: Cursor size visual pointing aid hai, language pronunciation metadata nahi.
- **C.** Galat: Watermark visual ownership cue ho sakta hai, language marker nahi.
- **D.** Galat: Empty rows structure change karti hain, language identify nahi karti.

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

<details><summary>Answer aur explanation</summary>

**Correct: D. Organization**

- **A.** Galat: Observation measurements ya findings represent karta hai.
- **B.** Galat: Patient care receive karne wale individual ka resource hai.
- **C.** Galat: CarePlan planned care activities describe karta hai.
- **D.** Sahi: Organization resource institution ya organized group ki identity describe karta hai.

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

<details><summary>Answer aur explanation</summary>

**Correct: B. An effective grievance-redress mechanism**

- **A.** Galat: Clinical sales department personal-data complaints receive and resolve karne ka mechanism nahi.
- **B.** Sahi: Section 8(10) Data Principal grievances resolve karne ka effective mechanism specify karta hai.
- **C.** Galat: Diagnosis list disclose karna privacy ke against ho sakta hai aur redress nahi hai.
- **D.** Galat: Paid subscription grievance resolution ka stated requirement nahi.

**Exam clue / memory trick:** Data grievances ko effective redress chahiye.

**Clinical or academic reference:** [Direct source](https://www.indiacode.nic.in/bitstream/123456789/22037/1/a2023-22.pdf) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q074. A report of possible unsafe care contains identifying patient information. The nurse must raise the concern through an appropriate internal route. Which approach best addresses both professional advocacy and confidentiality?

**Question ID:** ETH-M01-096 | **Difficulty:** Difficult | **Topic:** Ethical governance | **Priority:** Important (editorial)

- **A.** Send the report to unrelated people to maximize its visibility
- **B.** Post the entire record publicly before the concern is evaluated
- **C.** Report the necessary facts through the authorized channel with access limited to appropriate recipients
- **D.** Suppress all reporting because confidentiality always overrides patient safety

<details><summary>Answer aur explanation</summary>

**Correct: C. Report the necessary facts through the authorized channel with access limited to appropriate recipients**

- **A.** Galat: Unrelated people ko sharing legitimate reporting need se exceed karta hai.
- **B.** Galat: Public full record disclosure patient privacy compromise karta hai.
- **C.** Sahi: Authorized safety route mein necessary information share karna concern evaluate karne aur unnecessary disclosure limit karne mein help karta hai. Applicable legal/reporting duties follow karne chahiye.
- **D.** Galat: Confidentiality appropriate authorized safety reporting ko categorically prohibit nahi karti.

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

<details><summary>Answer aur explanation</summary>

**Correct: A. The fiduciary must arrange for both itself and its processor to stop within a reasonable time**

- **A.** Sahi: Section 6(6) reasonable time mein fiduciary aur processor dono se processing stop karwane ko kehta hai unless law authorizes or requires continuation.
- **B.** Galat: Prior lawful processing aur future processing alag hain. Past start future indefinite use justify nahi karta.
- **C.** Galat: Processor continuation ko ignore karna fiduciary ki stated duty meet nahi karta.
- **D.** Galat: Contractor agreement withdrawal ki statutory condition nahi batayi gayi.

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

<details><summary>Answer aur explanation</summary>

**Correct: A. Location**

- **A.** Sahi: Location room, ward, clinic ya other service place describe kar sakta hai.
- **B.** Galat: DeviceRequest device supply ya use ke request ko represent karta hai.
- **C.** Galat: Goal intended outcome represent karta hai.
- **D.** Galat: Practitioner healthcare professional ko represent karta hai.

**Exam clue / memory trick:** Place alag entity hai, provider alag.

**Clinical or academic reference:** [Direct source](https://www.hl7.org/fhir/R4/valueset-resource-types.html) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q077. An authorized electronic care record needs to represent an intended set of future healthcare activities for a person rather than a single completed procedure. Which FHIR R4 resource fits this representation?

**Question ID:** ETH-M01-042 | **Difficulty:** Medium | **Topic:** FHIR care coordination | **Priority:** Important (editorial)

- **A.** Encounter
- **B.** DiagnosticReport
- **C.** CarePlan
- **D.** Procedure

<details><summary>Answer aur explanation</summary>

**Correct: C. CarePlan**

- **A.** Galat: Encounter healthcare interaction represent karta hai.
- **B.** Galat: DiagnosticReport test result interpretation aur related observations organize karta hai.
- **C.** Sahi: CarePlan patient-specific intended care ka structured plan describe karta hai.
- **D.** Galat: Procedure action performed ya being performed ki details represent karta hai, whole intended plan nahi.

**Exam clue / memory trick:** Planned care activities aur performed event ko separate rakho.

**Clinical or academic reference:** [Direct source](https://www.hl7.org/fhir/R4/valueset-resource-types.html) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q078. An institution obstructs an inspection by an inspection body lawfully authorized under enacted section 19(1)(c) of the 2023 nursing commission Act. Which statement matches that section's proviso?

**Question ID:** ETH-M01-036 | **Difficulty:** Medium | **Topic:** Nursing regulation | **Priority:** Important (editorial)

- **A.** It must allow the authorized body access for the inspection
- **B.** Access is always optional if the institution is privately owned
- **C.** Only the institution's own staff may carry out every inspection
- **D.** Inspection authority depends on student consent

<details><summary>Answer aur explanation</summary>

**Correct: A. It must allow the authorized body access for the inspection**

- **A.** Sahi: Authorized inspection agency ko access dena section 19(1)(c) ke proviso mein obligatory bataya gaya hai.
- **B.** Galat: Private ownership se specified inspection duty remove nahi hoti.
- **C.** Galat: Act authorized external inspection arrangements permit karta hai.
- **D.** Galat: Institution inspection authority student consent se defined nahi hai.

**Exam clue / memory trick:** Inspection authorization aur institutional access duty alag samjho.

**Clinical or academic reference:** [Direct source](https://upload.indiacode.nic.in/view-casepdf?id=AC_CEN_12_13_00025_202326_1710407531189&type=act) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q079. A hospital requires an adult outpatient to buy an ordinary prescribed medicine only from its own pharmacy, although an equivalent legitimate outside source is available and no specific safety restriction applies. What does the 2021 charter support?

**Question ID:** ETH-M01-082 | **Difficulty:** Medium | **Topic:** Indian patient charter | **Priority:** Important (editorial)

- **A.** Mandatory purchase exclusively at the highest-priced hospital counter
- **B.** Changing the prescription without clinical authorization to match hospital stock
- **C.** The patient's choice of an appropriate medicine source rather than compulsory hospital purchase
- **D.** Refusal of all future clinical appointments if the patient uses another pharmacy

<details><summary>Answer aur explanation</summary>

**Correct: C. The patient's choice of an appropriate medicine source rather than compulsory hospital purchase**

- **A.** Galat: Highest price ya hospital ownership compulsory purchase ka valid clinical reason nahi.
- **B.** Galat: Prescription change treating authorized clinician ke scope ka issue hai, stock preference ke liye arbitrary change nahi.
- **C.** Sahi: Charter patient ko medicine source choose karne ka right recognize karta hai. Equivalent authorized medicine verify karna aur safe care maintain karna essential rehta hai.
- **D.** Galat: Future care refuse karna inappropriate coercion ho sakta hai.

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

<details><summary>Answer aur explanation</summary>

**Correct: A. Offer constructive feedback and supervised learning support**

- **A.** Sahi: Mentoring se naye nurse ko knowledge aur safe clinical judgement develop karne ka mauka milta hai.
- **B.** Galat: Bina competence checks autonomy dena patient risk badhata hai.
- **C.** Galat: Knowledge rokna development aur teamwork dono ko harm karta hai.
- **D.** Galat: Public humiliation learning ko safe nahi banata.

**Exam clue / memory trick:** Mentorship supportive aur accountable honi chahiye.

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

<details><summary>Answer aur explanation</summary>

**Correct: A. Group X sensitivity is 90% and Group Y sensitivity is 45%, warranting review of the disparity**

- **A.** Sahi: Sensitivity true positives divided by all actual positive cases hai. X 18/20 = 90%, Y 18/40 = 45%. Sampling uncertainty and clinical context separately assess karo.
- **B.** Galat: Equal numerator, unequal denominators se equal rate nahi banta.
- **C.** Galat: Y ka denominator X ke calculation mein apply nahi hota.
- **D.** Galat: Both denominators known hain, sensitivity estimates calculate ki ja sakti hain.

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

<details><summary>Answer aur explanation</summary>

**Correct: B. Re-identification**

- **A.** Galat: Normalization database redundancy manage karti hai.
- **B.** Sahi: Re-identification mein previously de-identified information ko identifiable individual se link kiya jata hai.
- **C.** Galat: Compression storage size kam karti hai.
- **D.** Galat: Visualization data ko diagrams mein display karti hai.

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

<details><summary>Answer aur explanation</summary>

**Correct: B. Coordinate evidence-informed advocacy for safer working conditions through appropriate professional channels**

- **A.** Galat: Staff medical records disclose karna necessary collective advocacy ka substitute nahi aur privacy risk hai.
- **B.** Sahi: Professional associations collective advocacy aur solidarity support kar sakti hain, evidence ke saath safer working conditions promote karna ICN role se aligned hai.
- **C.** Galat: Association advocacy ka matlab automatically legally binding private rules nahi hai.
- **D.** Galat: Common concern professional collective action se address kiya ja sakta hai, international agency exclusive route nahi.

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

<details><summary>Answer aur explanation</summary>

**Correct: C. Respect the dignity of healthcare staff and avoid violence**

- **A.** Galat: Staffing ratio approval patient responsibility list ka part nahi.
- **B.** Galat: Nursing assignments management systems aur clinical competence according manage hote hain.
- **C.** Sahi: Charter patient ko doctors aur staff ki dignity respect karne aur violence avoid karne ki responsibility deta hai.
- **D.** Galat: Other patients ke records publish karna permitted responsibility nahi.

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

<details><summary>Answer aur explanation</summary>

**Correct: C. An itemized bill**

- **A.** Galat: Unsigned total detailed item information provide nahi karta.
- **B.** Galat: Duty roster billing record nahi hai.
- **C.** Sahi: Itemized bill individual services aur charges ka breakdown deta hai, patient ko cost samajhne mein help karta hai.
- **D.** Galat: Payment receipt transaction prove kar sakta hai, detailed charges nahi.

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

### Q087. A nursing analytics table contains a fixed column for encounter identifier, date and numeric duration. Which data category best describes this organized tabular content?

**Question ID:** ETH-M01-097 | **Difficulty:** Easy | **Topic:** Data representation | **Priority:** Important (editorial)

- **A.** Unrelated raw audio
- **B.** Unformatted handwritten narrative
- **C.** Physical examination equipment
- **D.** Structured data

<details><summary>Answer aur explanation</summary>

**Correct: D. Structured data**

- **A.** Galat: Raw audio generally unstructured content hota hai, is table ka description nahi.
- **B.** Galat: Free handwritten narrative fixed tabular fields se different hai.
- **C.** Galat: Equipment physical object hai, data category nahi.
- **D.** Sahi: Defined rows aur consistent columns structured data ki example hain, query karna straightforward ho sakta hai.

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

<details><summary>Answer aur explanation</summary>

**Correct: B. Provide an accessible feedback mechanism and address the physical barrier**

- **A.** Galat: Stranger par dependence privacy aur autonomy ko compromise kar sakti hai.
- **B.** Sahi: Accessible alternative immediate participation enable karta hai aur design barrier fix karna equitable access support karta hai.
- **C.** Galat: Sirf terminal available hona effective access prove nahi karta.
- **D.** Galat: Disability ke basis par exclusion inequitable hai.

**Exam clue / memory trick:** Equal access kabhi kabhi accommodation maangta hai.

**Clinical or academic reference:** [Direct source](https://www.who.int/publications/i/item/9789240093249) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q089. A proposed clinical AI system is highly accurate in a retrospective dataset, but clinicians cannot find clear documented instructions on when its output should not be used or what to do if an unexpected failure occurs. Which governance requirement is most important before routine use?

**Question ID:** ETH-M01-072 | **Difficulty:** Difficult | **Topic:** Responsible AI governance | **Priority:** Important (editorial)

- **A.** Hide limitations to avoid reducing staff confidence
- **B.** Permit each individual user to invent a separate failure pathway
- **C.** Provide clear user-facing limits, failure handling and accountable escalation arrangements
- **D.** Use accuracy alone to replace all implementation safeguards

<details><summary>Answer aur explanation</summary>

**Correct: C. Provide clear user-facing limits, failure handling and accountable escalation arrangements**

- **A.** Galat: Limitations hide karna informed reliance ko undermine karta hai.
- **B.** Galat: Individual improvised pathways inconsistency aur safety risk badha sakte hain.
- **C.** Sahi: Safe deployment ke liye intended limits, unexpected failure response aur accountable escalation clear hona chahiye. Retrospective performance alone practical use safety certify nahi karta.
- **D.** Galat: Accuracy statistical performance ka part hai, failure workflow and clinical risk governance alag hain.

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

<details><summary>Answer aur explanation</summary>

**Correct: D. Assign an accountable data owner and document authorized correction responsibilities**

- **A.** Galat: Valid errors correct na karna inaccurate operational data retain karta hai.
- **B.** Galat: Unlimited alteration integrity risk create karta hai.
- **C.** Galat: Password sharing accountability and access security compromise karta hai.
- **D.** Sahi: Named responsible owner, correction roles aur escalation path consistent data stewardship support karte hain.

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

<details><summary>Answer aur explanation</summary>

**Correct: D. Adequacy and timely provision of hospital facilities**

- **A.** Galat: Dress code clinical learning facilities establish nahi karta.
- **B.** Galat: Architect preference statutory educational criterion nahi hai.
- **C.** Galat: Advertising se clinical placement and hospital capacity prove nahi hoti.
- **D.** Sahi: Section 22(c) hospital facilities present ya stipulated time mein provided honge, is evidence ko assess karta hai.

**Exam clue / memory trick:** Classroom resources aur hospital training facilities separate checks.

**Clinical or academic reference:** [Direct source](https://upload.indiacode.nic.in/view-casepdf?id=AC_CEN_12_13_00025_202326_1710407531189&type=act) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q092. Which FHIR R4 resource represents a desired health outcome that a care team aims to achieve?

**Question ID:** ETH-M01-033 | **Difficulty:** Easy | **Topic:** FHIR resources | **Priority:** Important (editorial)

- **A.** ImagingStudy
- **B.** Specimen
- **C.** AuditEvent
- **D.** Goal

<details><summary>Answer aur explanation</summary>

**Correct: D. Goal**

- **A.** Galat: ImagingStudy diagnostic images ka study structure describe karta hai.
- **B.** Galat: Specimen sample details represent karta hai.
- **C.** Galat: AuditEvent security ya audit-relevant event represent karta hai.
- **D.** Sahi: Goal expected objective describe karta hai, jaise functional recovery outcome.

**Exam clue / memory trick:** Desired outcome ko Goal se model karte hain.

**Clinical or academic reference:** [Direct source](https://www.hl7.org/fhir/R4/valueset-resource-types.html) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q093. According to the enacted wording of section 6(9) of the DPDP Act, 2023, with which body must a Consent Manager be registered?

**Question ID:** ETH-M01-029 | **Difficulty:** Easy | **Topic:** Data protection law | **Priority:** Important (editorial)

- **A.** Data Protection Board of India
- **B.** Indian Nursing Council
- **C.** District hospital pharmacy committee
- **D.** Medical equipment purchase committee

<details><summary>Answer aur explanation</summary>

**Correct: A. Data Protection Board of India**

- **A.** Sahi: Section 6(9) Board ke saath registration specify karta hai. Provision-specific commencement bhi separately check hota hai.
- **B.** Galat: Nursing education regulator consent-manager registration body nahi hai.
- **C.** Galat: Pharmacy committee medicines governance karti hai, statutory data intermediary registration nahi.
- **D.** Galat: Purchasing committee procurement workflow handle karti hai.

**Exam clue / memory trick:** Consent Manager registration ka statutory Board.

**Clinical or academic reference:** [Direct source](https://www.indiacode.nic.in/bitstream/123456789/22037/1/a2023-22.pdf) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q094. A policy committee considers whether aggregate benefits of a program are achieved by placing disproportionate burdens on a vulnerable minority. Which ethical perspective directly encourages examining the effects of power and systemic disadvantage?

**Question ID:** ETH-M01-089 | **Difficulty:** Medium | **Topic:** Ethical reasoning | **Priority:** Important (editorial)

- **A.** Document formatting conventions
- **B.** Only numerical output maximization regardless of distribution
- **C.** Hardware asset accounting
- **D.** Social justice-informed feminist ethics

<details><summary>Answer aur explanation</summary>

**Correct: D. Social justice-informed feminist ethics**

- **A.** Galat: Formatting conventions moral distribution issue address nahi karti.
- **B.** Galat: Only aggregate numbers unequal burden ko overlook kar sakte hain.
- **C.** Galat: Hardware accounting financial tracking hai.
- **D.** Sahi: Social justice-informed feminist ethics power differences, structural inequity aur marginalized groups ke experiences ko examine karti hai.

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

<details><summary>Answer aur explanation</summary>

**Correct: A. Unstructured data**

- **A.** Sahi: Free narrative text predetermined structured schema ke bina ho sakta hai, searchable extraction more complex ho sakta hai.
- **B.** Galat: Hardware networking component hai, narrative data type nahi.
- **C.** Galat: Fixed numeric table structured dataset ki example hai.
- **D.** Galat: Relational keys structured table links define karte hain.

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

<details><summary>Answer aur explanation</summary>

**Correct: A. The charter specifies obtaining informed patient consent before digitization of medical records**

- **A.** Sahi: 2021 charter digitization se pehle informed consent ka point include karta hai. Operational applicability aur other applicable legal provisions separately assess karne hote hain.
- **B.** Galat: Charter digitization ko completely ban nahi karta.
- **C.** Galat: Charter ko every relevant law replace karne wala universal rule nahi samajhna chahiye.
- **D.** Galat: Online publication charter requirement nahi aur confidentiality violate kar sakti hai.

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

<details><summary>Answer aur explanation</summary>

**Correct: C. A signature alone does not establish voluntary informed consent**

- **A.** Galat: Signature document evidence hai lekin coercion ko exclude nahi karta.
- **B.** Galat: Schedule convenience voluntary consent requirement replace nahi karti.
- **C.** Sahi: Voluntary choice consent ka key element hai. Pressure concern ko appropriately and privately assess aur escalate karna chahiye.
- **D.** Galat: Capable patient ki decision authority automatically transfer nahi hoti.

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

<details><summary>Answer aur explanation</summary>

**Correct: C. Provenance**

- **A.** Galat: Appointment scheduled service interaction describe karta hai.
- **B.** Galat: Location physical place describe karta hai.
- **C.** Sahi: Provenance resource origin, participating agents aur relevant generation/update activity ki traceability support karta hai.
- **D.** Galat: Coverage insurance or payment coverage data represent karta hai.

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

<details><summary>Answer aur explanation</summary>

**Correct: A. Notify the responsible supervisor and arrange safe continuity and handover**

- **A.** Sahi: Safe handover ensure karna aur supervisor ko staffing gap batana patient abandonment risk reduce karta hai. Appropriate workload and occupational support bhi management responsibility hai.
- **B.** Galat: Pending tasks delete karna unsafe aur misleading hai.
- **C.** Galat: Uncommunicated departure essential care interrupt kar sakti hai.
- **D.** Galat: Visitor qualified nursing responsibility automatically assume nahi kar sakta.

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

<details><summary>Answer aur explanation</summary>

**Correct: B. Digital certificate**

- **A.** Galat: Plain-text note authority-signed certificate nahi.
- **B.** Sahi: Digital certificate identifier aur public key ke association ko issuing authority ki signed information se establish karta hai.
- **C.** Galat: Screen capture visual evidence hai, public key binding establish nahi.
- **D.** Galat: Worksheet calculations and tabular content ke liye hai.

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

<details><summary>Answer aur explanation</summary>

**Correct: A. Data governance**

- **A.** Sahi: Data governance responsibilities, decision authority, quality and use rules define karta hai.
- **B.** Galat: Medication packaging medicines supply safety se related hai.
- **C.** Galat: Brightness display appearance adjust karta hai, data rules nahi.
- **D.** Galat: Monitor calibration display accuracy ka technical process hai.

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

<details><summary>Answer aur explanation</summary>

**Correct: D. Authorization**

- **A.** Galat: Compression storage size kam karta hai.
- **B.** Galat: Digitization information ko digital representation mein convert karta hai.
- **C.** Galat: Resolution context ke hisab se image detail ya problem solution describe karta hai, permission decision nahi.
- **D.** Sahi: Authorization verified identity ke liye allowed actions decide karti hai.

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

<details><summary>Answer aur explanation</summary>

**Correct: A. Assess site-level readiness and design service pathways suited to local infrastructure and workforce**

- **A.** Sahi: Local readiness assessment connectivity, staffing and care workflow requirements identify karta hai. Design accordingly adjust karna service continuity support karta hai.
- **B.** Galat: Vendor promotion local operational evidence nahi.
- **C.** Galat: Uniform design local limitations ignore kar sakta hai.
- **D.** Galat: Patients par entire technical burden transfer karna inequitable barrier create kar sakta hai.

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

<details><summary>Answer aur explanation</summary>

**Correct: D. The designated grievance officer's contact details in local language and English at a visible place**

- **A.** Galat: Hidden contact grievance access ko ineffective banata hai.
- **B.** Galat: Blank form resolution channel establish nahi karta.
- **C.** Galat: All nurses ke private phone disclosure unnecessary aur inappropriate hai.
- **D.** Sahi: Charter designated grievance officer contact information visible local aur English languages mein provide karne ko kehta hai.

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

<details><summary>Answer aur explanation</summary>

**Correct: D. Treat the file as unverified and arrange integrity investigation or authorized retransmission**

- **A.** Galat: Arbitrary editing evidence corrupt kar sakti hai aur unsafe hai.
- **B.** Galat: Same filename content match establish nahi karta.
- **C.** Galat: File open ho jana accurate content prove nahi karta.
- **D.** Sahi: Checksum mismatch alteration ya transfer problem indicate kar sakta hai. Verification se pehle file ko reliable source nahi treat karna chahiye.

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

<details><summary>Answer aur explanation</summary>

**Correct: D. AuditEvent**

- **A.** Galat: FamilyMemberHistory family health history represent karta hai.
- **B.** Galat: NutritionOrder diet ya feeding order describe karta hai.
- **C.** Galat: CommunicationRequest message send karne ki request represent karta hai, security audit record nahi.
- **D.** Sahi: AuditEvent security, privacy aur operational audit ke relevant events represent kar sakta hai.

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

<details><summary>Answer aur explanation</summary>

**Correct: B. Treat the barrier as unresolved and validate the complete keyboard workflow after correction**

- **A.** Galat: Colour correction keyboard focus trap directly solve nahi karti.
- **B.** Sahi: Automated scan limited checks karta hai. Real keyboard task failure important accessibility defect hai, complete workflow correction and revalidation needed hai.
- **C.** Galat: Automated pass real interaction success guarantee nahi karta.
- **D.** Galat: Avoidance alternative available na hone par exclusion create karta hai.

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

<details><summary>Answer aur explanation</summary>

**Correct: B. Quasi-identifier**

- **A.** Galat: Display unit presentation format hai.
- **B.** Sahi: Quasi-identifier other information ke saath combine hone par identity infer karne mein contribute kar sakta hai.
- **C.** Galat: Formula operator calculation relation define karta hai.
- **D.** Galat: Password hint credential recovery prompt hota hai, demographic indirect identifier nahi.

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

<details><summary>Answer aur explanation</summary>

**Correct: D. COUNTBLANK**

- **A.** Galat: AVERAGE arithmetic mean nikalta hai.
- **B.** Galat: SUM numeric total deta hai.
- **C.** Galat: MEDIAN ordered values ka middle calculate karta hai.
- **D.** Sahi: COUNTBLANK specified range mein empty cells count karta hai. Empty text return karne wali formula cells bhi count ho sakti hain.

**Exam clue / memory trick:** Blank ko zero value ke saath confuse mat karo.

**Clinical or academic reference:** [Direct source](https://support.microsoft.com/en-us/excel/functions/countblank-function) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>

### Q110. Which term describes replacing direct personal identifiers with alternative codes to reduce immediate identification while a linkage may still exist?

**Question ID:** ETH-M01-052 | **Difficulty:** Easy | **Topic:** Data privacy | **Priority:** Important (editorial)

- **A.** Unrestricted publication
- **B.** Index sorting
- **C.** Pseudonymization
- **D.** Lossless compression

<details><summary>Answer aur explanation</summary>

**Correct: C. Pseudonymization**

- **A.** Galat: Publication data share karna hai, identifier replacement nahi.
- **B.** Galat: Index sorting order change karta hai, identifiers hide nahi.
- **C.** Sahi: Pseudonymization direct identifiers replace karke exposure reduce karta hai, lekin linkage ya re-identification possibility reh sakti hai.
- **D.** Galat: Lossless compression original data recoverable form mein compress karta hai, privacy protection automatically nahi.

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

<details><summary>Answer aur explanation</summary>

**Correct: B. Cryptographic digital signature**

- **A.** Galat: Colour cosmetic property hai.
- **B.** Sahi: Digital signature correctly verified ho to document change detect karne aur signer origin authentication mein support karti hai.
- **C.** Galat: Filename badalne se origin or data integrity verify nahi hota.
- **D.** Galat: Print copy cryptographic origin verification nahi hai.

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

<details><summary>Answer aur explanation</summary>

**Correct: B. Validation results separately for the relevant age groups with adequate sample information**

- **A.** Galat: Developer count patient group performance nahi batata.
- **B.** Sahi: Group-wise validation metrics aur sample context se unequal error patterns identify ho sakte hain.
- **C.** Galat: Installation date performance by group establish nahi karti.
- **D.** Galat: Overall score repeat karna subgroup evidence add nahi karta.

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

<details><summary>Answer aur explanation</summary>

**Correct: B. A suitably qualified and trained person to monitor and manage the patient's condition until handover**

- **A.** Galat: Driver ki role aur clinical competence alag issue hain. Required monitoring ke liye trained care chahiye.
- **B.** Sahi: Charter trained qualified person ko referral journey mein monitoring and management ke liye arrange karne ki expectation describe karta hai.
- **C.** Galat: Referral letter care continuity replace nahi karta.
- **D.** Galat: Billing clerk qualification automatically clinical monitoring establish nahi karti.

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

<details><summary>Answer aur explanation</summary>

**Correct: A. Patch management**

- **A.** Sahi: Patch management approved updates ka controlled lifecycle cover karta hai, installation and verification included.
- **B.** Galat: Barcode generation machine-readable label banata hai.
- **C.** Galat: Text indexing lookup optimize karta hai.
- **D.** Galat: Data entry information record karna hai.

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

### Q116. An authorized extraction contains dates in multiple text formats and ward names with inconsistent case. Before loading them into an analysis repository, which ETL stage should convert these fields into agreed representations?

**Question ID:** ETH-M01-114 | **Difficulty:** Medium | **Topic:** Data processing workflow | **Priority:** Important (editorial)

- **A.** Transform
- **B.** Load without validation
- **C.** Print
- **D.** Authenticate the final reader only

<details><summary>Answer aur explanation</summary>

**Correct: A. Transform**

- **A.** Sahi: Transform stage data clean and standardize karti hai according to defined rules. Original source and change logic traceable rehna chahiye.
- **B.** Galat: Unchecked load inconsistent fields propagate kar sakta hai.
- **C.** Galat: Printing data representations standardize nahi karta.
- **D.** Galat: Reader authentication access control hai, formatting transformation nahi.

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

<details><summary>Answer aur explanation</summary>

**Correct: C. The Data Fiduciary remains responsible for statutory compliance notwithstanding the contrary agreement**

- **A.** Galat: Contract statutory responsibility ko remove nahi kar sakta as provision describes.
- **B.** Galat: Affected patient processing compliance ke liye hospital ka substitute nahi.
- **C.** Sahi: Section 8(1) processing by itself ya behalf par vendor se ho, contrary agreement ke bawajood fiduciary responsibility retain karta hai.
- **D.** Galat: Responsibility digital processing context ki hai, manual-only distinction incorrect hai.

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

<details><summary>Answer aur explanation</summary>

**Correct: C. Facilitate understandable and relevant information about the procedure, risks and expected charges before decision**

- **A.** Galat: Late billing information decision making ko support nahi karti.
- **B.** Galat: Questions prevent karna informed participation ke against hai.
- **C.** Sahi: Charter relevant investigation, benefits or complications aur expected costs ki information patient ko informed decision se pehle provide karne ka right list karta hai.
- **D.** Galat: Payment alone risks and care information missing chhodta hai.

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

### Q120. An authorized training dashboard initially imports one row per participant per session. After a transformation update, multiple sessions are collapsed into one row per participant, but the dashboard still calls its row count total sessions. What is the correct review?

**Question ID:** ETH-M01-119 | **Difficulty:** Difficult | **Topic:** Data processing workflow | **Priority:** Important (editorial)

- **A.** The aggregation changed the unit of analysis, so the session measure must be recalculated from appropriate session-level data
- **B.** The row-count metric remains valid because participant names are unchanged
- **C.** Multiply the new row count by an arbitrary constant
- **D.** Change the dashboard heading font and approve the result

<details><summary>Answer aur explanation</summary>

**Correct: A. The aggregation changed the unit of analysis, so the session measure must be recalculated from appropriate session-level data**

- **A.** Sahi: Participant-level aggregation se rows ka meaning session se participant mein change ho gaya. Correct session total appropriate granular data or valid aggregation se calculate karna hoga.
- **B.** Galat: Names unchanged hone se row definition unchanged prove nahi hoti.
- **C.** Galat: Arbitrary multiplier actual session attendance variation represent nahi karta.
- **D.** Galat: Formatting metric definition problem fix nahi karti.

**Exam clue / memory trick:** Always verify the unit of observation after aggregation.

**Clinical or academic reference:** [Direct source](https://openstax.org/books/foundations-information-systems/pages/3-1-data-types-database-management-systems-and-tools-for-managing-data) (original practice, not historical provenance).

**YouTube MCQ practice:** Verification pending. No exact-item video or timestamp claimed.

</details>
