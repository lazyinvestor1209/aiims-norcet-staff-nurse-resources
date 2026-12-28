"""Curated same-topic morning lesson/MCQ pairings.

IDs refer to independently written reviewed fact-bank questions, not copied
exam items. Pairings intentionally test a concept taught earlier the same day.
Do not silently pick an unrelated question if a paired reserve is exhausted.
"""
PAIRS = {
    "concept-gas-exchange-v1": ("fact:resp-alveoli", "fact:resp-ventilation"),
    "concept-nephron-v1": ("fact:renal-nephron", "fact:renal-components", "fact:renal-ureter"),
    "concept-digestion-v1": ("fact:digest-small", "fact:digest-large", "fact:digest-ingestion"),
    "concept-safe-injections-v1": ("fact:ipc-syringe",),
    "concept-standard-precautions-v1": ("fact:ipc-all", "fact:ipc-ppe", "fact:ipc-equipment"),
    "concept-glove-safety-v1": ("fact:ipc-gloved", "fact:ipc-clean-site"),
    "concept-hand-hygiene-v1": ("fact:ipc-before-contact", "fact:ipc-visible", "fact:ipc-clean-site", "fact:ipc-gloved"),
}

from supplemental_lessons import MORNING_PAIRS
PAIRS.update(MORNING_PAIRS)

def future_pair_ids(ledger):
    """Protect all reviewed alternatives for concepts not yet reserved."""
    used={entry.get('concept_id') for entry in ledger.get('slots',{}).values()}
    return {qid for concept,ids in PAIRS.items() if concept not in used for qid in ids}

def reserved_pair_ids(ledger):
    """Hold paired items until explicitly consumed; never recycle on failure."""
    return {e["paired_question_id"] for e in ledger.get("slots",{}).values()
            if e.get("paired_question_id")}

def reserved_pair_hashes(ledger):
    return {e["paired_stem_hash"] for e in ledger.get("slots",{}).values()
            if e.get("paired_stem_hash")}

def reserved_pair_stems(ledger):
    return {e["paired_stem_text"] for e in ledger.get("slots",{}).values()
            if e.get("paired_stem_text")}
