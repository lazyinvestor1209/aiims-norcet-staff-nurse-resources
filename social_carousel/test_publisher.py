import unittest, datetime as dt
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from publisher import TZ, CRONS, slot_for, test_slot_for, test_confirmed, fresh_state, Meta, stats_for, caption, choose
from question_bank import extract, fingerprint, Question

# Synthetic, non-publishable parser fixture; no medical or real exam claim.
SAMPLE="""# Test fixture
### Q001. Which sample item belongs to this test fixture?
**Question ID:** TEST-1
**Difficulty:** 🟢 Easy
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
            self.assertEqual(result[0].difficulty,"Easy")
            for label,value in (("🟡 Medium","Medium"),("🔴 Difficult","Difficult"),("Hard","Hard")):
                path.write_text(SAMPLE.replace("🟢 Easy",label))
                self.assertEqual(extract(path,root)[0].difficulty,value)
            path.write_text(SAMPLE.replace("**Difficulty:** 🟢 Easy\n",""))
            self.assertEqual(extract(path,root)[0].difficulty,"Unclassified")
            path.write_text(SAMPLE.replace("**Difficulty:** 🟢 Easy","**Difficulty:** 🟢 Easy\n**Difficulty:** Medium"))
            self.assertEqual(extract(path,root)[0].difficulty,"Unclassified")
            path.write_text(SAMPLE.replace("Correct: A. First","Correct: C. First"))
            self.assertEqual(extract(path,root),[])
            path.write_text(SAMPLE.replace("https://example.gov.in/test.pdf","https://example.com/test"))
            self.assertEqual(extract(path,root),[])
    def test_account_guard(self):
        api=Meta("fake-secret")
        self.assertEqual(api.base,"https://graph.facebook.com/v25.0/")
        with patch.object(api,"call",return_value={"data":[{"username":"wrong","id":"123"}]}):
            with self.assertRaises(RuntimeError): api.verify()
        correct={"username":"sarkaripe.nursing","id":"123"}
        with patch.object(api,"call",side_effect=[{"data":[{"username":"wrong","id":"456"},correct]},correct]) as call:
            self.assertEqual(api.verify(),"123")
            self.assertEqual(call.call_args_list[0].args[0],"me/assigned_instagram_accounts")
            self.assertEqual(call.call_args_list[1].args[0],"123")
        with patch.object(api,"call",side_effect=[{"data":[correct]},{"username":"wrong","id":"123"}]):
            with self.assertRaises(RuntimeError): api.verify()
        with patch.object(api,"call",return_value={"data":[correct,dict(correct,id="456")]}):
            with self.assertRaises(RuntimeError): api.verify()
        explicit=Meta("fake-secret",user_id="123")
        with patch.object(explicit,"call",return_value=correct) as call:
            self.assertEqual(explicit.verify(),"123")
            self.assertEqual(call.call_count,1)
        with self.assertRaises(RuntimeError): Meta("","v23.0")
        with self.assertRaises(RuntimeError): Meta("fake-secret",user_id="not-an-id")
    def test_assigned_account_pagination(self):
        api=Meta("fake-secret")
        correct={"username":"sarkaripe.nursing","id":"123"}
        with patch.object(api,"call",side_effect=[
            {"data":[],"paging":{"next":"not-followed","cursors":{"after":"cursor"}}},
            {"data":[correct]},correct]):
            self.assertEqual(api.verify(),"123")
    def test_activation_gate(self):
        data=fresh_state()
        slot,h=test_slot_for(dt.datetime(2026,12,28,5,45,tzinfo=TZ))
        self.assertEqual((slot,h),("2026-12-28-06",6))
        self.assertFalse(test_confirmed(data))
        data["test_slot"]=slot
        data["slots"][slot]={"status":"publishing"}
        self.assertFalse(test_confirmed(data))
        data["slots"][slot].update(status="published",media_id="12")
        self.assertFalse(test_confirmed(data))
        data["slots"][slot].update(test_verified=True,permalink="https://www.instagram.com/p/abc/")
        self.assertTrue(test_confirmed(data))
    def test_publishing_quota(self):
        api=Meta("fake-secret")
        with patch.object(api,"call",return_value={"data":[{"quota_usage":4,"config":{"quota_total":100}}]}):
            api.verify_quota("123")
        for payload in ({"data":[]},{"data":[{"quota_usage":100,"config":{"quota_total":100}}]},
                        {"data":[{"quota_usage":4}]}):
            with patch.object(api,"call",return_value=payload):
                with self.assertRaises(RuntimeError): api.verify_quota("123")
    def test_verified_carousel_link(self):
        api=Meta("fake-secret")
        record={"id":"123","media_type":"CAROUSEL_ALBUM","permalink":"https://www.instagram.com/p/abc/"}
        with patch.object(api,"call",return_value=record):
            self.assertEqual(api.verified_permalink("123"),record["permalink"])
        for invalid in (dict(record,media_type="IMAGE"),dict(record,id="456"),dict(record,permalink="https://example.com/p/abc/")):
            with patch.object(api,"call",return_value=invalid):
                with self.assertRaises(RuntimeError): api.verified_permalink("123")
    def test_stale_stats(self):
        self.assertIsNotNone(stats_for(dt.date(2026,12,28)))
        self.assertIsNone(stats_for(dt.date(2027,1,10)))
    def test_empty_bank_fails_closed(self):
        with self.assertRaises(RuntimeError): choose([],fresh_state(),6,dt.date(2026,12,28))
    def test_easy_only_unanswered_challenge(self):
        base=Question("test","Sample stem",("First","Second","Third","Fourth"),"A",
                      "An explanation for testing only.","First tip","AIIMS NORCET 2026",
                      "NORCET 2026 · Recall-based","Test",("https://example.gov/test",),
                      "Chapters/Test/fixture.md","Easy")
        questions=[replace(base,id=str(i),stem=f"Question {i}",tip=f"Tip {i}") for i in range(3)]
        excluded=[replace(base,id="medium",stem="Medium",difficulty="Medium"),
                  replace(base,id="unknown",stem="Unknown",difficulty="Unclassified")]
        with patch("publisher.render",side_effect=[["q1","a1"],["q2","a2"]]) as pairs, \
             patch("publisher.theme.question",return_value="q3") as final:
            selected,slides=choose(excluded+questions,fresh_state(),6,dt.date(2026,12,28))
            self.assertEqual(selected,questions)
            self.assertEqual(slides,["q1","a1","q2","a2","q3"])
            self.assertEqual(pairs.call_count,2)
            final.assert_called_once_with(5,3,questions[2].label,questions[2].stem,
                                         questions[2].options,questions[2].subject,challenge=True)
            self.assertIn("answer to Q3",caption(selected,"2026-12-28-06"))
            self.assertNotIn("2/2",caption(selected,"2026-12-28-06"))
        with patch("publisher.render",return_value=["q","a"]):
            with self.assertRaises(RuntimeError): choose(questions[:2]+excluded,fresh_state(),6,dt.date(2026,12,28))

if __name__=="__main__": unittest.main()
