"""Reviewed historical exam concepts, independently worded for social revision.

Official paper/final-key pairing is explicit. No unattributed recall or generic
practice can qualify. National sources are preferred over state-level sources.
The curated national adaptations are social-only; no site scoring changes.
"""
import json
from pathlib import Path
from hashlib import sha1
from question_bank import Question, normalized_stem, fingerprint

ROWS=json.loads(r'''[
  {
    "id": "SOCIAL-BHU-2019-S1-Q53",
    "item": "Shift 1 Q53 (ID 54310712345)",
    "difficulty": "Medium",
    "subject": "Respiratory System",
    "stem": "After a stable rib fracture, a patient avoids deep breaths because of pain. Which nursing measure helps keep the lungs expanded?",
    "opts": [
      "Encourage deep breaths and coughing with adequate pain control",
      "Bind the chest tightly",
      "Suppress coughing",
      "Avoid movement"
    ],
    "key": "A",
    "explanation": "Pain can make breathing shallow after a rib fracture. Effective pain relief, regular deep breathing and coughing help keep the lungs clear and expanded. Seek medical advice if breathing worsens.",
    "tip": "Adequate pain relief supports deep breathing.",
    "official_key": "2",
    "clinical": "https://www.nhs.uk/conditions/broken-or-bruised-ribs/",
    "page": 19,
    "exam": "BHU Nursing Officer 2019",
    "label": "BHU 2019 Source-based",
    "paper": "https://bhu.ac.in/Images/files/20190925%281%29.pdf",
    "final_key": "https://www.bhu.ac.in/Images/files/20201126183354.pdf",
    "path": "social_carousel/verified_pyq.py",
    "national": true
  },
  {
    "id": "SOCIAL-BHU-2019-S1-Q61",
    "item": "Shift 1 Q61 (ID 54310712353)",
    "difficulty": "Easy",
    "subject": "Hematology",
    "stem": "A child with hemophilia A has low activity of which clotting protein?",
    "opts": [
      "Factor VII",
      "Factor VIII",
      "Factor IX",
      "Factor XI"
    ],
    "key": "B",
    "explanation": "Hemophilia A occurs when clotting factor VIII is deficient or does not work well. Hemophilia B involves factor IX instead. Both make bleeding harder to stop.",
    "tip": "Hemophilia A = factor VIII.",
    "official_key": "1",
    "clinical": "https://www.cdc.gov/hemophilia/about/",
    "page": 22,
    "exam": "BHU Nursing Officer 2019",
    "label": "BHU 2019 Source-based",
    "paper": "https://bhu.ac.in/Images/files/20190925%281%29.pdf",
    "final_key": "https://www.bhu.ac.in/Images/files/20201126183354.pdf",
    "path": "social_carousel/verified_pyq.py",
    "national": true
  },
  {
    "id": "SOCIAL-BHU-2019-S1-Q62",
    "item": "Shift 1 Q62 (ID 54310712354)",
    "difficulty": "Easy",
    "subject": "Nutrition and Dietetics",
    "stem": "Which omega-6 fatty acid must the body obtain from food?",
    "opts": [
      "Palmitic acid",
      "Oleic acid",
      "Linoleic acid",
      "Stearic acid"
    ],
    "key": "C",
    "explanation": "The human body cannot make enough linoleic acid on its own, so it must obtain this essential omega-6 fatty acid through food.",
    "tip": "Linoleic acid is essential.",
    "official_key": "2",
    "clinical": "https://ods.od.nih.gov/factsheets/omega3fattyacids-healthprofessional/",
    "page": 22,
    "exam": "BHU Nursing Officer 2019",
    "label": "BHU 2019 Source-based",
    "paper": "https://bhu.ac.in/Images/files/20190925%281%29.pdf",
    "final_key": "https://www.bhu.ac.in/Images/files/20201126183354.pdf",
    "path": "social_carousel/verified_pyq.py",
    "national": true
  },
  {
    "id": "SOCIAL-BHU-2019-S1-Q63",
    "item": "Shift 1 Q63 (ID 54310712355)",
    "difficulty": "Medium",
    "subject": "Hematology",
    "stem": "In fetal hemoglobin, which globin chain replaces the beta chain found in adult HbA?",
    "opts": [
      "Delta",
      "Gamma",
      "Epsilon",
      "Zeta"
    ],
    "key": "B",
    "explanation": "Adult HbA contains two alpha and two beta chains. Fetal hemoglobin contains two alpha and two gamma chains, helping it bind oxygen readily before birth.",
    "tip": "HbF has gamma chains.",
    "official_key": "1",
    "clinical": "https://www.ncbi.nlm.nih.gov/books/NBK500011/",
    "page": 23,
    "exam": "BHU Nursing Officer 2019",
    "label": "BHU 2019 Source-based",
    "paper": "https://bhu.ac.in/Images/files/20190925%281%29.pdf",
    "final_key": "https://www.bhu.ac.in/Images/files/20201126183354.pdf",
    "path": "social_carousel/verified_pyq.py",
    "national": true
  },
  {
    "id": "SOCIAL-BHU-2019-S1-Q64",
    "item": "Shift 1 Q64 (ID 54310712356)",
    "difficulty": "Easy",
    "subject": "Anatomy and Physiology",
    "stem": "A duplicated chromosome is aligned for metaphase of mitosis. How many sister chromatids make up that chromosome?",
    "opts": [
      "One",
      "Four",
      "Three",
      "Two"
    ],
    "key": "D",
    "explanation": "A chromosome duplicates its DNA before mitosis. The two identical sister chromatids remain paired until they separate during anaphase.",
    "tip": "One replicated chromosome has two chromatids.",
    "official_key": "3",
    "clinical": "https://www.genome.gov/genetics-glossary/Chromatid?id=31",
    "page": 23,
    "exam": "BHU Nursing Officer 2019",
    "label": "BHU 2019 Source-based",
    "paper": "https://bhu.ac.in/Images/files/20190925%281%29.pdf",
    "final_key": "https://www.bhu.ac.in/Images/files/20201126183354.pdf",
    "path": "social_carousel/verified_pyq.py",
    "national": true
  },
  {
    "id": "SOCIAL-BHU-2019-S1-Q66",
    "item": "Shift 1 Q66 (ID 54310712358)",
    "difficulty": "Easy",
    "subject": "Child Health Nursing",
    "stem": "Which antibody passed through the placenta gives a newborn temporary passive protection?",
    "opts": [
      "IgE",
      "IgM",
      "IgG",
      "IgD"
    ],
    "key": "C",
    "explanation": "Maternal IgG antibodies can cross the placenta and give the newborn temporary passive immunity. The infant gradually loses this protection as maternal antibodies decline.",
    "tip": "IgG crosses the placenta.",
    "official_key": "1",
    "clinical": "https://www.cdc.gov/pinkbook/hcp/table-of-contents/chapter-1-principles-of-vaccination.html",
    "page": 24,
    "exam": "BHU Nursing Officer 2019",
    "label": "BHU 2019 Source-based",
    "paper": "https://bhu.ac.in/Images/files/20190925%281%29.pdf",
    "final_key": "https://www.bhu.ac.in/Images/files/20201126183354.pdf",
    "path": "social_carousel/verified_pyq.py",
    "national": true
  },
  {
    "id": "SOCIAL-BHU-2019-S1-Q67",
    "item": "Shift 1 Q67 (ID 54310712359)",
    "difficulty": "Easy",
    "subject": "Male Reproductive System",
    "stem": "A chart mentions granulomatous orchitis. Which organ is inflamed?",
    "opts": [
      "Prostate",
      "Kidney",
      "Testis",
      "Epididymis"
    ],
    "key": "C",
    "explanation": "Orchitis means inflammation of a testis. The term granulomatous describes a particular type of inflammatory response.",
    "tip": "Orchitis means testicular inflammation.",
    "official_key": "3",
    "clinical": "https://medlineplus.gov/ency/article/001280.htm",
    "page": 24,
    "exam": "BHU Nursing Officer 2019",
    "label": "BHU 2019 Source-based",
    "paper": "https://bhu.ac.in/Images/files/20190925%281%29.pdf",
    "final_key": "https://www.bhu.ac.in/Images/files/20201126183354.pdf",
    "path": "social_carousel/verified_pyq.py",
    "national": true
  },
  {
    "id": "SOCIAL-BHU-2019-S1-Q68",
    "item": "Shift 1 Q68 (ID 54310712360)",
    "difficulty": "Medium",
    "subject": "Communicable Diseases",
    "stem": "A patient with a recent animal bite develops painful throat spasms when attempting to drink. Which infection is a key concern?",
    "opts": [
      "Tetanus",
      "Rabies",
      "Influenza",
      "Dengue"
    ],
    "key": "B",
    "explanation": "Painful spasms when attempting to drink may be hydrophobia in rabies. A possible exposure needs urgent assessment and preventive treatment before symptoms develop.",
    "tip": "Rabies exposure needs urgent assessment.",
    "official_key": "2",
    "clinical": "https://www.who.int/news-room/fact-sheets/detail/rabies",
    "page": 24,
    "exam": "BHU Nursing Officer 2019",
    "label": "BHU 2019 Source-based",
    "paper": "https://bhu.ac.in/Images/files/20190925%281%29.pdf",
    "final_key": "https://www.bhu.ac.in/Images/files/20201126183354.pdf",
    "path": "social_carousel/verified_pyq.py",
    "national": true
  },
  {
    "id": "SOCIAL-BHU-2019-S1-Q79",
    "item": "Shift 1 Q79 (ID 54310712371)",
    "difficulty": "Easy",
    "subject": "Biochemistry and Pathology",
    "stem": "Lactase splits milk sugar into glucose and which other simple sugar?",
    "opts": [
      "Maltose",
      "Ribose",
      "Fructose",
      "Galactose"
    ],
    "key": "D",
    "explanation": "Lactose is made of two simple sugars: glucose and galactose. Lactase breaks the bond between them in the small intestine.",
    "tip": "Lactose = glucose + galactose.",
    "official_key": "1",
    "clinical": "https://pubchem.ncbi.nlm.nih.gov/compound/Lactose",
    "page": 28,
    "exam": "BHU Nursing Officer 2019",
    "label": "BHU 2019 Source-based",
    "paper": "https://bhu.ac.in/Images/files/20190925%281%29.pdf",
    "final_key": "https://www.bhu.ac.in/Images/files/20201126183354.pdf",
    "path": "social_carousel/verified_pyq.py",
    "national": true
  },
  {
    "id": "SOCIAL-BHU-2019-S1-Q91",
    "item": "Shift 1 Q91 (ID 54310712383)",
    "difficulty": "Medium",
    "subject": "Cardiovascular System",
    "stem": "A patient is scheduled for an exercise ECG. What should the nurse explain about this test?",
    "opts": [
      "It records electrical activity of the heart during exercise using skin electrodes",
      "It needs an arterial catheter",
      "It measures liver metabolism",
      "It requires removal of heart tissue"
    ],
    "key": "A",
    "explanation": "An exercise ECG records the electrical activity of the heart during controlled exercise. Skin electrodes record the signals, while the care team monitors symptoms and other responses.",
    "tip": "Exercise ECG records heart electrical activity.",
    "official_key": "1",
    "clinical": "https://www.nhs.uk/tests-and-treatments/electrocardiogram/",
    "page": 32,
    "exam": "BHU Nursing Officer 2019",
    "label": "BHU 2019 Source-based",
    "paper": "https://bhu.ac.in/Images/files/20190925%281%29.pdf",
    "final_key": "https://www.bhu.ac.in/Images/files/20201126183354.pdf",
    "path": "social_carousel/verified_pyq.py",
    "national": true
  },
  {
    "stem": "A prescriber writes an instruction for a single dose at 18:00 before a planned procedure. The medicine is not needed immediately and is not to be repeated. Which order type best describes this instruction?",
    "id": "KPSC-018-2018-A53-ADAPT",
    "difficulty": "Easy",
    "opts": [
      "STAT order",
      "PRN order",
      "Routine daily order",
      "One-time order"
    ],
    "key": "D",
    "exam": "Kerala PSC Staff Nurse 2018",
    "label": "Kerala PSC 2018 Source-based",
    "item": "Booklet A Q53",
    "official_key": "C",
    "paper": "https://www.keralapsc.gov.in/pscnew/sites/default/files/inline-files/018_2018_english_set_a.pdf",
    "final_key": "https://www.keralapsc.gov.in/sites/default/files/2018-09/18_2018_0.pdf",
    "path": "Chapters/Nursing-Foundations/Previous-Year-Questions/Kerala-PSC-018-2018-Single-Medication-Order-Source-Based-Practice.md",
    "blob": "b3d68f3ecd90bf95c4e9363a4800960cdc0ca505",
    "subject": "Nursing Foundations",
    "explanation": "A scheduled dose given only once is a one-time order. A STAT dose is urgent; a PRN dose depends on need.",
    "tip": "Single scheduled dose = one-time order.",
    "clinical": "https://openstax.org/books/fundamentals-nursing/pages/11-1-medication-orders"
  },
  {
    "stem": "A parent has been taught that their toddler has brief breath-holding spells after distress, with rapid full recovery and no atypical symptoms. During a familiar spell, which response should the parent demonstrate?",
    "id": "KPSC-018-2018-A75-ADAPT",
    "difficulty": "Medium",
    "opts": [
      "Stay calm, protect the child from injury and remain present",
      "Scold the child immediately for refusing to breathe",
      "Shake the child gently until breathing resumes",
      "Place a finger or object between the child's teeth"
    ],
    "key": "A",
    "exam": "Kerala PSC Staff Nurse 2018",
    "label": "Kerala PSC 2018 Source-based",
    "item": "Booklet A Q75",
    "official_key": "D",
    "paper": "https://www.keralapsc.gov.in/pscnew/sites/default/files/inline-files/018_2018_english_set_a.pdf",
    "final_key": "https://www.keralapsc.gov.in/sites/default/files/2018-09/18_2018_0.pdf",
    "path": "Chapters/Child-Health-Nursing/Previous-Year-Questions/Kerala-PSC-018-2018-Breath-Holding-Spell-Caregiver-Response-Source-Based-Practice.md",
    "blob": "8ea2cf542da3c67f8939c74680243f97e39ab05a",
    "subject": "Child Health Nursing",
    "explanation": "A familiar, clinician-diagnosed breath-holding spell is involuntary. Stay with the child and protect them from injury. Seek urgent help if the episode is unusual or recovery is incomplete.",
    "tip": "Stay calm and protect the child.",
    "clinical": "https://www.nhs.uk/conditions/breath-holding-in-babies-and-children/"
  },
  {
    "stem": "An injured adult taking prescribed metoprolol has cool skin, a falling blood pressure and reduced urine output. The pulse has not become rapid. Which interpretation should guide the nurse's assessment?",
    "id": "KPSC-018-2018-A78-ADAPT",
    "difficulty": "Medium",
    "opts": [
      "Shock is ruled out because the pulse is not fast",
      "The beta blocker prevents all tissue-perfusion changes",
      "Low urine output is unrelated to perfusion in this situation",
      "Beta blockade may attenuate the heart-rate response, so assess and escalate other signs of poor perfusion"
    ],
    "key": "D",
    "exam": "Kerala PSC Staff Nurse 2018",
    "label": "Kerala PSC 2018 Source-based",
    "item": "Booklet A Q78",
    "official_key": "B",
    "paper": "https://www.keralapsc.gov.in/pscnew/sites/default/files/inline-files/018_2018_english_set_a.pdf",
    "final_key": "https://www.keralapsc.gov.in/sites/default/files/2018-09/18_2018_0.pdf",
    "path": "Chapters/Emergency-and-Critical-Care-Nursing/Previous-Year-Questions/Kerala-PSC-018-2018-Beta-Blocker-Shock-Heart-Rate-Source-Based-Practice.md",
    "blob": "464b10d9f1f8fc4fb20169994366b5ff6e12ef73",
    "subject": "Emergency and Critical Care Nursing",
    "explanation": "A beta blocker can limit the rise in pulse during shock. Cool skin, falling blood pressure and reduced urine output still require prompt assessment and escalation.",
    "tip": "Normal pulse does not rule out shock.",
    "clinical": "https://pubmed.ncbi.nlm.nih.gov/22906692/"
  },
  {
    "stem": "A patient insists that the visitor who looks and sounds exactly like his spouse is actually a stranger who has taken her place. Which type of delusional misidentification does this most closely describe?",
    "id": "KPSC-018-2018-A87-ADAPT",
    "difficulty": "Medium",
    "opts": [
      "Fregoli delusion",
      "Delusional thought broadcasting",
      "Capgras delusion",
      "Depersonalization"
    ],
    "key": "C",
    "exam": "Kerala PSC Staff Nurse 2018",
    "label": "Kerala PSC 2018 Source-based",
    "item": "Booklet A Q87",
    "official_key": "B",
    "paper": "https://www.keralapsc.gov.in/pscnew/sites/default/files/inline-files/018_2018_english_set_a.pdf",
    "final_key": "https://www.keralapsc.gov.in/sites/default/files/2018-09/18_2018_0.pdf",
    "path": "Chapters/Mental-Health-Nursing/Previous-Year-Questions/Kerala-PSC-018-2018-Capgras-Delusion-Source-Based-Practice.md",
    "blob": "2d1a57d45603f6844c908d47879e7524a0658aa5",
    "subject": "Mental Health Nursing",
    "explanation": "Capgras is a fixed belief that someone familiar has been replaced by a look-alike. It can occur in several psychiatric or neurological illnesses.",
    "tip": "Capgras: a familiar person seems replaced.",
    "clinical": "https://pubmed.ncbi.nlm.nih.gov/32540160/"
  },
  {
    "stem": "A pediatric team uses age-appropriate preparation, pain relief and calming measures to reduce both emotional distress and physical discomfort during procedures. Which overarching care principle best describes this approach?",
    "id": "KPSC-048-2022-A061-ADAPT",
    "difficulty": "Medium",
    "opts": [
      "Family-centered care",
      "Clinical pathway",
      "Atraumatic care",
      "Developmental screening"
    ],
    "key": "C",
    "exam": "Kerala PSC Staff Nurse 2022",
    "label": "Kerala PSC 2022 Source-based",
    "item": "Booklet A Q61",
    "official_key": "A",
    "paper": "https://www.keralapsc.gov.in/sites/default/files/2022-05/qp_0.pdf",
    "final_key": "https://www.keralapsc.gov.in/sites/default/files/2022-05/fky-048_2022.pdf",
    "path": "Chapters/Child-Health-Nursing/Previous-Year-Questions/Kerala-PSC-048-2022-Source-Based-Practice.md",
    "blob": "6e33dc491e5eac9cdec33b140cc829e92d5e0a09",
    "subject": "Child Health Nursing",
    "explanation": "Atraumatic care reduces avoidable pain and emotional distress during health care. Preparation, appropriate pain relief and calming measures are good examples.",
    "tip": "Reduce harm and distress.",
    "clinical": "https://www.ncbi.nlm.nih.gov/books/NBK615330/"
  },
  {
    "stem": "In a pediatric playroom, two children take turns pretending to be an ambulance nurse and a patient. They invent a situation and act out their roles with a toy medical kit. Which category describes the imaginary role-taking?",
    "id": "KPSC-048-2022-A066-ADAPT",
    "difficulty": "Easy",
    "opts": [
      "Parallel play",
      "Constructive play",
      "Functional play",
      "Dramatic play"
    ],
    "key": "D",
    "exam": "Kerala PSC Staff Nurse 2022",
    "label": "Kerala PSC 2022 Source-based",
    "item": "Booklet A Q66",
    "official_key": "C",
    "paper": "https://www.keralapsc.gov.in/sites/default/files/2022-05/qp_0.pdf",
    "final_key": "https://www.keralapsc.gov.in/sites/default/files/2022-05/fky-048_2022.pdf",
    "path": "Chapters/Child-Health-Nursing/Previous-Year-Questions/Kerala-PSC-048-2022-Source-Based-Practice.md",
    "blob": "6e33dc491e5eac9cdec33b140cc829e92d5e0a09",
    "subject": "Child Health Nursing",
    "explanation": "Dramatic play means pretending to take on roles. Acting out a nurse and patient scenario with safe toys can help children understand hospital care.",
    "tip": "Pretend roles = dramatic play.",
    "clinical": "https://extapps.childrenshospital.org/EFPEC/Home/Sheet/604"
  },
  {
    "stem": "During a head-injury assessment, a nurse observes bruising over the mastoid region behind the patient's ear. Which named clinical sign should be documented and promptly escalated?",
    "id": "KPSC-033-2023-A41-ADAPT",
    "difficulty": "Easy",
    "opts": [
      "Cullen sign",
      "Battle sign",
      "Grey Turner sign",
      "Raccoon eyes"
    ],
    "key": "B",
    "exam": "Kerala PSC Staff Nurse 2023",
    "label": "Kerala PSC 2023 Source-based",
    "item": "Booklet A Q41",
    "official_key": "D",
    "paper": "https://www.keralapsc.gov.in/sites/default/files/2023-05/qp.pdf",
    "final_key": "https://keralapsc.gov.in/sites/default/files/2023-06/033_2023.pdf",
    "path": "Chapters/Neurological-System/Previous-Year-Questions/Kerala-PSC-033-2023-Battle-Sign-Source-Based-Practice.md",
    "blob": "673ba4e38c90b1b625fbdd77d45dbc352ed2b3c1",
    "subject": "Neurological System",
    "explanation": "Battle sign is bruising behind the ear over the mastoid area. After a head injury, it can warn of a skull base fracture and needs urgent assessment. It cannot confirm or exclude a fracture on its own.",
    "tip": "Bruising behind the ear = Battle sign.",
    "clinical": "https://www.nice.org.uk/guidance/ng232/chapter/Recommendations"
  },
  {
    "stem": "A vital statistics register records the death of a live-born infant aged five months. Which more specific age-at-death category, within infant deaths, should the community nurse select?",
    "id": "KPSC-045-2024-A38-ADAPT",
    "difficulty": "Easy",
    "opts": [
      "Early neonatal death",
      "Late neonatal death",
      "Fetal death",
      "Postneonatal death"
    ],
    "key": "D",
    "exam": "Kerala PSC Staff Nurse 2024",
    "label": "Kerala PSC 2024 Source-based",
    "item": "Booklet A Q38",
    "official_key": "A",
    "paper": "https://www.keralapsc.gov.in/sites/default/files/2024-04/45-24%20(Set-A).pdf",
    "final_key": "https://keralapsc.gov.in/sites/default/files/2024-06/045_2024.pdf",
    "path": "Chapters/Community-Health-Nursing/Previous-Year-Questions/Kerala-PSC-045-2024-Postneonatal-Death-Classification-Source-Based-Practice.md",
    "blob": "ce5c3bb5eda6aa11e893fd50c4e4bcee48699d4a",
    "subject": "Community Health Nursing",
    "explanation": "A death from age 28 completed days to before the first birthday is postneonatal. Five months is in that interval and is also within the broader infant death category.",
    "tip": "Postneonatal: 28 days to under one year.",
    "clinical": "https://www.cdc.gov/nchs/hus/sources-definitions/infant-death.htm"
  },
  {
    "stem": "During a supervised newborn neurological assessment, a trained examiner observes the infant's trunk curve laterally toward a gentle stimulus on one side of the paraspinal skin. Which primitive reflex does this response illustrate?",
    "id": "KPSC-153-2025-A68-ADAPT",
    "difficulty": "Easy",
    "opts": [
      "Asymmetric tonic neck reflex",
      "Moro reflex",
      "Galant reflex",
      "Plantar grasp reflex"
    ],
    "key": "C",
    "exam": "Kerala PSC Nurse Grade II 2025",
    "label": "Kerala PSC 2025 Source-based",
    "item": "Booklet A Q68",
    "official_key": "D",
    "paper": "https://keralapsc.gov.in/sites/default/files/2025-11/153-2025-A.pdf",
    "final_key": "https://www.keralapsc.gov.in/sites/default/files/2025-12/finalkeyforomr_153_25.pdf",
    "path": "Chapters/Neonatal-Nursing/Previous-Year-Questions/Kerala-PSC-153-2025-Galant-Truncal-Incurvation-Reflex-Source-Based-Practice.md",
    "blob": "af03daa1bafec5a1c401eafa9094660907a360bc",
    "subject": "Neonatal Nursing",
    "explanation": "The Galant reflex involves the newborn's trunk bending toward a touch beside the spine. A trained examiner interprets it with the infant's age and other findings.",
    "tip": "Galant = lateral trunk bending.",
    "clinical": "https://www.ncbi.nlm.nih.gov/medgen/601891"
  },
  {
    "stem": "A nurse is explaining why a conventional tuberculosis culture result may take much longer than routine bacterial culture. Which property of Mycobacterium tuberculosis is relevant?",
    "id": "CTD-KPSC222-2023-A08-AD01",
    "difficulty": "Medium",
    "opts": [
      "It multiplies at the same rapid rate as most routine bacteria.",
      "It has a relatively slow generation time of approximately 18–24 hours.",
      "It cannot replicate within a human host.",
      "It is a virus that requires a viral rather than bacterial diagnosis."
    ],
    "key": "B",
    "exam": "Kerala PSC Staff Nurse 2023",
    "label": "Kerala PSC 2023 Source-based",
    "item": "Booklet A Q8",
    "official_key": "B",
    "paper": "https://www.keralapsc.gov.in/sites/default/files/2023-11/222_2023_a.pdf",
    "final_key": "https://www.keralapsc.gov.in/sites/default/files/2023-12/222_2023_slsx.pdf",
    "path": "Chapters/Communicable-and-Tropical-Diseases/Previous-Year-Questions/Kerala-PSC-222-2023-TB-and-Pertussis-Source-Based-Practice.md",
    "blob": "41dd0c03a86b1046f6ae28e02c498d92f96e5a92",
    "subject": "Communicable and Tropical Diseases",
    "explanation": "Tuberculosis bacteria usually divide slowly, on the order of 18–24 hours. That helps explain why conventional culture can take longer. Rapid molecular tests are a different method.",
    "tip": "Slow bacterial growth can delay culture.",
    "clinical": "https://www.ncbi.nlm.nih.gov/books/NBK7812/"
  },
  {
    "stem": "A child had a single documented exposure to a person with infectious pertussis. Which interval between that exposure and the child's first cold-like symptoms is most consistent with the usual incubation period?",
    "id": "CTD-KPSC222-2023-A38-AD01",
    "difficulty": "Easy",
    "opts": [
      "Ninety minutes",
      "Nine days",
      "Three months",
      "Nine months"
    ],
    "key": "B",
    "exam": "Kerala PSC Staff Nurse 2023",
    "label": "Kerala PSC 2023 Source-based",
    "item": "Booklet A Q38",
    "official_key": "B",
    "paper": "https://www.keralapsc.gov.in/sites/default/files/2023-11/222_2023_a.pdf",
    "final_key": "https://www.keralapsc.gov.in/sites/default/files/2023-12/222_2023_slsx.pdf",
    "path": "Chapters/Communicable-and-Tropical-Diseases/Previous-Year-Questions/Kerala-PSC-222-2023-TB-and-Pertussis-Source-Based-Practice.md",
    "blob": "41dd0c03a86b1046f6ae28e02c498d92f96e5a92",
    "subject": "Communicable and Tropical Diseases",
    "explanation": "Pertussis symptoms commonly begin about 7–10 days after exposure, though the range is wider. Nine days fits the usual incubation period. Diagnosis also needs clinical and testing information.",
    "tip": "Incubation means exposure to first symptoms.",
    "clinical": "https://www.cdc.gov/pinkbook/hcp/table-of-contents/chapter-16-pertussis.html"
  }
]''')

def load_verified(root):
    """Fail closed if a pinned, active source changes; never fetch from network."""
    items=[]
    for row in ROWS:
        if row.get("blob"):
            path=(root/row["path"]).resolve()
            if not path.is_relative_to(root.resolve()): raise ValueError("Invalid source path")
            data=path.read_bytes()
            if sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()!=row["blob"]:
                raise ValueError("Reviewed PYQ source changed; re-review required")
        q=Question(row["id"],row["stem"],tuple(row["opts"]),row["key"],row["explanation"],row["tip"],
                   row["exam"],row["label"],row["subject"],(row["paper"],row["final_key"],row["clinical"]),
                   row["path"],row["difficulty"])
        items.append(q)
    return items

def verified_evidence(q):
    row=next(x for x in ROWS if x["id"]==q.id)
    return {"path":q.path,"exam":q.exam,"source_item":row["item"],"official_paper":row["paper"],
            "official_final_key":row["final_key"],"official_key":row["official_key"],
            "adaptation_key":q.letter,"difficulty":q.difficulty,"links":q.evidence,
            "national":bool(row.get("national")),"official_pdf_page":row.get("page"),
            "source_review":"2026-12-28" if row.get("national") else "2026-12-25",
            "wording":"independent source-based adaptation"}

def eligible_verified(pool,ledger,history,near_duplicate):
    return [q for q in pool if q.id not in ledger["used_ids"] and q.stem_hash not in ledger["used_stems"]
            and not any(near_duplicate(normalized_stem(q.stem),old) for old in history)]

def full_posts(pool):
    return min(sum(q.difficulty=="Easy" for q in pool)//2,sum(q.difficulty=="Medium" for q in pool))
