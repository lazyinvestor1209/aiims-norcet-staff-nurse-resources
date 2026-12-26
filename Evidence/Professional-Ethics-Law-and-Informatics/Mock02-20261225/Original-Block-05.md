# Professional Ethics, Law and Clinical Informatics Mock 02 — original draft block 5

**DRAFT — unscored archive, not for publication directly.** Original 20 chapter-only candidates, 8 Easy / 8 Medium / 4 Difficult, independently worded; evidence and semantic review before selected release. No generic aptitude/GK.

### Q081. In HL7 FHIR R4, which resource represents the people and organizations participating in coordination and delivery of a patient's care as a defined team?

**Question ID:** ETH-M02-081 | **Difficulty:** Easy | **Topic:** Clinical exchange resources | **Priority:** Important (editorial)

- **A.** DiagnosticReport
- **B.** MedicationDispense
- **C.** CareTeam
- **D.** Specimen

<details><summary>Answer aur explanation</summary>

**Correct: C. CareTeam**

- **A.** Galat: DiagnosticReport findings/interpreted test reports represent karta hai.
- **B.** Galat: MedicationDispense supplied medication event hai.
- **C.** Sahi: CareTeam members and roles in patient care coordination represent karta hai.
- **D.** Galat: Specimen collected biological sample describe karta hai.

**Exam clue:** Use CareTeam for coordinated care participants.

**Academic reference:** [Direct source](https://hl7.org/fhir/R4/careteam.html)

**YouTube MCQ practice:** Exact item playback and timestamp pending.

</details>

### Q082. In HL7 FHIR R4, which resource represents an action that has been, or is being, performed on a patient, such as a recorded wound dressing intervention?

**Question ID:** ETH-M02-082 | **Difficulty:** Easy | **Topic:** Procedure documentation | **Priority:** Important (editorial)

- **A.** ServiceRequest for a future intervention
- **B.** Procedure
- **C.** Appointment
- **D.** MedicationRequest

<details><summary>Answer aur explanation</summary>

**Correct: B. Procedure**

- **A.** Galat: ServiceRequest intended/order for service describe karta hai, performance event not itself.
- **B.** Sahi: Procedure actual performed clinical action describe karta hai, documentation status as applicable.
- **C.** Galat: Appointment scheduling event hai.
- **D.** Galat: MedicationRequest medicine order hai, actual wound intervention not.

**Exam clue:** Use Procedure for an actually performed intervention.

**Academic reference:** [Direct source](https://hl7.org/fhir/R4/procedure.html)

**YouTube MCQ practice:** Exact item playback and timestamp pending.

</details>

### Q083. A nurse completes a standardized electronic falls-risk questionnaire with the patient's answers. Which FHIR R4 resource is specifically intended to represent answers to a defined questionnaire?

**Question ID:** ETH-M02-083 | **Difficulty:** Easy | **Topic:** Questionnaire response | **Priority:** Important (editorial)

- **A.** Location
- **B.** Questionnaire defining the questions
- **C.** QuestionnaireResponse
- **D.** PractitionerRole

<details><summary>Answer aur explanation</summary>

**Correct: C. QuestionnaireResponse**

- **A.** Galat: Location care place detail hai.
- **B.** Galat: Questionnaire question template hai not recorded answers.
- **C.** Sahi: QuestionnaireResponse completed or in-progress answers represent karta hai; Questionnaire defines structure and allowed responses.
- **D.** Galat: PractitionerRole professional role and organization relationship describe karta hai.

**Exam clue:** QuestionnaireResponse contains answers, not the questionnaire definition.

**Academic reference:** [Direct source](https://hl7.org/fhir/R4/questionnaireresponse.html)

**YouTube MCQ practice:** Exact item playback and timestamp pending.

</details>

### Q084. Which FHIR R4 resource is designed to index and describe an existing clinical document or scanned record so it can be located or retrieved by an authorized healthcare system?

**Question ID:** ETH-M02-084 | **Difficulty:** Easy | **Topic:** Clinical document indexing | **Priority:** Important (editorial)

- **A.** Observation
- **B.** DocumentReference
- **C.** MedicationRequest
- **D.** CareTeam

<details><summary>Answer aur explanation</summary>

**Correct: B. DocumentReference**

- **A.** Galat: Observation discrete finding or measurement describe karta hai.
- **B.** Sahi: DocumentReference clinical document metadata and content reference provide karta hai; authorization remains separately enforced.
- **C.** Galat: MedicationRequest order/request hai.
- **D.** Galat: CareTeam involved people/organizations describe karta hai.

**Exam clue:** DocumentReference indexes a document for retrieval.

**Academic reference:** [Direct source](https://hl7.org/fhir/R4/documentreference.html)

**YouTube MCQ practice:** Exact item playback and timestamp pending.

</details>

### Q085. Which HL7 FHIR R4 resource is designed to express a patient's choices permitting or restricting healthcare information actions under a specified policy context?

**Question ID:** ETH-M02-085 | **Difficulty:** Easy | **Topic:** Digital consent representation | **Priority:** Important (editorial)

- **A.** Consent
- **B.** Specimen
- **C.** Encounter
- **D.** Device

<details><summary>Answer aur explanation</summary>

**Correct: A. Consent**

- **A.** Sahi: Consent patient choices and actors/purpose/time restrictions represent karta hai; actual authorization must be validated by applicable workflow.
- **B.** Galat: Specimen biological sample data hai.
- **C.** Galat: Encounter healthcare interaction describe karta hai.
- **D.** Galat: Device equipment identity/info represent karta hai.

**Exam clue:** Consent represents recorded permission or restriction choices.

**Academic reference:** [Direct source](https://hl7.org/fhir/R4/consent.html)

**YouTube MCQ practice:** Exact item playback and timestamp pending.

</details>

### Q086. A pharmacy supplies a patient with a prescribed medicine for later use at home. Which FHIR R4 resource most directly records this dispensing event rather than confirming that a dose was taken?

**Question ID:** ETH-M02-086 | **Difficulty:** Easy | **Topic:** Dispensing versus taking medicine | **Priority:** Important (editorial)

- **A.** MedicationRequest
- **B.** MedicationAdministration
- **C.** Observation
- **D.** MedicationDispense

<details><summary>Answer aur explanation</summary>

**Correct: D. MedicationDispense**

- **A.** Galat: MedicationRequest ordering instructions describe karta hai.
- **B.** Galat: MedicationAdministration actual dose administration event hai.
- **C.** Galat: Observation measurement/finding ordinarily not dispensing event.
- **D.** Sahi: MedicationDispense supply event records karta hai; patient use confirmed automatically nahi.

**Exam clue:** Dispensing is supply, not proof of administration.

**Academic reference:** [Direct source](https://hl7.org/fhir/R4/medicationdispense.html)

**YouTube MCQ practice:** Exact item playback and timestamp pending.

</details>

### Q087. In the released ABDM FHIR R4 implementation guide, which Composition profile represents an outpatient consultation record, including relevant examination findings, advice and treatments?

**Question ID:** ETH-M02-087 | **Difficulty:** Easy | **Topic:** ABDM outpatient document type | **Priority:** Important (editorial)

- **A.** DischargeSummaryRecord
- **B.** DiagnosticReportRecord
- **C.** OPConsultRecord
- **D.** ImmunizationRecord

<details><summary>Answer aur explanation</summary>

**Correct: C. OPConsultRecord**

- **A.** Galat: DischargeSummaryRecord inpatient discharge summary context hai.
- **B.** Galat: DiagnosticReportRecord diagnostic test report artifact represent karta hai.
- **C.** Sahi: OPConsultRecord outpatient consultation-related clinical note describe karta hai.
- **D.** Galat: ImmunizationRecord vaccination information document karta hai.

**Exam clue:** OPConsultRecord is the outpatient consultation artifact.

**Academic reference:** [Direct source](https://www.nrces.in/ndhm/fhir/r4/profiles.html)

**YouTube MCQ practice:** Exact item playback and timestamp pending.

</details>

### Q088. In the ABDM FHIR implementation guide, which document profile is intended for historical unstructured health documents that may be uploaded by a patient and shared through the health ecosystem?

**Question ID:** ETH-M02-088 | **Difficulty:** Easy | **Topic:** ABDM historical uploaded document | **Priority:** Important (editorial)

- **A.** ImmunizationRecord
- **B.** OPConsultRecord
- **C.** PrescriptionRecord
- **D.** HealthDocumentRecord

<details><summary>Answer aur explanation</summary>

**Correct: D. HealthDocumentRecord**

- **A.** Galat: ImmunizationRecord vaccination artifact hai.
- **B.** Galat: OPConsultRecord outpatient consultation clinical note hai.
- **C.** Galat: PrescriptionRecord medication prescription document hai.
- **D.** Sahi: HealthDocumentRecord unstructured prior health record documents represent karta hai; provenance and clinical verification still important.

**Exam clue:** HealthDocumentRecord represents historical unstructured documents.

**Academic reference:** [Direct source](https://www.nrces.in/ndhm/fhir/r4/profiles.html)

**YouTube MCQ practice:** Exact item playback and timestamp pending.

</details>

### Q089. An authorized hospital integration exports a signed discharge document as a FHIR R4 Bundle with type document. The first resource is a Patient and no Composition resource is included. What correction is required for a conformant FHIR document?

**Question ID:** ETH-M02-089 | **Difficulty:** Medium | **Topic:** FHIR document structure | **Priority:** Important (editorial)

- **A.** Relabel the Patient as the Composition without changing the data structure
- **B.** Use a list of unconnected observations without a document context
- **C.** Include Composition as the first entry and the referenced resources needed for the document
- **D.** Assume the Bundle type alone establishes document conformance

<details><summary>Answer aur explanation</summary>

**Correct: C. Include Composition as the first entry and the referenced resources needed for the document**

- **A.** Galat: Patient resource identity data hai, Composition structure different hai.
- **B.** Galat: Unlinked observations coherent document not establish.
- **C.** Sahi: FHIR document requires first Composition and referenced supporting resources in a document Bundle, preserving coherent clinical context.
- **D.** Galat: Type declaration alone rules satisfy nahi.

**Exam clue:** A FHIR document starts with Composition and its supporting resources.

**Academic reference:** [Direct source](https://hl7.org/fhir/R4/documents.html)

**YouTube MCQ practice:** Exact item playback and timestamp pending.

</details>

### Q090. An EHR displays a patient's adult relative as a RelatedPerson resource. The relative requests permission to view all confidential records. Which interpretation is correct?

**Question ID:** ETH-M02-090 | **Difficulty:** Medium | **Topic:** FHIR RelatedPerson and authority | **Priority:** Important (editorial)

- **A.** The resource itself automatically grants legal access to every record
- **B.** RelatedPerson records a relationship; disclosure authority must still be verified through applicable consent and policy
- **C.** The relative becomes the patient and can replace the original identity
- **D.** Every relative is legally treated as a healthcare provider

<details><summary>Answer aur explanation</summary>

**Correct: B. RelatedPerson records a relationship; disclosure authority must still be verified through applicable consent and policy**

- **A.** Galat: Resource relationship unconditional access right nahi.
- **B.** Sahi: RelatedPerson relationship and attribution information depict karta hai; proxy/legal authority and consent independently verify hote hain.
- **C.** Galat: Patient and relative distinct person identities hain.
- **D.** Galat: Relationship alone provider role create nahi karta.

**Exam clue:** A recorded relationship does not automatically authorize disclosure.

**Academic reference:** [Direct source](https://hl7.org/fhir/R4/relatedperson.html)

**YouTube MCQ practice:** Exact item playback and timestamp pending.

</details>

### Q091. An electronic record contains a working differential diagnosis that the clinician has not yet confirmed. The receiving system plans to display it as an established confirmed diagnosis. What should the clinical informatics reviewer do?

**Question ID:** ETH-M02-091 | **Difficulty:** Medium | **Topic:** FHIR condition verification | **Priority:** Important (editorial)

- **A.** Delete the differential diagnosis and all associated reasoning
- **B.** Promote every imported diagnosis to confirmed automatically
- **C.** Infer confirmation from the fact that the record has a patient identifier
- **D.** Preserve the original verification status and clinical uncertainty rather than convert it to confirmed

<details><summary>Answer aur explanation</summary>

**Correct: D. Preserve the original verification status and clinical uncertainty rather than convert it to confirmed**

- **A.** Galat: Differential reasoning may be clinically useful and should be preserved appropriately.
- **B.** Galat: Import doesn't establish diagnostic certainty.
- **C.** Galat: Patient identity diagnosis confirmation independent hai.
- **D.** Sahi: Condition verificationStatus clinical confidence differentiate karta hai; provisional/differential to confirmed blindly map karna clinical meaning distort karta hai.

**Exam clue:** Preserve verification status when exchanging diagnostic information.

**Academic reference:** [Direct source](https://hl7.org/fhir/R4/condition.html)

**YouTube MCQ practice:** Exact item playback and timestamp pending.

</details>

### Q092. A clinical system records that an authorized nurse actually conveyed a postoperative update to a designated clinician. A separate entry merely requests that a later update be sent. Which resource distinction is most meaningful?

**Question ID:** ETH-M02-092 | **Difficulty:** Medium | **Topic:** FHIR communication event | **Priority:** Important (editorial)

- **A.** Communication records the event; CommunicationRequest records a request to convey information
- **B.** Both are necessarily the same completed task
- **C.** CommunicationRequest proves the later message has been read and acted upon
- **D.** Communication refers only to medical device maintenance requests

<details><summary>Answer aur explanation</summary>

**Correct: A. Communication records the event; CommunicationRequest records a request to convey information**

- **A.** Sahi: Actual conveyed communication and prospective request different clinical workflow facts hain; receipt/follow-up evidence separately needed.
- **B.** Galat: Not all requests are completed.
- **C.** Galat: Request does not prove delivery or action.
- **D.** Galat: Communication clinical information conveyance includes human interaction.

**Exam clue:** Distinguish actual communication from a request to communicate.

**Academic reference:** [Direct source](https://hl7.org/fhir/R4/communication.html)

**YouTube MCQ practice:** Exact item playback and timestamp pending.

</details>

### Q093. A hospital prepares an optional digital patient service for compliance when Rule 3 of the notified DPDP Rules, 2025 becomes effective under the notified schedule. Its consent notice refers vaguely to 'all information for any benefit'. What revision best reflects Rule 3?

**Question ID:** ETH-M02-093 | **Difficulty:** Medium | **Topic:** Notified DPDP notice content | **Priority:** Important (editorial)

- **A.** Provide independently understandable plain-language details of the personal data and specific processing purposes, with relevant rights/contact routes
- **B.** Use only a broad website slogan describing the service as safe
- **C.** Treat a blanketed authorization as consent to every future unspecified use
- **D.** Require users to infer processing purposes from unrelated lengthy policies

<details><summary>Answer aur explanation</summary>

**Correct: A. Provide independently understandable plain-language details of the personal data and specific processing purposes, with relevant rights/contact routes**

- **A.** Sahi: Notified Rule3 requires itemized data and specified purpose/use details in plain independent notice with means to exercise rights. This is a future-effective-rule readiness question.
- **B.** Galat: Slogan does not provide specific fair information.
- **C.** Galat: Unspecified future purposes not specific informed consent.
- **D.** Galat: Unrelated policy inference undermines usable notice.

**Exam clue:** Rule 3 readiness: specific understandable notice of data and purposes.

**Academic reference:** [Direct source](https://www.meity.gov.in/static/uploads/2025/11/53450e6e5dc0bfa85ebd78686cadad39.pdf#page=24)

**YouTube MCQ practice:** Exact item playback and timestamp pending.

</details>

### Q094. A hospital designing prospective compliance with notified DPDP Rule 6 plans to encrypt clinical records but prohibits monitoring access logs even when unauthorized access is suspected. Which planned safeguard is still needed under the rule's text?

**Question ID:** ETH-M02-094 | **Difficulty:** Medium | **Topic:** Notified DPDP security monitoring | **Priority:** Important (editorial)

- **A.** Erase all access history each time someone logs out
- **B.** Publish the logs without access restrictions so staff can examine them freely
- **C.** Only purchase a stronger encryption algorithm without any access visibility
- **D.** Controlled access with appropriate logging, monitoring and review for unauthorized access detection and remediation

<details><summary>Answer aur explanation</summary>

**Correct: D. Controlled access with appropriate logging, monitoring and review for unauthorized access detection and remediation**

- **A.** Galat: Erasing logs investigation capability destroy karta hai.
- **B.** Galat: Logs themselves can contain private information and require protection.
- **C.** Galat: Encryption alone unauthorized authorized-account misuse detect nahi karti.
- **D.** Sahi: Rule6 content covers security measures and visibility of access, monitoring, investigation and remediation with appropriate access control. Rule6 effective under notified later schedule, not asserted current law.

**Exam clue:** Security readiness includes controlled, monitored access as well as encryption.

**Academic reference:** [Direct source](https://www.meity.gov.in/static/uploads/2025/11/53450e6e5dc0bfa85ebd78686cadad39.pdf#page=26)

**YouTube MCQ practice:** Exact item playback and timestamp pending.

</details>

### Q095. For prospective implementation of notified DPDP Rule 11, a person claims to be the lawful guardian of a patient with disability and requests consent-based processing on their behalf. The patient's lawful guardianship status has not been verified. Which step does Rule 11 describe?

**Question ID:** ETH-M02-095 | **Difficulty:** Medium | **Topic:** Notified DPDP guardianship verification | **Priority:** Important (editorial)

- **A.** Allow the caller to assert authority without a verification procedure
- **B.** Assume any relative of a person with disability is automatically a lawful guardian
- **C.** Verify the claimed guardian's appointment under applicable guardianship law using appropriate due diligence
- **D.** Treat disability alone as automatic loss of decision-making ability

<details><summary>Answer aur explanation</summary>

**Correct: C. Verify the claimed guardian's appointment under applicable guardianship law using appropriate due diligence**

- **A.** Galat: Unverified assertion does not meet due diligence.
- **B.** Galat: Family relationship not necessarily lawful appointment.
- **C.** Sahi: Rule11 specifically person with disability who has lawful guardian context mein due diligence to verify appointment requires, after effective date. Disability alone incapacity nahi; respect patient autonomy.
- **D.** Galat: Disability doesn't establish inability to decide.

**Exam clue:** Verify actual guardianship authority; do not assume incapacity.

**Academic reference:** [Direct source](https://www.meity.gov.in/static/uploads/2025/11/53450e6e5dc0bfa85ebd78686cadad39.pdf#page=28)

**YouTube MCQ practice:** Exact item playback and timestamp pending.

</details>

### Q096. A hospital is planning how to implement notified Rule 7(1) when effective. Its draft breach letter to affected patients only states that an unspecified technical incident occurred but gives no risks, actions or contact route. Which addition matches the rule's planned notification content?

**Question ID:** ETH-M02-096 | **Difficulty:** Medium | **Topic:** Notified DPDP affected person notification | **Priority:** Important (editorial)

- **A.** Plain-language relevant likely consequences, mitigation and protective steps, plus business contact for questions
- **B.** A guarantee that no harm is possible before assessing impact
- **C.** A statement advising patients not to seek further details
- **D.** Only the internal fault code, without explaining likely patient effects

<details><summary>Answer aur explanation</summary>

**Correct: A. Plain-language relevant likely consequences, mitigation and protective steps, plus business contact for questions**

- **A.** Sahi: Rule7(1) requires concise clear nature/extent/timing, likely relevant consequences, mitigation and protective steps, responder contact, without delay via registered channel. Prospective rule wording not present-day assertion.
- **B.** Galat: No-harm guarantee unsupported before assessment.
- **C.** Galat: Question route should be provided.
- **D.** Galat: Fault code alone patient understanding/action support nahi karta.

**Exam clue:** An affected-person notice should be actionable and understandable.

**Academic reference:** [Direct source](https://www.meity.gov.in/static/uploads/2025/11/53450e6e5dc0bfa85ebd78686cadad39.pdf#page=26)

**YouTube MCQ practice:** Exact item playback and timestamp pending.

</details>

### Q097. An exchanged FHIR R4 discharge document has been attested and stored in the recipient system. A verified correction to an included medication instruction is subsequently needed. Which approach respects the document model and clinical history?

**Question ID:** ETH-M02-097 | **Difficulty:** Difficult | **Topic:** FHIR document correction and history | **Priority:** Important (editorial)

- **A.** Keep the erroneous document active with no correction because it was attested
- **B.** Produce a properly identified corrected or replacement document under the authorized process and communicate it, preserving prior version provenance as applicable
- **C.** Delete all earlier records and their supporting clinical context
- **D.** Silently mutate the old immutable document in place and leave recipients unaware

<details><summary>Answer aur explanation</summary>

**Correct: B. Produce a properly identified corrected or replacement document under the authorized process and communicate it, preserving prior version provenance as applicable**

- **A.** Galat: Attestation error correct na karne ka reason nahi.
- **B.** Sahi: FHIR document frozen attested collection hai; revised document with appropriate version/relationship, authorized correction and recipient notification preserve history and clinical safety.
- **C.** Galat: History and provenance should not be destroyed unnecessarily.
- **D.** Galat: Silently mutate breaks document integrity and prior recipients may use old information.

**Exam clue:** Create an identifiable corrected document, not a silent rewrite.

**Academic reference:** [Direct source](https://hl7.org/fhir/R4/documents.html)

**YouTube MCQ practice:** Exact item playback and timestamp pending.

</details>

### Q098. A hospital runs a readiness exercise for notified DPDP Rule 7(2), assuming it is effective and no extension is granted. On recognizing a personal-data breach, its team plans to wait 72 hours before giving any information to the Board. Which correction reflects the rule's stated sequence?

**Question ID:** ETH-M02-098 | **Difficulty:** Difficult | **Topic:** Notified DPDP Board breach intimation | **Priority:** Important (editorial)

- **A.** Provide an initial description without delay and the specified detailed update within 72 hours of awareness unless a longer period is allowed on written request
- **B.** Notify only affected patients and never the Board
- **C.** Wait 72 hours for the first notification in all cases
- **D.** Provide the detailed update only at the next annual audit

<details><summary>Answer aur explanation</summary>

**Correct: A. Provide an initial description without delay and the specified detailed update within 72 hours of awareness unless a longer period is allowed on written request**

- **A.** Sahi: Notified Rule7(2)(a) initial description without delay, then 7(2)(b) updated detail within72h of awareness or allowed written-request extension. Future-effective-rule exercise only.
- **B.** Galat: Rule requires Board communication distinct from affected-person notice.
- **C.** Galat: 72h window detailed follow-up ke liye hai, initial delay not allowed.
- **D.** Galat: Annual audit timely update substitute nahi hai.

**Exam clue:** Separate immediate Board intimation from the detailed follow-up deadline.

**Academic reference:** [Direct source](https://www.meity.gov.in/static/uploads/2025/11/53450e6e5dc0bfa85ebd78686cadad39.pdf#page=26)

**YouTube MCQ practice:** Exact item playback and timestamp pending.

</details>

### Q099. For a future compliance exercise, a healthcare organization has been formally notified as a Significant Data Fiduciary and assumes notified Rule 13 is effective. It commissions an annual assessment but plans no review of whether its personal-data algorithm could risk individual rights. Which additional action reflects Rule 13?

**Question ID:** ETH-M02-099 | **Difficulty:** Difficult | **Topic:** Notified DPDP significant fiduciary algorithm assessment | **Priority:** Important (editorial)

- **A.** Assume algorithmic processing is exempt because a computer performs it
- **B.** Carry out due diligence on algorithmic and other technical measures for risks to Data Principals' rights, alongside required periodic assessment and audit
- **C.** Treat annual audit as a guarantee against all future algorithm changes
- **D.** Rely only on the vendor's advertising rather than reviewing relevant rights risks

<details><summary>Answer aur explanation</summary>

**Correct: B. Carry out due diligence on algorithmic and other technical measures for risks to Data Principals' rights, alongside required periodic assessment and audit**

- **A.** Galat: Automation no exemption itself.
- **B.** Sahi: Notified Rule13 includes due diligence on algorithmic/technical measures and rights risks in addition to periodic DPIA/audit for notified SDF. Future rule exercise, not blanket hospital classification.
- **C.** Galat: Audit doesn't remove ongoing review of evolving risks.
- **D.** Galat: Vendor marketing evidence substitute nahi.

**Exam clue:** SDF readiness includes due diligence on algorithmic risks to rights.

**Academic reference:** [Direct source](https://www.meity.gov.in/static/uploads/2025/11/53450e6e5dc0bfa85ebd78686cadad39.pdf#page=29)

**YouTube MCQ practice:** Exact item playback and timestamp pending.

</details>

### Q100. A patient shares an ABDM historical HealthDocumentRecord uploaded from an old paper record. The document lists a medication that may have been stopped, and the receiving nurse cannot determine its date of discontinuation. Which approach best preserves both information and safety?

**Question ID:** ETH-M02-100 | **Difficulty:** Difficult | **Topic:** ABDM document provenance and clinical use | **Priority:** Important (editorial)

- **A.** Discard all patient-uploaded information because it is not a current prescription
- **B.** Convert every historical drug listed into an active medication order
- **C.** Treat the act of sharing as confirmation of current clinical validity
- **D.** Retain its provenance as historical information, reconcile with current verified medication history and avoid treating it as an active order

<details><summary>Answer aur explanation</summary>

**Correct: D. Retain its provenance as historical information, reconcile with current verified medication history and avoid treating it as an active order**

- **A.** Galat: Prior records can be useful with provenance and verification.
- **B.** Galat: Historical list active prescription not equivalent.
- **C.** Galat: Consent to share doesn't confirm current clinical applicability.
- **D.** Sahi: Historical record source and time context preserve karein; current meds independent reconciliation through authorized team, old record import cannot authorize administration.

**Exam clue:** Historical shared documents support history, not automatic active orders.

**Academic reference:** [Direct source](https://www.nrces.in/ndhm/fhir/r4/profiles.html)

**YouTube MCQ practice:** Exact item playback and timestamp pending.

</details>
