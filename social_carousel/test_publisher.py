import unittest, datetime as dt
import os,sys
from dataclasses import replace
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from publisher import (TZ, CRONS, LEGACY_CRONS, SLOTS, LEGACY_SLOTS, slot_for, test_slot_for, test_confirmed, fresh_state,
                       Meta, stats_for, caption, choose, difficulty_plan, remember_questions,
                       near_duplicate, simple_words, existing_slot, prepare_legacy_slot as prepare_slot,
                       prepare_slot as active_education_slot,unresolved_publication,LEGACY_VERIFIED_CAROUSELS,
                       authorized_carousel,main)
from question_bank import extract, fingerprint, normalized_stem, Question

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
    def test_no_extra_bootstrap_or_manual_publication(self):
        with patch.object(sys,"argv",["publisher.py","--publish-test"]),patch("publisher.connected_meta") as meta:
            with self.assertRaisesRegex(RuntimeError,"new tests are disabled"): main()
            meta.assert_not_called()
        context={"GITHUB_REF":"refs/heads/main","GITHUB_RUN_ATTEMPT":"1","GITHUB_REPOSITORY":"lazyinvestor1209/aiims-norcet-staff-nurse-resources","GITHUB_REPOSITORY_ID":"1471139370","GITHUB_EVENT_NAME":"workflow_dispatch","IG_PUBLISH_ENABLED":"true"}
        with patch.dict(os.environ,context,clear=True):
            with self.assertRaises(RuntimeError):authorized_carousel(dt.datetime(2026,12,28,18,0,tzinfo=TZ))

    def test_one_time_manual_carousel_keeps_nominal_slots_isolated(self):
        context={"GITHUB_REF":"refs/heads/main","GITHUB_RUN_ATTEMPT":"1","GITHUB_REPOSITORY":"lazyinvestor1209/aiims-norcet-staff-nurse-resources","GITHUB_REPOSITORY_ID":"1471139370","GITHUB_EVENT_NAME":"issue_comment","IG_PUBLISH_ENABLED":"true"}
        now=dt.datetime(2026,12,29,8,0,tzinfo=TZ)
        key="manual-carousel-2026-12-29"
        with patch.dict(os.environ,context,clear=True),patch("publisher.manual_event",return_value=None),patch("publisher.event_mode",return_value=("manual_once","2026-12-29",13)):
            self.assertEqual(authorized_carousel(now),(key,13))
        with patch.dict(os.environ,context,clear=True),patch("publisher.manual_event",return_value=None),patch("publisher.event_mode",return_value=("probe","2026-12-29",13)):
            with self.assertRaises(RuntimeError): authorized_carousel(now)
        with patch.dict(os.environ,context,clear=True),patch("publisher.manual_event",return_value=None),patch("publisher.event_mode",return_value=("recover","2026-12-28",6)):
            self.assertEqual(authorized_carousel(now),("2026-12-28-06",6))
        data=fresh_state()
        data["slots"][key]={"status":"published","media_id":"123","permalink":"https://www.instagram.com/p/preview-only/","permalink_verified":True}
        self.assertEqual(existing_slot(data,key),key)
        self.assertIsNone(existing_slot(data,"2026-12-29-06"))
        self.assertIsNone(existing_slot(data,"reel-2026-12-29-07"))
        self.assertIsNone(existing_slot(data,"2026-12-29-13"))
        self.assertIsNone(existing_slot(data,"2026-12-29-18"))
        self.assertFalse(unresolved_publication(data))
        data["slots"][key]["status"]="publishing"
        self.assertTrue(unresolved_publication(data))

    def test_shared_permalink_guard_with_exact_legacy_pins(self):
        state=fresh_state()
        for key,(media,link) in LEGACY_VERIFIED_CAROUSELS.items():
            state["slots"][key]={"status":"published","media_id":media,"permalink":link}
        self.assertFalse(unresolved_publication(state))
        state["slots"]["2026-12-28-14"]["media_id"]="1"
        self.assertTrue(unresolved_publication(state))
        state["slots"]["2026-12-28-14"]["media_id"]=LEGACY_VERIFIED_CAROUSELS["2026-12-28-14"][0]
        state["slots"]["2026-12-28-18"]={"status":"published","media_id":"2","permalink":"https://www.instagram.com/p/new/"}
        self.assertTrue(unresolved_publication(state))
        state["slots"]["2026-12-28-18"]["permalink_verified"]=True
        self.assertFalse(unresolved_publication(state))
        state["slots"]["reel-2026-12-28-20"]={"status":"published","media_id":"3","permalink_verified":True,"permalink":"https://example.com/reel/new/"}
        self.assertTrue(unresolved_publication(state))
        state["slots"]["reel-2026-12-28-20"]["permalink"]="https://www.instagram.com/reel/new/"
        self.assertFalse(unresolved_publication(state))

    def test_slots(self):
        for day,crons in ((dt.date(2026,12,28),LEGACY_CRONS),(dt.date(2026,12,31),CRONS)):
            for cron,h in crons.items():
                t=dt.datetime.combine(day,dt.time(h,5),tzinfo=TZ)
                self.assertEqual(slot_for(t,cron),(f"{day.isoformat()}-{h:02d}",h))
        for cron,h in LEGACY_CRONS.items():
            if cron not in CRONS:
                with self.assertRaises(ValueError): slot_for(dt.datetime(2026,12,31,h,5,tzinfo=TZ),cron)
        with self.assertRaises(ValueError): slot_for(dt.datetime(2026,12,30,7,5,tzinfo=TZ),"30 1 * * *")
        with self.assertRaises(ValueError): slot_for(dt.datetime(2026,12,28,8,0,tzinfo=TZ),"30 0 * * *")
        with self.assertRaises(ValueError): slot_for(dt.datetime(2026,12,28,6,0,tzinfo=TZ),"unknown")
    def test_three_reel_epoch_single_carousel_and_aliases(self):
        from schedule_profile import THREE_REELS_CUTOVER
        day=THREE_REELS_CUTOVER; old=day-dt.timedelta(days=1)
        self.assertEqual(slot_for(dt.datetime.combine(day,dt.time(10,5),tzinfo=TZ),"30 4 * * *"),(f"{day.isoformat()}-10",10))
        for h,c in ((7,"30 1 * * *"),(13,"30 7 * * *")):
            self.assertEqual(slot_for(dt.datetime.combine(old,dt.time(h,5),tzinfo=TZ),c),(f"{old.isoformat()}-{h:02d}",h))
            with self.assertRaises(ValueError):slot_for(dt.datetime.combine(day,dt.time(h,5),tzinfo=TZ),c)
        data=fresh_state();data["slots"]["reel-"+day.isoformat()+"-10"]={"status":"published"}
        self.assertEqual(existing_slot(data,day.isoformat()+"-10"),"reel-"+day.isoformat()+"-10")
        self.assertIsNone(existing_slot(data,(day+dt.timedelta(days=1)).isoformat()+"-10"))
    def test_only_regular_crons(self):
        self.assertEqual(SLOTS,[7,13])
        for old in ('30 5 * * *','30 8 * * *','30 16 * * *'):
            with self.assertRaises(ValueError): slot_for(dt.datetime(2026,12,29,13,0,tzinfo=TZ),old)
        with self.assertRaises(ValueError): slot_for(dt.datetime(2026,12,29,6,46,tzinfo=TZ),'30 0 * * *')
        for h in (11,14,22):
            with self.assertRaises(ValueError): active_education_slot([],fresh_state(),h,dt.date(2026,12,29))
        with self.assertRaises(ValueError):
            slot_for(dt.datetime(2026,12,28,10,55,tzinfo=TZ),"25 5 28 12 *")
    def test_cross_kind_alias_is_exact_same_nominal_time_only(self):
        data=fresh_state()
        data["slots"]["2026-12-31-06"]={"status":"published"}
        self.assertEqual(existing_slot(data,"reel-2026-12-31-06"),"2026-12-31-06")
        self.assertIsNone(existing_slot(data,"reel-2026-12-30-06"))
        self.assertIsNone(existing_slot(data,"reel-2026-12-31-20"))
        self.assertIsNone(existing_slot(data,"reel-2026-12-31-manual-nursing-123"))
        data["slots"]["reel-2026-12-31-06"]={"status":"reserved"}
        with self.assertRaisesRegex(RuntimeError,"Multiple same-day"): existing_slot(data,"reel-2026-12-31-06")
        data["slots"]["reel-2026-12-31-07"]={"status":"publishing"}
        self.assertEqual(existing_slot(data,"2026-12-31-07"),"reel-2026-12-31-07")
    def test_transition_slot_alias(self):
        data=fresh_state()
        self.assertIsNone(existing_slot(data,"2026-12-28-11"))
        for status in ("published","reserved","publishing"):
            data["slots"]["2026-12-28-10"]={"status":status}
            self.assertEqual(existing_slot(data,"2026-12-28-11"),"2026-12-28-10")
            self.assertIsNone(existing_slot(data,"2026-12-29-11"))
            self.assertIsNone(existing_slot(data,"2026-12-28-14"))
        data["slots"]["2026-12-28-11"]={"status":"published"}
        self.assertEqual(existing_slot(data,"2026-12-28-11"),"2026-12-28-11")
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
            for label,value in (("🟡 Medium","Medium"),("🔴 Difficult","Difficult"),("Hard","Difficult")):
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
        import nursing_brand as nursing
        account_id=nursing.ACCOUNT_ID
        for name in (nursing.LEGACY_USERNAME,nursing.NEW_USERNAME):
            with patch.object(nursing,"_verified_username",None):
                api=Meta("fake-secret",user_id=account_id)
                self.assertEqual(api.base,"https://graph.facebook.com/v25.0/")
                correct={"username":name,"id":account_id}
                with patch.object(api,"call",return_value=correct) as call:
                    self.assertEqual(api.verify(),account_id)
                    self.assertEqual(nursing.handle(),"@"+name)
                    call.assert_called_once_with(account_id,{"fields":"id,username"})
                for wrong in ({"username":"wrong","id":account_id},
                              {"username":name,"id":"456"},
                              {"username":None,"id":account_id}):
                    with patch.object(api,"call",return_value=wrong) as call:
                        with self.assertRaisesRegex(RuntimeError,"Token is not for"):
                            api.verify()
                        call.assert_called_once_with(account_id,{"fields":"id,username"})
                other=nursing.NEW_USERNAME if name==nursing.LEGACY_USERNAME else nursing.LEGACY_USERNAME
                with patch.object(api,"call",return_value={"id":account_id,"username":other}):
                    with self.assertRaisesRegex(RuntimeError,"username changed mid-run"):
                        api.verify()
                self.assertEqual(nursing.handle(),"@"+name)
        with self.assertRaises(RuntimeError): Meta("","v23.0")
        with self.assertRaises(RuntimeError): Meta("fake-secret",user_id="not-an-id")
    def test_explicit_nursing_id_required_before_network_and_media(self):
        from publisher import connected_meta
        context={"GITHUB_REF":"refs/heads/main","GITHUB_EVENT_NAME":"workflow_dispatch",
                 "GITHUB_REPOSITORY":"lazyinvestor1209/aiims-norcet-staff-nurse-resources",
                 "IG_ACCESS_TOKEN":"synthetic-token"}
        for bad in ("","not-numeric","0","123 ","１２３","1/2","123","17841476010893269"):
            with patch.dict(os.environ,{**context,"IG_USER_ID":bad},clear=True),patch("publisher.request.build_opener") as network:
                with self.assertRaisesRegex(RuntimeError,"IG_USER_ID"):
                    connected_meta()
                with patch.object(sys,"argv",["publisher.py","--verify-account"]):
                    with self.assertRaisesRegex(RuntimeError,"IG_USER_ID"):
                        main()
                with patch.object(sys,"argv",["publisher.py"]),patch("publisher.authorized_carousel",return_value=("2026-12-29-06",6)),patch("publisher.load_bank",return_value=[]),patch("publisher.check_carousel_checkout") as checkout,patch("publisher.State") as state,patch("publisher.prepare_slot") as render:
                    with self.assertRaisesRegex(RuntimeError,"IG_USER_ID"):
                        main()
                    checkout.assert_not_called();state.assert_not_called();render.assert_not_called()
                network.assert_not_called()
        api=Meta("fake-secret")
        with patch.object(api,"call") as call:
            with self.assertRaisesRegex(RuntimeError,"IG_USER_ID"):api.verify()
            call.assert_not_called()
    def test_live_wrong_account_stops_before_carousel_render(self):
        from nursing_brand import ACCOUNT_ID
        api=Meta("fake-secret",user_id=ACCOUNT_ID)
        with patch.dict(os.environ,{"GITHUB_REPOSITORY":"lazyinvestor1209/aiims-norcet-staff-nurse-resources"}),patch.object(sys,"argv",["publisher.py"]),patch("publisher.authorized_carousel",return_value=("2026-12-29-06",6)),patch("publisher.load_bank",return_value=[]),patch("publisher.check_carousel_checkout"),patch("publisher.State") as state,patch("publisher.test_confirmed",return_value=True),patch("publisher.unresolved_publication",return_value=False),patch("publisher.existing_slot",return_value=None),patch("publisher.connected_meta",return_value=api),patch.object(api,"call",return_value={"id":ACCOUNT_ID,"username":"wrong"}) as call,patch("publisher.prepare_slot") as render,patch("publisher.TemporaryMedia") as media:
            with self.assertRaisesRegex(RuntimeError,"Token is not for"):
                main()
            call.assert_called_once_with(ACCOUNT_ID,{"fields":"id,username"})
            render.assert_not_called();media.assert_not_called()
            state.return_value.save.assert_not_called()
    def test_recheck_rejects_account_change_before_quota(self):
        from publisher import verify_nursing_account
        api=Meta("fake-secret",user_id="123")
        with patch.object(api,"verify",return_value="456"),patch.object(api,"verify_quota") as quota:
            with self.assertRaisesRegex(RuntimeError,"account changed"):
                verify_nursing_account(api,"123")
            quota.assert_not_called()
    def test_activation_gate(self):
        data=fresh_state()
        slot,h=test_slot_for(dt.datetime(2026,12,28,5,45,tzinfo=TZ))
        self.assertEqual((slot,h),("2026-12-28-06",6))
        self.assertEqual(test_slot_for(dt.datetime(2026,12,31,6,45,tzinfo=TZ)),("2026-12-31-07",7))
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
    def test_no_credential_or_response_values_in_meta_errors_and_permalink(self):
        import traceback
        from http.client import HTTPException
        marker="SYNTHETIC-CREDENTIAL-MARKER"
        with self.assertRaises(RuntimeError) as invalid:
            Meta(marker+"\n")
        self.assertNotIn(marker,str(invalid.exception))
        api=Meta(marker)
        for exc in (ValueError("bad header "+marker),HTTPException(marker),OSError(marker)):
            with patch.object(api.opener,"open",side_effect=exc):
                try: api.call("me")
                except RuntimeError as failure:
                    rendered="".join(traceback.format_exception(failure))
                    self.assertNotIn(marker,rendered)
                    self.assertIn("outcome uncertain",rendered)
                else: self.fail("Expected sanitized failure")
        result={"id":"123","media_type":"CAROUSEL_ALBUM",
                "permalink":"https://www.instagram.com/p/abc/?tracking="+marker+"#"+marker}
        with patch.object(api,"call",return_value=result):
            self.assertEqual(api.verified_permalink("123"),"https://www.instagram.com/p/abc/")
    def test_stale_stats(self):
        self.assertIsNotNone(stats_for(dt.date(2026,12,30)))
        self.assertIsNone(stats_for(dt.date(2026,12,29)))
        self.assertIsNotNone(stats_for(dt.date(2027,1,6)))
        self.assertIsNone(stats_for(dt.date(2027,1,10)))
    def test_empty_bank_fails_closed(self):
        with self.assertRaises(RuntimeError): choose([],fresh_state(),6,dt.date(2026,12,28))
    def test_two_day_ratio_and_easy_challenge(self):
        counts=Counter()
        for day in (dt.date(2026,12,28),dt.date(2026,12,29)):
            daily=Counter()
            for h in LEGACY_SLOTS:
                plan=difficulty_plan(day,h)
                if h==14:
                    self.assertEqual(plan,())
                else:
                    self.assertEqual(plan,("Easy","Medium","Easy"))
                    daily.update(plan)
            self.assertEqual(daily,{"Easy":8,"Medium":4})
            counts.update(daily)
        self.assertEqual(counts,{"Easy":16,"Medium":8})

    def test_concept_slot_bypasses_mcq_picker(self):
        day=dt.date(2026,12,28)
        state=fresh_state()
        with patch("publisher.choose") as quiz, patch("publisher.render_lesson",return_value=[1,2,3,4,5]), patch("publisher.theme.promo",return_value="promo"):
            chosen,images,cap,meta,evidence=prepare_slot([],state,14,day)
            quiz.assert_not_called()
            self.assertEqual(chosen,[])
            self.assertEqual(images,[1,2,3,4,5,"promo"])
            self.assertEqual(meta["content_mode"],"concept")
            self.assertEqual(meta["concept_id"],evidence["id"])
            self.assertEqual(meta["questions"],meta["stems"])
            self.assertIn(evidence["source"],cap)
            self.assertNotIn("Q3",cap)
            self.assertEqual(state,fresh_state())
        with self.assertRaises(ValueError): choose([],fresh_state(),14,day)

    def test_near_duplicate_history(self):
        a=normalized_stem("Which vitamin is required for normal blood clotting in adults?")
        b=normalized_stem("Which vitamin is required for normal blood clotting in adult patients?")
        self.assertTrue(near_duplicate(a,b))
        self.assertFalse(near_duplicate(a,normalized_stem("How should nurses check patient identification before giving medicine?")))
    def test_plain_english_preserves_clinical_facts(self):
        self.assertEqual(simple_words("Do not utilize 5 mL prior to assessment."),"Do not use 5 mL before assessment.")
        self.assertEqual(simple_words("Administer insulin only if prescribed."),"Administer insulin only if prescribed.")
    def test_mixed_unanswered_challenge(self):
        base=Question("test","Sample stem",("First","Second","Third","Fourth"),"A",
                      "An explanation for testing only.","First tip","AIIMS NORCET 2026",
                      "NORCET 2026 · Recall-based","Test",("https://example.gov/test",),
                      "Chapters/Test/fixture.md","Easy")
        day=dt.date(2026,12,28); plan=difficulty_plan(day,6)
        questions=[replace(base,id=str(i),stem=f"Question {i}",tip=f"Tip {i}",difficulty=d)
                   for i,d in enumerate(plan)]
        excluded=[replace(base,id="unknown",stem="Unknown",difficulty="Unclassified")]
        with patch("publisher.render",side_effect=[["q1","a1"],["q2","a2"]]) as pairs, \
             patch("publisher.theme.question",return_value="q3") as final, \
             patch("publisher.theme.promo",return_value="promo") as promo:
            selected,slides=choose(excluded+questions,fresh_state(),6,day)
            self.assertEqual(selected,questions)
            self.assertEqual(slides,["q1","a1","q2","a2","q3","promo"])
            promo.assert_called_once_with(6,stats_for(day))
            self.assertEqual(pairs.call_count,2)
            final.assert_called_once_with(5,3,questions[2].label,questions[2].stem,
                                         questions[2].options,questions[2].subject,challenge=True,difficulty="Easy")
            self.assertIn("answer to Q3",caption(selected,"2026-12-28-06"))
            self.assertNotIn("2/2",caption(selected,"2026-12-28-06"))
            self.assertNotIn("06:00 IST",caption(selected,"2026-12-28-06"))
            self.assertNotIn("2026-12-28",caption(selected,"2026-12-28-06"))
        with patch("publisher.render",return_value=["q","a"]):
            with self.assertRaises(RuntimeError): choose(questions[:2]+excluded,fresh_state(),6,day)
    def test_six_carousel_children_only(self):
        api=Meta("fake-secret")
        urls=[f"https://example.com/{i}.jpg" for i in range(1,7)]
        with patch.object(api,"call") as call:
            with self.assertRaises(RuntimeError): api.build("123",urls[:5],"caption")
            call.assert_not_called()
        with patch.object(api,"call",side_effect=[{"id":str(i)} for i in range(1,8)]) as call, \
             patch.object(api,"wait_ready") as ready:
            self.assertEqual(api.build("123",urls,"caption"),"7")
            self.assertEqual(call.call_count,7)
            self.assertEqual(ready.call_count,7)
            children=call.call_args_list[-1].args[1]["children"]
            self.assertEqual(children,"1,2,3,4,5,6")
        from publisher import theme, write_media
        for st in (stats_for(dt.date(2026,12,30)),None):
            self.assertEqual(theme.promo(6,st).size,(1080,1350))
        with TemporaryDirectory() as temp:
            with self.assertRaises(RuntimeError): write_media([],Path(temp))
    def test_legacy_ledger_blocks_near_duplicate(self):
        base=Question("old","Which vitamin is required for normal blood clotting in adults?",("A","B","C","D"),
                      "A","Explanation.","Tip","AIIMS NORCET 2026","NORCET 2026 · Recall-based",
                      "Test",("https://example.gov/test",),"Chapters/Test/fixture.md","Easy")
        changed=replace(base,id="new",stem="Which vitamin is required for normal blood clotting in adult patients?")
        ledger=fresh_state(); remember_questions(ledger,[base])
        self.assertIn(normalized_stem(base.stem),ledger["used_stem_texts"])
        # Old pre-upgrade ledger is hydrated from the existing bank as well.
        ledger.pop("used_stem_texts")
        day=dt.date(2026,12,28); h=next(h for h in LEGACY_SLOTS if difficulty_plan(day,h)[0]=="Easy")
        with patch("publisher.render") as render:
            with self.assertRaises(RuntimeError): choose([base,changed],ledger,h,day)
            render.assert_not_called()

if __name__=="__main__": unittest.main()
