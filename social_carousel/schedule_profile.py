"""Date-effective Nursing nominal format routing; manual commands remain independent."""
import datetime as dt
import re
import sys
from pathlib import Path as _ProgramPath
sys.path.insert(0,str(_ProgramPath(__file__).resolve().parents[1]))
import social_program as program

# Owner-approved next daily profile; deploy before the first nominal slot.
# A later release must move this date through a reviewed migration.
SCHEDULE_CUTOVER=dt.date(2026,12,31)
# Third profile: both accounts have identical four nominal slots. Keep Dec31 intact.
THREE_REELS_CUTOVER=dt.date(2027,1,1)
LEGACY_CAROUSEL_HOURS=(6,13,18)
CAROUSEL_HOURS=(7,13)
LEGACY_REEL_HOURS=(7,20,22)
REEL_HOURS=(6,18,20,22)
THREE_REEL_CAROUSEL_HOURS=(10,)
THREE_REEL_HOURS=(6,16,20)

def carousel_hours(day):
    if day>=THREE_REELS_CUTOVER: return THREE_REEL_CAROUSEL_HOURS
    return LEGACY_CAROUSEL_HOURS if day<SCHEDULE_CUTOVER else CAROUSEL_HOURS

def reel_hours(day):
    if program.active(day): return program.REEL_HOURS
    if day>=THREE_REELS_CUTOVER: return THREE_REEL_HOURS
    return LEGACY_REEL_HOURS if day<SCHEDULE_CUTOVER else REEL_HOURS

def reel_kind(day,hour):
    if hour not in reel_hours(day): raise ValueError("Unknown nominal nursing Reel hour.")
    if program.active(day): return program.NURSING_REELS[hour]
    if hour==(20 if day>=THREE_REELS_CUTOVER else 22): return "concept_reel"
    if day>=SCHEDULE_CUTOVER and hour==(16 if day>=THREE_REELS_CUTOVER else 18): return "clinical_mcq_reel"
    return "mcq_reel"

def requires_pair(day,hour):
    return day<SCHEDULE_CUTOVER and hour==7

def delivery_minutes(day,hour):
    if hour not in carousel_hours(day)+reel_hours(day): raise ValueError("Unknown nominal nursing hour.")
    return 45 if hour in (6,7) else 90

def nominal_aliases(slot):
    """Other media-kind spelling of same date/hour only, never a manual key."""
    match=re.fullmatch(r"(reel-)?(\d{4}-\d{2}-\d{2})-(\d{2})",slot)
    if not match: return (slot,)
    prefix,stamp,hour=match.groups()
    try: day=dt.date.fromisoformat(stamp)
    except ValueError: return (slot,)
    if int(hour) not in carousel_hours(day)+reel_hours(day): return (slot,)
    return (slot,stamp+"-"+hour if prefix else "reel-"+stamp+"-"+hour)
