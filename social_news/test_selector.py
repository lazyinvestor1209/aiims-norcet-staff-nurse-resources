"""Test only synthetic records; no publication, network, or actual vacancy claims."""
import copy
import unittest
from datetime import datetime, timedelta
from social_news.selector import IST, _select, select_news, identity, fingerprint, nominal_slot

NOW = datetime(2027, 1, 1, 16, 1, tzinfo=IST)
AT = NOW.replace(minute=0)
H = "a" * 64
APPROVED_FIXTURE = {"dsssb", "ssc", "aiims", "upsc"}

def packet(source="dsssb", exam="nursing_officer", kind="recruitment"):
    facts = {"vacancies": 123, "application_start": "2027-01-02",
             "application_deadline": "2027-01-09"} if kind == "recruitment" else {"affected_exam_date": "2027-01-03"} if kind in {"exam_delay", "exam_cancellation", "exam_postponement"} else {"released_on": "2027-01-01"}
    host = {"dsssb": "dsssb.delhi.gov.in", "ssc": "ssc.gov.in", "aiims": "www.aiimsexams.ac.in", "upsc": "upsc.gov.in"}[source]
    return {"source": source, "notice_id": "synthetic-fixture-01", "exam": exam,
            "kind": kind, "subject": "Synthetic Test Fixture",
            "issued_on": "2027-01-01", "issued_at": None, "verified_at": "2027-01-01T15:55:00+05:30",
            "official_url": f"https://{host}/synthetic-fixture.pdf", "facts": facts,
            "review_receipt": H,
            "evidence": {k: {"sha256": H, "locator": "fixture page 1"} for k in
                         set(facts)|{"notice_id", "subject", "kind", "issued_on", "exam"}}}

def choose(packets=None, account="nursing", at=AT, now=NOW, receipts=None):
    return _select(account, at, now, [packet()] if packets is None else packets,
                   [] if receipts is None else receipts, APPROVED_FIXTURE)

class SelectionTests(unittest.TestCase):
    def test_inert_production(self):
        self.assertIsNone(select_news("nursing", AT, NOW, [packet()], []))

    def test_relevant_news(self):
        p = packet()
        self.assertEqual(choose([p]), p)
        self.assertEqual(choose([packet("ssc", "ssc")], account="exams")["exam"], "ssc")

    def test_wrong_account_or_authority(self):
        self.assertIsNone(choose([packet("ssc", "ssc")]))
        self.assertIsNone(choose([packet("ssc", "nursing_officer")]))
        self.assertIsNone(choose(account="exams"))
        self.assertIsNone(choose([packet("dsssb", "banking")], account="exams"))

    def test_only_mcq_slot_and_no_late_conversion(self):
        self.assertIsNotNone(choose(at=AT.replace(hour=20), now=NOW.replace(hour=20)))
        self.assertIsNone(choose(at=AT.replace(hour=10), now=NOW.replace(hour=10)))
        self.assertIsNone(choose(now=NOW+timedelta(minutes=31)))
        with self.assertRaises(ValueError):
            nominal_slot("exams", NOW)

    def test_invalid_notice_or_evidence(self):
        for key, value in [("official_url", "https://dsssb.delhi.gov.in.evil.example/"),
                           ("official_url", "https://dsssb.delhi.gov.in/candidate/login"),
                           ("review_receipt", "invented"),
                           ("issued_on", "2026-12-27"),
                           ("issued_on", "2027-01-02"),
                           ("verified_at", "2027-01-01T15:55:00"),
                           ("verified_at", "2027-01-01T16:05:00+05:30"),
                           ("evidence", {})]:
            with self.subTest(key=key, value=value):
                p = packet()
                p[key] = value
                self.assertIsNone(choose([p]))
        for key, value in [("vacancies", True), ("vacancies", 0),
                           ("application_deadline", "2026-12-31"),
                           ("application_start", "2027-01-10")]:
            p = packet()
            p["facts"][key] = value
            self.assertIsNone(choose([p]))

    def test_receipt_and_same_day(self):
        p = packet()
        r = {"identity": identity(p), "fingerprint": fingerprint(p),
             "slot": "nursing:2026-12-31:06", "media_id": "123"}
        self.assertIsNone(choose([p], receipts=[r]))
        p["facts"]["vacancies"] = 321  # same notice cannot be recycled as new
        self.assertIsNone(choose([p], receipts=[r]))
        p["notice_id"] = "synthetic-fixture-02"
        self.assertEqual(choose([p], receipts=[r]), p)
        r["slot"] = "nursing:2027-01-01:06"
        self.assertEqual(choose([p], receipts=[r]), p)  # distinct fresh news allowed later
        r["slot"] = "nursing:2027-01-01:16"
        self.assertIsNone(choose([p], receipts=[r]))
        self.assertIsNone(choose([p], receipts=[{}]))

    def test_conflict_rejected(self):
        p = packet()
        q = copy.deepcopy(p)
        q["facts"]["vacancies"] = 999
        self.assertIsNone(choose([p, q]))

    def test_urgent_then_stable(self):
        p = packet()
        q = copy.deepcopy(p)
        q["notice_id"] = "synthetic-urgent-02"
        q["facts"]["application_deadline"] = "2027-01-02"
        self.assertEqual(choose([p, q]), q)
        self.assertEqual(choose([q, p]), q)

    def test_48_hour_freshness_date_only_and_timestamp(self):
        p = packet()
        p["issued_on"] = "2026-12-30"
        self.assertIsNone(choose([p]))  # date-only cannot prove <=48h
        p["issued_at"] = "2026-12-30T16:02:00+05:30"
        p["evidence"]["issued_at"] = {"sha256": H, "locator": "fixture page 1"}
        self.assertEqual(choose([p]), p)
        p["issued_at"] = "2026-12-30T16:00:00+05:30"
        self.assertIsNone(choose([p]))  # 48h01m
        p["issued_at"] = "2026-12-31T16:02:00+05:30"
        self.assertIsNone(choose([p]))  # official date mismatch

    def test_scope_priority_and_disruption(self):
        p = packet("ssc", "ssc")
        q = packet("upsc", "upsc")
        self.assertEqual(choose([p, q], account="exams"), p)
        d = packet("upsc", "police", "exam_postponement")
        self.assertEqual(choose([p, d], account="exams"), d)
        self.assertIsNone(choose([d], account="nursing"))
        d["facts"].pop("affected_exam_date")
        self.assertIsNone(choose([d], account="exams"))

    def test_future_release_rejected(self):
        p = packet("ssc", "ssc", "result")
        p["facts"]["released_on"] = "2027-01-02"
        self.assertIsNone(choose([p], account="exams"))

if __name__ == "__main__":
    unittest.main()
