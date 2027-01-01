"""Source-specific motion admission, separate from media generation.

Only independently reviewed exact source/transcript records may be added.
The two geometric pilots are held: none is an admitted production lesson.
No generated script, model response or preview can approve its own digest.
"""
from dataclasses import dataclass, replace
from types import MappingProxyType

from social_visuals.concept_3d import MotionError, reviewed_cards


@dataclass(frozen=True)
class MotionAdmission:
    account: str
    source_id: str
    lesson: str
    source: str
    transcript_sha256: str
    section_word_counts: tuple[int, ...]


# A subsequent source/editorial review must add a literal reviewed record.
# Do not populate from user inputs, generated text, or observed provider output.
PRODUCTION_ADMISSIONS = MappingProxyType({})


def apply_reviewed_motion(phase, *, account, source_id, source):
    """Dispatch an already selected and independently reviewed concept.

    Most concepts have no 3D admission and keep their appropriate narrated 2D
    visuals. An admitted concept must use its exact 3D asset or fail closed.
    This code never changes selection, ledger identity, or request count.
    """
    admission = PRODUCTION_ADMISSIONS.get((account, source_id))
    if admission is None:
        return phase
    if (type(admission) is not MotionAdmission or admission.account != account
            or admission.source_id != source_id or admission.source != source):
        raise MotionError("VISUAL_ADMISSION_IDENTITY_MISMATCH")
    cards = reviewed_cards(lesson=admission.lesson, account=account, source=source,
                           transcript=phase.transcript,
                           approved_transcript_sha256=admission.transcript_sha256)
    counts = admission.section_word_counts
    if (len(counts) != len(cards) or not all(type(c) is int and c > 0 for c in counts)
            or sum(counts) != len(phase.transcript.split())):
        raise MotionError("VISUAL_ADMISSION_SECTION_MISMATCH")
    return replace(phase, visual_frames=cards, weights=counts, motion_review=admission,
                   speed=1.0)


def validate_motion(phase):
    """Revalidate typed card and speech binding before any provider request."""
    admission = phase.motion_review
    if (type(admission) is not MotionAdmission or
            PRODUCTION_ADMISSIONS.get((admission.account, admission.source_id)) != admission):
        raise MotionError("VISUAL_PRODUCTION_ADMISSION_REQUIRED")
    if (phase.speed != 1 or phase.weights != admission.section_word_counts
            or sum(phase.weights) != len(phase.transcript.split())):
        raise MotionError("VISUAL_MOTION_TIMING_MISMATCH")
    cards = reviewed_cards(lesson=admission.lesson, account=admission.account,
                           source=admission.source, transcript=phase.transcript,
                           approved_transcript_sha256=admission.transcript_sha256)
    if tuple(phase.visual_frames) != cards:
        raise MotionError("VISUAL_SCENE_ORDER_MISMATCH")
    return admission


def require_answer_motion(phase, *, account, source_id, evidence):
    """Motion on Q1 explanation only: selected source and exact speech must match."""
    admission = PRODUCTION_ADMISSIONS.get((account,source_id))
    sources = (evidence,) if isinstance(evidence,str) else tuple(evidence)
    if admission is None or admission.source not in sources:
        raise MotionError("VISUAL_MCQ_ADMISSION_REQUIRED")
    updated=apply_reviewed_motion(phase,account=account,source_id=source_id,source=admission.source)
    validate_motion(updated)
    return updated
