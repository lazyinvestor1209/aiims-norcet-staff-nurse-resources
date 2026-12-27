import unittest, datetime as dt
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from publisher import TZ, CRONS, slot_for, fresh_state, Meta, stats_for, caption, choose
from question_bank import extract, fingerprint

# Synthetic, non-publishable parser fixture; no medical or real exam claim.
SAMPLE="""# Test fixture
### Q001. Which sample item belongs to this test fixture?
**Question ID:** TEST-1
**🟣 Example Exam, 2020 — Source-based adaptation of official item 1**
- **A.** First
- **B.** Second
- **C.** Third
- **D.** Fourth
<details><summary>Answer and explanation</summary>
**Correct: A. First**
- **A.** Correct: The fixture uses the first item as the answer for testing.
**Exam clue:** First is the answer in the fixture.
**Source locator:** [Paper](https://example.gov.in/test.pdf)
**Academic reference:** [Clinical source](https://example.gov/test)
</details>
"""

class TestPublisher(unittest.TestCase):
    def test_slots(self):
        for cron,h in CRONS.items():
            t=dt.datetime(2026,12,28,h,5,tzinfo=TZ)
            self.assertEqual(slot_for(t,cron),(f"2026-12-28-{h:02d}",h))
        with self.assertRaises(ValueError): slot_for(dt.datetime(2026,12,28,8,0,tzinfo=TZ),"30 0 * * *")
        with self.assertRaises(ValueError): slot_for(dt.datetime(2026,12,28,6,0,tzinfo=TZ),"unknown")
    def test_fingerprints(self):
        self.assertEqual(fingerprint("Question 1?"),fingerprint("QUESTION 1"))
        self.assertEqual(len(fresh_state()["used_stems"]),2)
    def test_strict_parser(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            path=root/"Chapters"/"Test"/"Previous-Year-Questions"/"fixture.md"
            path.parent.mkdir(parents=True)
            path.write_text(SAMPLE)
            result=extract(path,root)
            self.assertEqual(len(result),1)
            self.assertEqual(result[0].letter,"A")
            path.write_text(SAMPLE.replace("Correct: A. First","Correct: C. First"))
            self.assertEqual(extract(path,root),[])
            path.write_text(SAMPLE.replace("https://example.gov.in/test.pdf","https://example.com/test"))
            self.assertEqual(extract(path,root),[])
    def test_account_guard(self):
        api=Meta("fake-secret","v23.0")
        with patch.object(api,"call",return_value={"username":"wrong","user_id":"123"}):
            with self.assertRaises(RuntimeError): api.verify()
        with patch.object(api,"call",return_value={"username":"sarkaripe.nursing","user_id":"123"}):
            self.assertEqual(api.verify(),"123")
        with self.assertRaises(RuntimeError): Meta("","v23.0")
    def test_stale_stats(self):
        self.assertIsNotNone(stats_for(dt.date(2026,12,28)))
        self.assertIsNone(stats_for(dt.date(2027,1,10)))
    def test_empty_bank_fails_closed(self):
        with self.assertRaises(RuntimeError): choose([],fresh_state(),6,dt.date(2026,12,28))

if __name__=="__main__": unittest.main()
