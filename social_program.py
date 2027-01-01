"""Owner-approved prospective social editorial program. Disabled until release gates pass.
The current publishing epoch and historical slot identities remain unchanged.
"""
import datetime as dt

# Set a future whole IST date only in the coordinated reviewed activation.
CUTOVER = None
REEL_HOURS=(6,16,19)
CAROUSEL_HOURS=(10,)
EXAMS_SLOTS={6:"mcq_reel",10:"carousel",16:"concept_reel",19:"mcq_reel"}
NURSING_REELS={6:"clinical_mcq_reel",16:"concept_reel",19:"mcq_reel"}
REEL_CRONS={"30 0 * * *":6,"30 10 * * *":16,"30 13 * * *":19}

def active(day):
    if type(day) is not dt.date:
        raise ValueError("Expected nominal IST date.")
    return CUTOVER is not None and day>=CUTOVER

def needs_3d(day,hour):
    return active(day) and hour==19

def require_program_reel(day, hour, *, narrated):
    if active(day) and hour in REEL_HOURS and not narrated:
        raise RuntimeError("New editorial program requires approved narration; no old-renderer fallback.")
