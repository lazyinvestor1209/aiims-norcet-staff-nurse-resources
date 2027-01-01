"""Offline news-slot selector. No I/O, publishing, scraping, or model calls."""
from datetime import date, datetime, timedelta, timezone
import hashlib
import json
import re
from urllib.parse import urlsplit

IST = timezone(timedelta(hours=5, minutes=30))
SCOPES = {
    "nursing": frozenset({"norcet", "staff_nurse", "nursing_officer", "state_nursing"}),
    "exams": frozenset({"ssc", "rrb", "banking", "upsc", "police", "state_exam", "other_govt_exam"}),
}
KINDS = {"recruitment", "application_window", "result", "admit_card", "exam_date",
         "answer_key", "correction", "exam_postponement", "exam_delay", "exam_cancellation"}
DISRUPTIONS = frozenset({"exam_postponement", "exam_delay", "exam_cancellation"})
# Registry of candidate authorities, NOT a crawler allowlist. Access and reproduction
# are separate permission gates. No live source is enrolled by this PR.
SOURCES = {
    "aiims": ({"www.aiimsexams.ac.in", "aiimsexams.ac.in"}, {"norcet", "nursing_officer"}),
    "dsssb": ({"dsssb.delhi.gov.in"}, {"nursing_officer", "staff_nurse", "state_nursing", "state_exam"}),
    "hprca": ({"hprca.hp.gov.in"}, {"state_nursing", "staff_nurse", "state_exam"}),
    "hppsc": ({"hppsc.hp.gov.in", "www.hppsc.hp.gov.in"}, {"state_exam", "police", "state_nursing"}),
    "upsc": ({"upsc.gov.in", "www.upsc.gov.in", "cms.upsc.gov.in"}, {"upsc", "police", "other_govt_exam"}),
    "ssc": ({"ssc.gov.in"}, {"ssc"}),
    "rrb": ({"rrb.indianrailways.gov.in"}, {"rrb"}),
    "ibps": ({"www.ibps.in", "ibps.in"}, {"banking"}),
    "sbi": ({"sbi.co.in", "www.sbi.co.in"}, {"banking"}),
}
APPROVED = frozenset()
HEX = re.compile(r"^[0-9a-f]{64}$")
ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 ._:/()-]{0,100}$")
FACTS = {
    "vacancies", "application_start", "application_deadline", "exam_date",
    "released_on", "objection_deadline", "corrected_notice_id", "affected_exam_date"
}
DATE_FIELDS = FACTS - {"vacancies", "corrected_notice_id"}
REQUIRED = {
    "recruitment": {"vacancies", "application_start", "application_deadline"},
    "application_window": {"application_start", "application_deadline"},
    "result": {"released_on"}, "admit_card": {"released_on"},
    "exam_date": {"exam_date"}, "answer_key": {"released_on"},
    "correction": {"corrected_notice_id"},
    "exam_postponement": {"affected_exam_date"},
    "exam_delay": {"affected_exam_date"},
    "exam_cancellation": {"affected_exam_date"},
}
FIELDS = {"source", "notice_id", "exam", "subject", "kind", "issued_on", "issued_at",
          "verified_at", "official_url", "facts", "evidence", "review_receipt"}

def _digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":"),
                                    ensure_ascii=True).encode()).hexdigest()

def _date(s):
    if not isinstance(s, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
        raise ValueError("noncanonical date")
    return date.fromisoformat(s)

def _instant(s):
    t = datetime.fromisoformat(s)
    if t.tzinfo is None:
        raise ValueError("missing time zone")
    return t

def _id(s):
    if not isinstance(s, str) or not ID.fullmatch(s):
        raise ValueError("invalid identifier")
    return " ".join(s.casefold().split())

def identity(packet):
    return _digest([packet["source"], _id(packet["notice_id"]), packet["exam"]])

def fingerprint(packet):
    return _digest([identity(packet), packet["kind"], _id(packet["subject"]),
                    packet["issued_on"], packet["facts"]])

def _validate(p, account, now, approved):
    if set(p) != FIELDS or p["source"] not in approved:
        raise ValueError("unknown/missing fields or unapproved source")
    hosts, scopes = SOURCES[p["source"]]
    if p["exam"] not in SCOPES[account] or p["exam"] not in scopes:
        raise ValueError("out of account/source scope")
    _id(p["notice_id"])
    _id(p["subject"])
    if p["kind"] not in KINDS or not HEX.fullmatch(p["review_receipt"]):
        raise ValueError("missing trusted review receipt or kind")
    link = urlsplit(p["official_url"])
    if (link.scheme != "https" or link.netloc not in hosts or not link.path.startswith("/")
            or link.query or link.fragment or "/" == link.path):
        raise ValueError("invalid source URL")
    if re.search(r"login|candidate|otp|password|authenticate|session", link.path, re.I):
        raise ValueError("private candidate page")
    issued = _date(p["issued_on"])
    verified = _instant(p["verified_at"])
    # Exact timestamp only if the issuer supplies it. For date-only notices,
    # assume the earliest possible issue time to avoid replaying >48h backlog.
    issue_time = (datetime.combine(issued, datetime.min.time(), IST)
                  if p["issued_at"] is None else _instant(p["issued_at"]).astimezone(IST))
    if (issue_time.date() != issued or not timedelta(0) <= now - issue_time <= timedelta(hours=48)
            or verified > now or now - verified > timedelta(hours=12) or verified < issue_time):
        raise ValueError("stale/future notice or review")
    facts = p["facts"]
    if not isinstance(facts, dict) or not REQUIRED[p["kind"]].issubset(facts) or set(facts) - FACTS:
        raise ValueError("missing/unexpected facts")
    for field, v in facts.items():
        if field in DATE_FIELDS:
            d = _date(v)
            if field == "released_on" and (d < issued or d > now.date()):
                raise ValueError("unreleased result/card/key")
        elif field == "vacancies":
            if type(v) is not int or not 0 < v <= 1_000_000:
                raise ValueError("invalid vacancies")
        else:
            if _id(v) == _id(p["notice_id"]):
                raise ValueError("correction requires distinct official notice")
    if {"application_start", "application_deadline"} <= facts.keys():
        if _date(facts["application_start"]) > _date(facts["application_deadline"]):
            raise ValueError("inverted application dates")
    for field in ("application_deadline", "objection_deadline", "exam_date"):
        if field in facts and _date(facts[field]) < now.date():
            raise ValueError("event already expired")
    if p["kind"] == "correction" and set(facts) == {"corrected_notice_id"}:
        raise ValueError("no material correction")
    evidence = p["evidence"]
    required_evidence = set(facts)|{"notice_id", "subject", "kind", "issued_on", "exam"}
    if p["issued_at"] is not None:
        required_evidence.add("issued_at")
    if not isinstance(evidence, dict) or set(evidence) != required_evidence:
        raise ValueError("incomplete source evidence")
    for entry in evidence.values():
        if (not isinstance(entry, dict) or set(entry) != {"locator", "sha256"}
                or not HEX.fullmatch(entry["sha256"]) or not ID.fullmatch(entry["locator"])):
            raise ValueError("invalid evidence")
    return p

def nominal_slot(account, scheduled_at):
    if account not in SCOPES or scheduled_at.tzinfo is None:
        raise ValueError("invalid scheduled slot")
    t = scheduled_at.astimezone(IST)
    if t.minute or t.second or t.microsecond or t.hour not in (6, 10, 16, 20):
        raise ValueError("not a nominal publishing slot")
    return f"{account}:{t.date().isoformat()}:{t.hour:02d}"

def _select(account, scheduled_at, now, packets, receipts, approved):
    """Only select; trusted caller must atomically reserve then confirm publication."""
    slot = nominal_slot(account, scheduled_at)
    now = now.astimezone(IST)
    nominal = scheduled_at.astimezone(IST)
    if nominal.hour not in (6, 16, 20) or not nominal <= now <= nominal + timedelta(minutes=30):
        return None
    # All receipts, not merely current-day history, must include earlier/manual news.
    # An incomplete/malformed ledger is not a reason to bypass deduplication.
    if not isinstance(receipts, list) or not isinstance(packets, list) or len(packets) > 30:
        return None
    seen, seen_fp = set(), set()
    for r in receipts:
        try:
            if (set(r) != {"slot", "identity", "fingerprint", "media_id"}
                    or not HEX.fullmatch(r["identity"]) or not HEX.fullmatch(r["fingerprint"])
                    or not isinstance(r["media_id"], str) or not re.fullmatch(r"\d{1,30}", r["media_id"])
                    or not re.fullmatch(r"(nursing|exams):\d{4}-\d{2}-\d{2}:(06|16|10|20)", r["slot"])):
                return None
            _date(r["slot"].split(":")[1])
            if r["slot"] == slot:
                return None  # same slot may never be selected twice
            seen.add(r["identity"])
            seen_fp.add(r["fingerprint"])
        except (TypeError, KeyError, ValueError, AttributeError):
            return None
    valid = {}
    conflicts = set()
    for p in packets:
        try:
            _validate(p, account, now, approved)
            key, fp = identity(p), fingerprint(p)
            if key in seen or fp in seen_fp:
                continue
            if key in valid and fingerprint(valid[key]) != fp:
                conflicts.add(key)
            valid[key] = p
        except (TypeError, KeyError, ValueError, AttributeError, OverflowError):
            continue
    def rank(p):
        # Genuine deadlines outrank recency; do not label any item viral.
        deadlines = [_date(p["facts"][k]) for k in ("application_deadline", "objection_deadline", "exam_date")
                     if k in p["facts"]]
        urgent = any(now.date() <= d <= now.date() + timedelta(days=2) for d in deadlines)
        # Exam disruption is inherently actionable; never fabricate urgency.
        disrupts = p["kind"] in DISRUPTIONS
        family = 0 if p["exam"] in {"ssc", "rrb", "norcet", "staff_nurse", "nursing_officer"} else 1
        return (not disrupts, not urgent, family, -_date(p["issued_on"]).toordinal(), identity(p))
    candidates = [p for k, p in valid.items() if k not in conflicts]
    return min(candidates, key=rank) if candidates else None

def select_news(account, scheduled_at, now, packets, receipts):
    """Production default is deliberately inert until source approvals are enrolled."""
    if now.tzinfo is None:
        raise ValueError("missing current time zone")
    return _select(account, scheduled_at, now, packets, receipts, APPROVED)
