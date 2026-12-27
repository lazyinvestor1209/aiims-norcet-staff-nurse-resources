# Professional Ethics, Law and Nursing Informatics Mock 03 — candidate Q061–Q080

**Non-scoring draft.** Claim8117130291. Source-based original practice; final whole-board screening pending.

### Q061. Which SNOMED CT description type is intended to represent the meaning of a concept unambiguously, independent of the context in which it is used?

**Question ID:** PELI-M03-20261227-061 | **Difficulty:** Easy | **Topic:** SNOMED fully specified name unambiguous meaning | **Priority:** Important (editorial)

- **A.** Fully Specified Name
- **B.** Hospital local room number
- **C.** Patient's registration number
- **D.** Free-text narrative without a concept link

<details><summary>Answer and explanation</summary>

**Correct: A. Fully Specified Name**

- **A.** Correct: A Fully Specified Name clarifies the specific meaning of a clinical concept, helping users understand which concept is intended even when similar words exist.
- **B.** Incorrect: A room number identifies a place, not a clinical concept's meaning.
- **C.** Incorrect: A registration number identifies a person or record, not a terminology concept.
- **D.** Incorrect: Free text without a concept link can be useful but does not serve the specified SNOMED description function.

**Academic reference:** [Direct source](https://docs.snomed.org/snomed-international-documents/snomed-ct-glossary/f/fully-specified-name)

</details>

### Q062. In SNOMED CT, what does a description connect to a human-readable term?

**Question ID:** PELI-M03-20261227-062 | **Difficulty:** Easy | **Topic:** SNOMED description association | **Priority:** Important (editorial)

- **A.** An unrelated hospital billing invoice
- **B.** A particular terminology concept
- **C.** Only the patient's appointment date
- **D.** Only a nurse's employment contract

<details><summary>Answer and explanation</summary>

**Correct: B. A particular terminology concept**

- **A.** Incorrect: A billing document does not define the clinical concept linked to a term.
- **B.** Correct: Descriptions associate a human-readable term with the concept representing its clinical meaning. A concept can have multiple descriptions.
- **C.** Incorrect: Dates are clinical or administrative values rather than the terminology meaning linked by a description.
- **D.** Incorrect: Employment contracts are not part of a clinical terminology's description mechanism.

**Academic reference:** [Direct source](https://docs.snomed.org/snomed-international-documents/snomed-ct-glossary/d/description)

</details>

### Q063. Which SNOMED CT relationship type provides the principal hierarchy relating more specific and broader clinical concepts?

**Question ID:** PELI-M03-20261227-063 | **Difficulty:** Easy | **Topic:** SNOMED concept hierarchy IS-A | **Priority:** Important (editorial)

- **A.** Scheduled-at
- **B.** Written-for
- **C.** IS-A
- **D.** Paid-by

<details><summary>Answer and explanation</summary>

**Correct: C. IS-A**

- **A.** Incorrect: Scheduling identifies a time or location instead of a subtype relationship.
- **B.** Incorrect: A recipient or writer association does not establish that one concept is a kind of another.
- **C.** Correct: IS-A expresses a subtype relationship: a more specific concept belongs under a broader concept. This enables retrieval and reasoning across related terminology.
- **D.** Incorrect: Payment relationships are administrative rather than the terminology hierarchy.

**Academic reference:** [Direct source](https://docs.snomed.org/snomed-ct-specifications/snomed-ct-editorial-guide/readme/concept-model-overview/root-and-top-level-concepts)

</details>

### Q064. Which SNOMED CT mechanism identifies a preferred or acceptable term for a concept in a particular language or dialect?

**Question ID:** PELI-M03-20261227-064 | **Difficulty:** Easy | **Topic:** SNOMED preferred terms language reference set | **Priority:** Important (editorial)

- **A.** A patient's medication order
- **B.** A hospital stock register
- **C.** A clinical procedure completion date
- **D.** A language reference set

<details><summary>Answer and explanation</summary>

**Correct: D. A language reference set**

- **A.** Incorrect: Medication orders express prescribed treatment rather than how terminology labels should be displayed.
- **B.** Incorrect: Stock registers track supplies, not preferred terms.
- **C.** Incorrect: Procedure times record events rather than terminology preferences.
- **D.** Correct: Language reference sets indicate acceptability of descriptions in a specified language context. This supports consistent display without changing the underlying concept.

**Academic reference:** [Direct source](https://docs.snomed.org/snomed-ct-practical-guides/snomed-ct-reference-set-guide/5-reference-set-types)

</details>

### Q065. Which HL7 FHIR R4 resource is intended to represent a predicted patient outcome together with its likelihood?

**Question ID:** PELI-M03-20261227-065 | **Difficulty:** Easy | **Topic:** FHIR R4 RiskAssessment scope | **Priority:** Important (editorial)

- **A.** RiskAssessment
- **B.** Organization
- **C.** Specimen
- **D.** MedicationDispense

<details><summary>Answer and explanation</summary>

**Correct: A. RiskAssessment**

- **A.** Correct: RiskAssessment represents a possible future outcome and its estimated likelihood, based on relevant information considered during the assessment.
- **B.** Incorrect: Organization describes an institutional entity rather than a predicted clinical outcome.
- **C.** Incorrect: Specimen represents a collected sample, not the estimated risk of a future event.
- **D.** Incorrect: MedicationDispense records supply of a medicine, not prognosis.

**Academic reference:** [Direct source](https://hl7.org/fhir/R4/riskassessment-definitions.html)

</details>

### Q066. Which HL7 FHIR R4 resource records a clinical assessment performed to identify problems before planning management?

**Question ID:** PELI-M03-20261227-066 | **Difficulty:** Easy | **Topic:** FHIR R4 ClinicalImpression scope | **Priority:** Important (editorial)

- **A.** Location
- **B.** ClinicalImpression
- **C.** Invoice
- **D.** Device

<details><summary>Answer and explanation</summary>

**Correct: B. ClinicalImpression**

- **A.** Incorrect: Location represents a physical place of care rather than an assessment.
- **B.** Correct: ClinicalImpression describes the clinician's assessment of potential problems and supports subsequent planning. It is distinct from administrative billing or a device record.
- **C.** Incorrect: Invoice represents financial billing information rather than clinical assessment.
- **D.** Incorrect: Device describes a medical device, not a patient's clinical reasoning record.

**Academic reference:** [Direct source](https://hl7.org/fhir/R4/clinicalimpression.html)

</details>

### Q067. A patient reports regularly using a hearing aid at home. Which FHIR R4 resource is specifically intended to represent such reported device use?

**Question ID:** PELI-M03-20261227-067 | **Difficulty:** Easy | **Topic:** FHIR R4 DeviceUseStatement | **Priority:** Important (editorial)

- **A.** DiagnosticReport
- **B.** MedicationStatement
- **C.** DeviceUseStatement
- **D.** DeviceRequest

<details><summary>Answer and explanation</summary>

**Correct: C. DeviceUseStatement**

- **A.** Incorrect: DiagnosticReport groups diagnostic findings, not reported assistive-device use.
- **B.** Incorrect: MedicationStatement describes reported use of medication rather than a device.
- **C.** Correct: DeviceUseStatement represents recorded use reported by a patient or other source. A hearing aid is an example of an assistive device that can be described this way.
- **D.** Incorrect: DeviceRequest records a request for device use rather than a report that it is already used.

**Academic reference:** [Direct source](https://hl7.org/fhir/R4/deviceusestatement.html)

</details>

### Q068. A nurse records that an authorized medicine dose was actually administered to a patient. Which FHIR R4 resource represents the event rather than the prescription?

**Question ID:** PELI-M03-20261227-068 | **Difficulty:** Easy | **Topic:** FHIR R4 medication request versus administration | **Priority:** Important (editorial)

- **A.** MedicationRequest
- **B.** MedicationDispense
- **C.** Medication
- **D.** MedicationAdministration

<details><summary>Answer and explanation</summary>

**Correct: D. MedicationAdministration**

- **A.** Incorrect: MedicationRequest describes the order and instructions, not proof that they were carried out.
- **B.** Incorrect: MedicationDispense represents supply, which does not prove the patient received the dose.
- **C.** Incorrect: Medication describes the medication product rather than the administration event.
- **D.** Correct: MedicationAdministration captures the event of delivering medication, with relevant timing and context. It may reference the authorizing prescription.

**Academic reference:** [Direct source](https://hl7.org/fhir/R4/medicationadministration.html)

</details>

### Q069. A nurse selects a familiar short synonym in a coded clinical record. The software shows two SNOMED CT concepts associated with that same displayed phrase. What should the nurse do?

**Question ID:** PELI-M03-20261227-069 | **Difficulty:** Medium | **Topic:** SNOMED synonym ambiguity context | **Priority:** Important (editorial)

- **A.** Check the fully specified names and clinical context before selecting the intended concept
- **B.** Select the first result because synonyms must always be unique
- **C.** Record both concepts as proven diagnoses without assessment
- **D.** Delete the underlying concept identifiers and keep only the ambiguous term

<details><summary>Answer and explanation</summary>

**Correct: A. Check the fully specified names and clinical context before selecting the intended concept**

- **A.** Correct: A synonym can be associated with more than one concept. Checking the unambiguous concept meaning and the actual clinical context prevents selection of the wrong coded finding.
- **B.** Incorrect: Synonyms are not necessarily unique, so choosing the first displayed result can introduce error.
- **C.** Incorrect: A matching phrase does not establish that both meanings apply to the patient.
- **D.** Incorrect: Deleting identifiers reduces the ability of systems to interpret the recorded meaning consistently.

**Academic reference:** [Direct source](https://docs.snomed.org/snomed-international-documents/snomed-ct-glossary/s/synonym)

</details>

### Q070. An electronic record displays different accepted English terms for the same SNOMED CT concept in two language settings. Which data feature preserves the shared clinical meaning despite the display difference?

**Question ID:** PELI-M03-20261227-070 | **Difficulty:** Medium | **Topic:** SNOMED same concept different language terms | **Priority:** Important (editorial)

- **A.** Replacing the clinical meaning based on the user's language
- **B.** The same underlying concept identifier with context-specific preferred terms
- **C.** Assigning an unrelated code each time a label changes
- **D.** Using only the displayed word without a concept reference

<details><summary>Answer and explanation</summary>

**Correct: B. The same underlying concept identifier with context-specific preferred terms**

- **A.** Incorrect: Language preferences affect how the concept is displayed, not the patient's actual clinical finding.
- **B.** Correct: The concept identifier links descriptions that represent the same clinical meaning; language reference sets choose the appropriate preferred display term. Different wording need not mean a different finding.
- **C.** Incorrect: A new unrelated identifier would change or confuse the coded meaning.
- **D.** Incorrect: Display text alone may become ambiguous or inconsistent across languages.

**Academic reference:** [Direct source](https://docs.snomed.org/snomed-ct-practical-guides/snomed-ct-reference-set-guide/5-reference-set-types)

</details>

### Q071. A historic clinical note contains a term whose SNOMED CT description is now inactive. What should an updated entry interface do with that description for new records?

**Question ID:** PELI-M03-20261227-071 | **Difficulty:** Medium | **Topic:** SNOMED inactive description historical records | **Priority:** Important (editorial)

- **A.** Treat the inactive term as a newly recommended preferred term
- **B.** Invent a different clinical finding to replace the old word
- **C.** Keep historical meaning available but avoid offering the inactive description for new current entries
- **D.** Delete all historic records containing the term

<details><summary>Answer and explanation</summary>

**Correct: C. Keep historical meaning available but avoid offering the inactive description for new current entries**

- **A.** Incorrect: Inactive status indicates the description is no longer intended for current use.
- **B.** Incorrect: Inventing a different finding compromises the clinical record.
- **C.** Correct: Inactive descriptions may remain in historical records, but should not be returned by current entry searches. This preserves history while guiding accurate new recording.
- **D.** Incorrect: Deleting earlier records loses valid clinical documentation.

**Academic reference:** [Direct source](https://docs.snomed.org/snomed-international-documents/snomed-ct-glossary/i/inactive-description)

</details>

### Q072. A terminology update identifies that a concept used in older electronic records has become inactive. Which SNOMED mechanism can help identify related current concepts where available?

**Question ID:** PELI-M03-20261227-072 | **Difficulty:** Medium | **Topic:** SNOMED historical association purpose | **Priority:** Important (editorial)

- **A.** The user's email address list
- **B.** Current ward bed allocation
- **C.** The original prescription printer log
- **D.** Historical Association Reference Sets

<details><summary>Answer and explanation</summary>

**Correct: D. Historical Association Reference Sets**

- **A.** Incorrect: Email addresses identify users but do not map terminology concepts across releases.
- **B.** Incorrect: Bed allocation describes location, not clinical terminology relationships.
- **C.** Incorrect: Printer logs record activity rather than the semantic relationship between concepts.
- **D.** Correct: Historical association sets can link inactive concepts to active concepts associated with their same, similar or possible meaning. The type of association should be checked before selecting an update.

**Academic reference:** [Direct source](https://docs.snomed.org/snomed-ct-practical-guides/snomed-ct-terminology-services-guide/4-terminology-service-types/4.11-get-history-data)

</details>

### Q073. A patient's record must display a visible precaution before staff begin a routine activity, rather than document a specific interaction between two proposed clinical actions. Which FHIR R4 resource is designed for such a general warning?

**Question ID:** PELI-M03-20261227-073 | **Difficulty:** Medium | **Topic:** FHIR R4 Flag vs DetectedIssue point of care warning | **Priority:** Important (editorial)

- **A.** Flag
- **B.** Encounter
- **C.** RiskAssessment
- **D.** Specimen

<details><summary>Answer and explanation</summary>

**Correct: A. Flag**

- **A.** Correct: Flag can present warnings or notifications to people involved in care when information must be noticed before an activity. Specific proposed-action conflicts are the scope of DetectedIssue.
- **B.** Incorrect: Encounter describes a healthcare interaction and is not the dedicated warning resource.
- **C.** Incorrect: RiskAssessment estimates possible outcomes and likelihood rather than simply presenting a general notification.
- **D.** Incorrect: Specimen represents a collected sample and is unrelated to a safety warning.

**Academic reference:** [Direct source](https://hl7.org/fhir/R4/flag.html)

</details>

### Q074. Decision support identifies a potential interaction between two proposed medicines. Which FHIR R4 resource represents that clinical concern?

**Question ID:** PELI-M03-20261227-074 | **Difficulty:** Medium | **Topic:** FHIR R4 DetectedIssue clinical conflict | **Priority:** Important (editorial)

- **A.** DeviceUseStatement
- **B.** DetectedIssue
- **C.** Location
- **D.** Practitioner

<details><summary>Answer and explanation</summary>

**Correct: B. DetectedIssue**

- **A.** Incorrect: DeviceUseStatement records reported device use, not a medication interaction.
- **B.** Correct: DetectedIssue represents actual or potential problems with clinical actions, including interactions between proposed therapies. The warning needs appropriate review, not automatic clinical action.
- **C.** Incorrect: Location represents a physical place, not a conflict between treatments.
- **D.** Incorrect: Practitioner identifies a healthcare professional rather than a clinical issue.

**Academic reference:** [Direct source](https://www.hl7.org/fhir/R4/detectedissue.html)

</details>

### Q075. A nurse discovers a MedicationAdministration record was created against the wrong event and is not clinically valid. Which status in FHIR R4 explicitly marks the resource as invalid because it was entered erroneously?

**Question ID:** PELI-M03-20261227-075 | **Difficulty:** Medium | **Topic:** FHIR R4 administration entered-in-error status | **Priority:** Important (editorial)

- **A.** in-progress
- **B.** on-hold
- **C.** entered-in-error
- **D.** completed

<details><summary>Answer and explanation</summary>

**Correct: C. entered-in-error**

- **A.** Incorrect: In-progress suggests an ongoing administration rather than an incorrect record.
- **B.** Incorrect: On-hold indicates a pause or hold, not an erroneous resource.
- **C.** Correct: The entered-in-error status indicates that the resource should not be treated as a valid clinical record. Corrections should follow authorized documentation and audit procedures.
- **D.** Incorrect: Completed would indicate an administration that has finished and could falsely appear valid.

**Academic reference:** [Direct source](https://hl7.org/fhir/R4/medicationadministration-definitions.html)

</details>

### Q076. A caregiver, rather than the patient, reports that the patient uses a walking aid. Which DeviceUseStatement field is specifically intended to represent who made the statement?

**Question ID:** PELI-M03-20261227-076 | **Difficulty:** Medium | **Topic:** FHIR R4 device use source | **Priority:** Important (editorial)

- **A.** subject
- **B.** identifier
- **C.** status
- **D.** source

<details><summary>Answer and explanation</summary>

**Correct: D. source**

- **A.** Incorrect: Subject describes whose device use is recorded, not who reported it.
- **B.** Incorrect: Identifier distinguishes the statement itself rather than the source of its assertion.
- **C.** Incorrect: Status indicates the state of use or the validity of the statement.
- **D.** Correct: The source identifies the person or practitioner who made the statement; the subject is the patient using the device. This distinction preserves the provenance of a report.

**Academic reference:** [Direct source](https://hl7.org/fhir/R4/deviceusestatement.html)

</details>

### Q077. A thermometer fails during a measurement and the clinical system cannot provide a valid numeric temperature. If an FHIR Observation is recorded, which field directly represents why the expected value is missing?

**Question ID:** PELI-M03-20261227-077 | **Difficulty:** Difficult | **Topic:** FHIR R4 Observation unavailable measurement | **Priority:** Important (editorial)

- **A.** Observation.dataAbsentReason
- **B.** Observation.valueQuantity set to zero
- **C.** Observation.interpretation always set to normal
- **D.** Observation.code replaced by the patient's identifier

<details><summary>Answer and explanation</summary>

**Correct: A. Observation.dataAbsentReason**

- **A.** Correct: DataAbsentReason provides a reason for the missing expected result. A failed measurement should not be represented as a measured numeric value or as normal.
- **B.** Incorrect: Zero would be an invented result and could be clinically misleading.
- **C.** Incorrect: No valid measurement exists to interpret as normal.
- **D.** Incorrect: Observation.code identifies what was observed, not which patient had a missing result.

**Academic reference:** [Direct source](https://www.hl7.org/fhir/R4/observation.profile.xml.html)

</details>

### Q078. A long-running infusion was started and is now temporarily paused while the clinical team addresses a problem; the record is not erroneous. Which status most accurately represents this administration state in FHIR R4?

**Question ID:** PELI-M03-20261227-078 | **Difficulty:** Difficult | **Topic:** FHIR R4 MedicationAdministration status paused infusion | **Priority:** Important (editorial)

- **A.** not-done
- **B.** on-hold
- **C.** completed
- **D.** entered-in-error

<details><summary>Answer and explanation</summary>

**Correct: B. on-hold**

- **A.** Incorrect: Not-done generally indicates that administration did not occur, whereas this infusion had already started.
- **B.** Correct: An ongoing administration may be paused temporarily; on-hold represents this state. It is not the same as completing the infusion or marking the record invalid.
- **C.** Incorrect: Completed would suggest administration has ended successfully, which is not the described situation.
- **D.** Incorrect: Entered-in-error applies to an invalid recorded resource, not a valid paused treatment.

**Academic reference:** [Direct source](https://hl7.org/fhir/R4/medicationadministration-definitions.html)

</details>

### Q079. A risk estimate is documented, but reviewers cannot identify which measured findings were used to calculate it. Which FHIR RiskAssessment element is intended for references to source information considered in the assessment?

**Question ID:** PELI-M03-20261227-079 | **Difficulty:** Difficult | **Topic:** FHIR R4 RiskAssessment basis traceability | **Priority:** Important (editorial)

- **A.** identifier only
- **B.** status only
- **C.** basis
- **D.** prediction.outcome only

<details><summary>Answer and explanation</summary>

**Correct: C. basis**

- **A.** Incorrect: An identifier locates the risk assessment record, not the supporting clinical inputs.
- **B.** Incorrect: Status identifies the stage or validity of the record rather than documenting its evidence.
- **C.** Correct: The basis element references supporting information such as observations, conditions and other resources considered in the assessment. This supports review of how an estimate was derived.
- **D.** Incorrect: The predicted outcome identifies what may happen but does not establish the source data considered.

**Academic reference:** [Direct source](https://hl7.org/fhir/R4/riskassessment-definitions.html)

</details>

### Q080. A clinical system is importing old medication records. One entry is a historical patient's report of taking a drug; another is an actual nurse-documented administration tied to a prescription. How should the records be represented to avoid implying proof of administration where none exists?

**Question ID:** PELI-M03-20261227-080 | **Difficulty:** Difficult | **Topic:** FHIR R4 interpretation distinction source not valid reason | **Priority:** Important (editorial)

- **A.** Convert both to MedicationAdministration with no indication of source
- **B.** Treat both as active MedicationRequest orders
- **C.** Delete the report because it is not a nurse-observed dose
- **D.** Retain the patient's report as MedicationStatement and actual administration as MedicationAdministration

<details><summary>Answer and explanation</summary>

**Correct: D. Retain the patient's report as MedicationStatement and actual administration as MedicationAdministration**

- **A.** Incorrect: Converting reports into documented events falsely increases certainty about administration.
- **B.** Incorrect: Neither report nor completed administration necessarily establishes a new active order.
- **C.** Incorrect: Historical use reports can be clinically relevant and should be retained with appropriate provenance.
- **D.** Correct: MedicationStatement reflects a report that a medicine is or was used, while MedicationAdministration records the administration event. Keeping the distinction helps clinicians reconcile medication history without treating a report as a verified administered dose.

**Academic reference:** [Direct source](https://hl7.org/fhir/R4/medicationadministration.html)

</details>

