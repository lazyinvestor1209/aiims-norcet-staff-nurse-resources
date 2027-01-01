"""Independently reviewed Hindi voice text only; no automatic translation.

A changed key, wording, option order, evidence link or clinical qualification
invalidates the corresponding narration. Never use this text to replace the
English question bank, caption, visible explanation or website content.
"""
from hashlib import sha256
import json
from pathlib import Path
import re

from question_bank import normalized_stem

MANIFEST=Path(__file__).with_name("nursing_hindi_narration.json")

def source_digest(value):
    return sha256(json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()

def fact_digest(q):
    return source_digest([q.id,q.stem,list(q.options),q.letter,q.explanation,q.tip,
                          q.subject,list(q.evidence),q.path,q.difficulty,q.exam,q.label])

def plain_hindi(text):
    # A structural sanity check, not a semantic translator or a clinical review.
    # Mixed English medical terminology is intentionally permitted.
    return (isinstance(text,str) and text==text.strip()
            and bool(re.search(r"[\u0900-\u097f]",text))
            and 15<=len(text)<=1200
            and not any(ord(c)<32 for c in text))

def bank():
    try:
        data=json.loads(MANIFEST.read_text(encoding="utf-8"))
        if set(data)!={"version","facts","concepts"} or data["version"]!=1:
            raise ValueError
        if not isinstance(data["facts"],dict) or not isinstance(data["concepts"],dict):
            raise ValueError
        for key,record in data["facts"].items():
            if (not key.startswith("fact:") or set(record)!={"source_sha256","body_hi"}
                    or not re.fullmatch(r"[0-9a-f]{64}",record["source_sha256"]) or not plain_hindi(record["body_hi"])):
                raise ValueError
        for key,record in data["concepts"].items():
            if (not isinstance(key,str) or not key or set(record)!={"source_sha256","cards_hi"}
                    or not re.fullmatch(r"[0-9a-f]{64}",record["source_sha256"])
                    or not isinstance(record["cards_hi"],list) or len(record["cards_hi"])!=5
                    or not all(plain_hindi(card) for card in record["cards_hi"])):
                raise ValueError
        return data
    except (OSError,ValueError,TypeError,KeyError,AttributeError):
        raise RuntimeError("NURSING_HINDI_REVIEW_INVENTORY_INVALID") from None

def fact_body(q,data=None):
    inventory=bank() if data is None else data
    row=inventory["facts"].get(q.id)
    if row is None or row["source_sha256"]!=fact_digest(q):
        return None
    return row["body_hi"]

def concept_sections(lesson,data=None):
    inventory=bank() if data is None else data
    row=inventory["concepts"].get(lesson["id"])
    if row is None or row["source_sha256"]!=source_digest(lesson):
        return None
    return tuple(row["cards_hi"])

def answer_transcript(q,data=None):
    if q.letter not in ("A","B","C","D") or len(q.options)!=4:
        raise RuntimeError("NURSING_HINDI_ANSWER_KEY_INVALID")
    body=fact_body(q,data)
    if body is None:
        raise RuntimeError("NURSING_HINDI_SOURCE_REVIEW_REQUIRED")
    # The correct option letter and exact English answer come from the original,
    # verified question, not from translated free text.
    return "सही जवाब है option "+q.letter+". "+q.options["ABCD".index(q.letter)].rstrip(".")+". "+body

def no_hindi_cross_clue(first,second,data=None):
    # In addition to the existing source-exact distinct_second guard, check
    # visible English medical terms retained in the Hindi explanation.
    if second.letter not in ("A","B","C","D") or len(second.options)!=4:
        return False
    correct=normalized_stem(second.options["ABCD".index(second.letter)])
    transcript=normalized_stem(answer_transcript(first,data))
    return bool(correct) and (" "+correct+" ") not in (" "+transcript+" ")

def choose_first(candidates,day,clinical=False,data=None):
    inventory=bank() if data is None else data
    eligible=[q for q in candidates if q.difficulty=="Easy" and fact_body(q,inventory) is not None]
    if not eligible:
        raise RuntimeError("NURSING_HINDI_REVIEW_RESERVE_EMPTY")
    cases=[q for q in eligible if re.match(r"^(?:A|An|The) (?:nurse|healthcare worker|patient|client|caregiver|child|infant|newborn)\b",q.stem,re.I)]
    if clinical and cases:
        return min(cases,key=lambda q:sha256((day.isoformat()+"|clinical|"+q.id).encode()).hexdigest()),True
    subjects=sorted({q.subject for q in eligible})
    start=day.toordinal()%len(subjects); rotation=subjects[start:]+subjects[:start]
    # The existing reviewed fact IDs, content/history filters and subject
    # rotation are retained; never generate a replacement fact or rewrite it.
    return min(eligible,key=lambda q:(rotation.index(q.subject),
        sha256((day.isoformat()+"|"+q.id).encode()).hexdigest())),False

def choose_second(candidates,first,day,data=None):
    from daily_reel_preview import distinct_second
    inventory=bank() if data is None else data
    eligible=[q for q in candidates if distinct_second(first,q) and no_hindi_cross_clue(first,q,inventory)]
    if not eligible:
        raise RuntimeError("NURSING_HINDI_DISTINCT_SECOND_RESERVE_EMPTY")
    preferred="Medium" if day.toordinal()%4==0 else "Easy"
    # Second question is English-only and unanswered. Preserve the remaining
    # reviewed Hindi answer pool where a distinct, eligible alternative exists.
    return min(eligible,key=lambda q:(fact_body(q,inventory) is not None,q.difficulty!=preferred,
       sha256((day.isoformat()+"|second|"+first.id+"|"+q.id).encode()).hexdigest()))

def choose_concept(inventory,ledger,data=None):
    translations=bank() if data is None else data
    used={entry.get(k) for entry in ledger["slots"].values() for k in
          ("concept_id","image_concept_id","revision_id","concept_reel_id")}
    eligible=[lesson for lesson in inventory if lesson["id"] not in used
              and concept_sections(lesson,translations) is not None]
    if not eligible:
        raise RuntimeError("NURSING_HINDI_CONCEPT_REVIEW_RESERVE_EMPTY")
    if len(eligible)<=3:
        print(f"NURSING_HINDI_CONCEPT_RESERVE_LOW: {len(eligible)-1} reviewed concepts after selection.",flush=True)
    return eligible[0]
