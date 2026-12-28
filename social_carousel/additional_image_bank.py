"""Original, source-reviewed social-only nursing diagrams.

The exact SVGs are first-party schematic artwork, not copied medical images.
These questions are not new scoreable website content or historical exam items.
Preserve each stable ID and source/asset pin; changes require new review.
"""
import json
from pathlib import Path
from urllib.parse import urlparse
from question_bank import Question, fingerprint

ROWS=json.loads(r'''[
  {
    "id": "social-image-fowler-position-v1",
    "asset": "social_carousel/diagrams/fowler-position-v1.svg",
    "difficulty": "Easy",
    "subject": "Nursing Foundations",
    "stem": "Which patient position is illustrated in the diagram?",
    "opts": [
      "Trendelenburg position",
      "Fowler position",
      "Prone position",
      "Supine position"
    ],
    "key": "B",
    "explanation": "In Fowler position, the upper part of the patient's body is raised. The illustration shows a seated incline of about 60 degrees, unlike lying flat or head-down.",
    "tip": "Fowler means the upper body is raised.",
    "source": "https://www.ncbi.nlm.nih.gov/books/NBK591828/?report=printable",
    "blob": "68b5678413b037399b46d7846a14ce564fd09c96",
    "reviewed": "2026-12-28"
  },
  {
    "id": "social-image-tracheostomy-v1",
    "asset": "social_carousel/diagrams/tracheostomy-v1.svg",
    "difficulty": "Easy",
    "subject": "Respiratory System",
    "stem": "In the neck illustration, which airway device does arrow X indicate?",
    "opts": [
      "Nasopharyngeal airway",
      "Endotracheal tube through the mouth",
      "Tracheostomy tube",
      "Nasal cannula"
    ],
    "key": "C",
    "explanation": "A tracheostomy tube passes through an opening in the front of the neck into the windpipe. It provides an airway without passing through the mouth or nose.",
    "tip": "A tracheostomy enters the front of the neck.",
    "source": "https://www.nhs.uk/tests-and-treatments/tracheostomy/",
    "blob": "25277f995a4c8ac3e36706dd3c96af2dbeb4698e",
    "reviewed": "2026-12-28"
  },
  {
    "id": "social-image-chest-drain-level-v1",
    "asset": "social_carousel/diagrams/chest-drain-level-v1.svg",
    "difficulty": "Medium",
    "subject": "Emergency Nursing",
    "stem": "Which chest-drain bottle position, X or Y, is correct?",
    "opts": [
      "X only",
      "Y only",
      "Both X and Y",
      "Neither X nor Y"
    ],
    "key": "A",
    "explanation": "The drainage bottle is kept below the point where the chest tube enters the body and remains upright, according to the care plan. Raising it can allow fluid to flow back toward the chest.",
    "tip": "Keep the chest drain bottle below the insertion point.",
    "source": "https://www.leedsth.nhs.uk/patients/resources/having-a-chest-drain-inserted/",
    "blob": "548d894a2eabdc19093ac560af74b9c6f5fa1374",
    "reviewed": "2026-12-28"
  },
  {
    "id": "social-image-colostomy-v1",
    "asset": "social_carousel/diagrams/colostomy-v1.svg",
    "difficulty": "Medium",
    "subject": "Gastrointestinal Nursing",
    "stem": "Which type of stoma is shown connected to the outer bowel at X?",
    "opts": [
      "Urostomy",
      "Gastrostomy",
      "Ileostomy",
      "Colostomy"
    ],
    "key": "D",
    "explanation": "The pink outer bowel represents the colon, or large intestine. A colostomy creates a stoma from the colon, whereas an ileostomy uses the end part of the small intestine.",
    "tip": "Colostomy connects the colon to a stoma.",
    "source": "https://www.niddk.nih.gov/health-information/digestive-diseases/ostomy-surgery-bowel/types",
    "blob": "512e6960d1f4e49371db053c7f39c6ee93e5e614",
    "reviewed": "2026-12-28"
  },
  {
    "id": "social-image-foley-balloon-v1",
    "asset": "social_carousel/diagrams/foley-balloon-v1.svg",
    "difficulty": "Easy",
    "subject": "Renal and Urinary System",
    "stem": "Which part of the indwelling urinary catheter is marked X?",
    "opts": [
      "Drainage eyelet",
      "Retention balloon",
      "Urine collection bag",
      "External drainage tube"
    ],
    "key": "B",
    "explanation": "The retention balloon helps keep an indwelling catheter in place inside the bladder. The catheter's drainage opening is a separate part near its tip.",
    "tip": "The retention balloon is inside the bladder.",
    "source": "https://www.nhs.uk/tests-and-treatments/urinary-catheters/",
    "blob": "8a4635b1a6be210ad0a82e7aeed2c7500feac4b3",
    "reviewed": "2026-12-28"
  },
  {
    "id": "social-image-gallbladder-v1",
    "asset": "social_carousel/diagrams/gallbladder-v1.svg",
    "difficulty": "Easy",
    "subject": "Anatomy and Physiology",
    "stem": "Which organ is marked X underneath the liver in the diagram?",
    "opts": [
      "Gallbladder",
      "Pancreas",
      "Appendix",
      "Spleen"
    ],
    "key": "A",
    "explanation": "The gallbladder is a small sac beneath the liver. It stores bile produced by the liver and releases it into the digestive tract when needed.",
    "tip": "The gallbladder stores bile.",
    "source": "https://www.niddk.nih.gov/health-information/digestive-diseases/gallstones/definition-facts",
    "blob": "e4c990cc1aec515842a5cb89c3094708857d391b",
    "reviewed": "2026-12-28"
  },
  {
    "id": "social-image-pulse-oximeter-v1",
    "asset": "social_carousel/diagrams/pulse-oximeter-v1.svg",
    "difficulty": "Easy",
    "subject": "Respiratory System",
    "stem": "Name the fingertip monitoring device shown in the illustration.",
    "opts": [
      "Blood glucose meter",
      "Peak flow meter",
      "Pulse oximeter",
      "Clinical thermometer"
    ],
    "key": "C",
    "explanation": "A fingertip pulse oximeter uses light to estimate blood oxygen saturation and pulse rate. It does not require a blood sample. Interpret readings alongside clinical assessment.",
    "tip": "A fingertip clip can estimate oxygen saturation.",
    "source": "https://www.fda.gov/consumers/consumer-updates/pulse-oximeter-basics",
    "blob": "60630d228169fd2a55724343249115532c592ad2",
    "reviewed": "2026-12-28"
  },
  {
    "id": "social-image-sagittal-plane-v1",
    "asset": "social_carousel/diagrams/sagittal-plane-v1.svg",
    "difficulty": "Easy",
    "subject": "Anatomy and Physiology",
    "stem": "Which anatomical plane separates the body into sides X and Y?",
    "opts": [
      "Transverse plane",
      "Coronal plane",
      "Oblique plane",
      "Sagittal plane"
    ],
    "key": "D",
    "explanation": "A sagittal plane runs from front to back and divides the body into right and left portions. A coronal plane divides front and back; a transverse plane divides upper and lower.",
    "tip": "Sagittal divides right and left.",
    "source": "https://training.seer.cancer.gov/anatomy/body/terminology.html",
    "blob": "0026719b46a807716e839c66cb5ef06b8fc07585",
    "reviewed": "2026-12-28"
  },
  {
    "id": "social-image-reservoir-mask-v1",
    "asset": "social_carousel/diagrams/reservoir-mask-v1.svg",
    "difficulty": "Easy",
    "subject": "Respiratory System",
    "stem": "Which part of this oxygen-delivery mask is marked X?",
    "opts": [
      "Reservoir bag",
      "Nasal prong",
      "Flowmeter",
      "Humidifier bottle"
    ],
    "key": "A",
    "explanation": "The soft reservoir bag holds oxygen for inhalation during use of this type of mask. A trained clinician ensures that the prescribed delivery device and settings are appropriate.",
    "tip": "The reservoir bag is attached below the mask.",
    "source": "https://www.ncbi.nlm.nih.gov/books/NBK596733/",
    "blob": "0d9b865122b4304d8ed33f0f683f87586c9578a1",
    "reviewed": "2026-12-28"
  },
  {
    "id": "social-image-blood-pressure-arm-v1",
    "asset": "social_carousel/diagrams/blood-pressure-arm-v1.svg",
    "difficulty": "Medium",
    "subject": "Nursing Foundations",
    "stem": "Which diagram shows correct arm support for blood-pressure measurement?",
    "opts": [
      "Y only",
      "X only",
      "Both arrangements",
      "Neither arrangement"
    ],
    "key": "B",
    "explanation": "For routine seated upper-arm blood-pressure measurement, the arm is supported so that the upper arm is at heart level. Letting the arm hang down can affect the reading.",
    "tip": "Support the cuffed upper arm at heart level.",
    "source": "https://www.cdc.gov/high-blood-pressure/measure/index.html",
    "blob": "666974625b2bb1785024a6452714251f09496d5b",
    "reviewed": "2026-12-28"
  }
]''')

def load_additional_images(root, item_class, validate_svg, blob_sha):
    root=Path(root).resolve()
    result=[]
    seen_ids=set()
    seen_blobs=set()
    for row in ROWS:
        source=urlparse(row["source"])
        if (source.scheme!="https" or source.hostname not in ("www.ncbi.nlm.nih.gov","www.nhs.uk","www.leedsth.nhs.uk","www.niddk.nih.gov","www.fda.gov","training.seer.cancer.gov","www.cdc.gov")
                or not row["id"].startswith("social-image-") or row["difficulty"] not in ("Easy","Medium")
                or len(row["opts"])!=4 or len(set(map(fingerprint,row["opts"])))!=4 or row["key"] not in ("A","B","C","D")):
            raise RuntimeError("Unreviewed diagram question metadata.")
        relative=Path(row["asset"])
        path=(root/relative).resolve()
        if not path.is_relative_to(root) or not relative.as_posix().startswith("social_carousel/diagrams/"):
            raise RuntimeError("Unapproved original diagram path.")
        raw=path.read_bytes()
        if blob_sha(raw)!=row["blob"] or row["blob"] in seen_blobs or row["id"] in seen_ids:
            raise RuntimeError("Original diagram identity changed or repeated; re-review.")
        validate_svg(raw)
        question=Question(row["id"],row["stem"],tuple(row["opts"]),row["key"],row["explanation"],
                          row["tip"],"NORCET-style practice","Original image practice",row["subject"],
                          (row["source"],),"social_carousel/additional_image_bank.py",row["difficulty"])
        result.append(item_class(question,relative,row["blob"],raw))
        seen_ids.add(row["id"])
        seen_blobs.add(row["blob"])
    return result
