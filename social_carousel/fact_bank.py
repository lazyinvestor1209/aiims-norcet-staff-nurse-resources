"""Build original exam-style MCQs offline from a source-checked fact library.

The facts, wrong choices, explanation and difficulty are curated in Git.
This is deterministic generation, not an LLM or an independent medical review.
Each fact can be consumed at most once through its immutable ledger ID.
"""
from pathlib import Path
import hashlib
import re

# References inspected 2026-12-28. New rows must be checked against the actual
# page, not just the domain. Original fact cues and explanations, not copied
# assessment items. No treatment/dosage generation or fabricated PYQ attribution.
SEER = "https://training.seer.cancer.gov/anatomy/"
SOURCES = {
    "body": SEER + "body/review.html",
    "bodyintro": SEER + "body/",
    "bodyfunctions": SEER + "body/functions.html",
    "cells": SEER + "cells_tissues_membranes/review.html",
    "skeletal": SEER + "skeletal/review.html",
    "articulations": SEER + "skeletal/articulations.html",
    "muscular": SEER + "muscular/review.html",
    "nervous": SEER + "nervous/review.html",
    "cns": SEER + "nervous/organization/cns.html",
    "endocrine": SEER + "endocrine/review.html",
    "thyroid": SEER + "endocrine/glands/thyroid.html",
    "adrenal": SEER + "endocrine/glands/adrenal.html",
    "pancreas": SEER + "endocrine/glands/pancreas.html",
    "pituitary": SEER + "endocrine/glands/pituitary.html",
    "reproductive": SEER + "reproductive/review.html",
    "respiratory": SEER + "respiratory/review.html",
    "respvent": SEER + "respiratory/mechanics.html",
    "digestive": SEER + "digestive/",
    "digeststructure": SEER + "digestive/structure.html",
    "intestine": SEER + "digestive/regions/intestine.html",
    "urinary": SEER + "urinary/review.html",
    "lymphatic": SEER + "lymphatic/review.html",
    "cdcstandard": "https://www.cdc.gov/infection-control/hcp/basics/standard-precautions.html",
    "cdccore": "https://www.cdc.gov/infection-control/hcp/core-practices/index.html",
    "cdctrans": "https://www.cdc.gov/infection-control/hcp/basics/transmission-based-precautions.html",
}
PROMPTS = {
    "term": "Which term describes {cue}?",
    "structure": "Which structure {cue}?",
    "hormone": "Which hormone {cue}?",
    "process": "Which process {cue}?",
    "question": "{cue}",
}
REL = Path("social_carousel/verified_facts.tsv")


def compile_facts(path):
    """Compile validated records. Reject the entire malformed library."""
    # Local import keeps this module independent at initialization.
    from question_bank import Question, fingerprint
    result = []
    seen_ids, seen_stems = set(), set()
    for lineno, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip() or line.startswith("#"):
            continue
        row = [field.strip() for field in line.split("|")]
        def invalid():
            raise ValueError(f"Invalid source-checked fact at line {lineno}; no publication.")
        if len(row) != 11 or not all(row):
            invalid()
        fid, level, subject, source, prompt, answer, d1, d2, d3, explanation, tip = row
        if (not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)+", fid)
                or fid in seen_ids or level not in ("Easy", "Medium")
                or source not in SOURCES or len(subject) > 35
                or subject.lower() == "cardiovascular system"):
            invalid()
        template, sep, cue = prompt.partition(":")
        if not sep or template not in PROMPTS or not cue or (template == "question") != cue.endswith("?"):
            invalid()
        stem = PROMPTS[template].format(cue=cue)
        sh = fingerprint(stem)
        options = [answer, d1, d2, d3]
        if (sh in seen_stems or len(stem) > 260 or any(len(o) > 160 for o in options)
                or len(set(map(fingerprint, options))) != 4
                or not (25 <= len(explanation) <= 480 and 5 <= len(tip) <= 150)):
            invalid()
        # Shuffle deterministically on immutable ID + option text, recompute key.
        # Reruns produce the identical question and letter; option reordering never
        # makes a fact eligible again. No unverified distractors are synthesized.
        options.sort(key=lambda o: hashlib.sha256((fid + "\0" + o).encode()).digest())
        qid = "fact:" + fid
        letter = "ABCD"[options.index(answer)]
        seen_ids.add(fid)
        seen_stems.add(sh)
        result.append(Question(qid, stem, tuple(options), letter, explanation, tip,
                               "NORCET-style practice", "NORCET-style practice",
                               subject, (SOURCES[source],), REL.as_posix(), level))
    if not result:
        raise ValueError("Empty source-checked fact library; no publication.")
    return result


def load_facts(root):
    path = Path(root) / REL
    return compile_facts(path) if path.is_file() else []
