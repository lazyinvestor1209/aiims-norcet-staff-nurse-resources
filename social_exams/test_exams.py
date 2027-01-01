import datetime as dt
import os
import unittest
from unittest.mock import Mock, patch
from dataclasses import replace
from pathlib import Path

# Load shared dependencies exactly as production entrypoint does.
import publish as p
from bank import bank,choose,CRONS,SLOTS,NEW_SLOTS,THREE_REEL_SLOTS,SCHEDULE_CUTOVER,THREE_REELS_CUTOVER,slots_for,format_for,subject_for
from priority import TOPICS,eligible
from reels import timed_plan,concept_plan,QUESTION_SECONDS,ANSWER_SECONDS,CHALLENGE_SECONDS,PROMO_SECONDS
from ai import prepare,CHECKS
from gemini_mcq import Unavailable, PRIMARY,LITE,LITE_REVIEW
from render import render, mcq_carousel, caption

DAY=dt.date(2026,12,28)

class FakeGemini:
    def __init__(self, failures=()):
        self.calls=[]
        self.failures=list(failures)
    def call(self,model,prompt,records,schema):
        self.calls.append(model)
        if self.failures:
            failure=self.failures.pop(0)
            if failure: raise failure
        if "explanation" in schema["items"]["properties"]:
            return [{"index":r["index"],"stem":r["source_stem"],"explanation":r["source_explanation"]} for r in records]
        return [{"index":r["index"],"answer":r["source_answer"],**{k:True for k in CHECKS}} for r in records]

class ExamsTests(unittest.TestCase):
    def setUp(self): self.questions=choose(6,DAY,set())
    def test_direct_account_checks_only_exams(self):
        api=p.ExamsMeta("mock-token",user_id="17841476010893269")
        api.call=Mock(return_value={"id":"17841476010893269","username":"sarkaripe.exams"})
        self.assertEqual(api.verify(),"17841476010893269")
        api.call.assert_called_once_with("17841476010893269",{"fields":"id,username"})
        self.assertFalse(any(c.kwargs.get("post") or (len(c.args)>2 and c.args[2]) for c in api.call.call_args_list))
    def test_nursing_only_token_fails_closed(self):
        api=p.ExamsMeta("mock-token",user_id="17841476010893269")
        api.call=Mock(return_value={"id":"17841476010893269","username":"sarkaripe.nursing"})
        with self.assertRaises(RuntimeError): api.verify()
        api.call.assert_called_once_with("17841476010893269",{"fields":"id,username"})
    def test_wrong_explicit_id_rejected(self):
        api=p.ExamsMeta("mock-token",user_id="101")
        for result in ({"id":"101","username":"sarkaripe.nursing"},
                       {"id":"17841476010893269","username":"sarkaripe.exams"},
                       {"id":"101","username":None}):
            api.call=Mock(return_value=result)
            with self.assertRaises(RuntimeError): api.verify()
    def test_malformed_exams_id_fails_before_network_render_or_state(self):
        for bad in ("","not-id","0","123 ","１２３","1/2","101"):
            with patch.dict(os.environ,{"EXAMS_IG_USER_ID":bad,"EXAMS_META_TOKEN":"mock-token","IG_USER_ID":"101"},clear=True),patch("publisher.request.build_opener") as network,patch.object(p,"authorize",return_value=("2026-12-28-0600",6)),patch.object(p,"current_main") as checkout,patch.object(p,"State") as state,patch.object(p,"build") as render:
                with self.assertRaisesRegex(RuntimeError,"EXAMS_IG_USER_ID"):
                    p.meta()
                with self.assertRaisesRegex(RuntimeError,"EXAMS_IG_USER_ID"):
                    p.live()
                network.assert_not_called();checkout.assert_not_called();state.assert_not_called();render.assert_not_called()
        api=p.ExamsMeta("mock-token")
        api.call=Mock()
        with self.assertRaisesRegex(RuntimeError,"EXAMS_IG_USER_ID"):api.verify()
        api.call.assert_not_called()
    def test_separate_nursing_meta_remains_isolated(self):
        from publisher import Meta
        with patch.dict(os.environ,{"EXAMS_IG_USER_ID":"17841476010893269","IG_USER_ID":"17841425951616122","EXAMS_META_TOKEN":"mock-token"},clear=True):
            exams=p.meta()
            self.assertEqual(exams.user_id,"17841476010893269")
            nursing=Meta("mock-token",user_id="17841425951616122")
            nursing.call=Mock(return_value={"id":"17841425951616122","username":"sarkaripe.nursing"})
            exams.call=Mock(return_value={"id":"17841476010893269","username":"sarkaripe.exams"})
            self.assertEqual(nursing.verify(),"17841425951616122")
            self.assertEqual(exams.verify(),"17841476010893269")
            nursing.call.assert_called_once_with("17841425951616122",{"fields":"id,username"})
            exams.call.assert_called_once_with("17841476010893269",{"fields":"id,username"})
    def test_readonly_account_verification_checks_identity_quota_no_media(self):
        import sys
        api=p.ExamsMeta("mock-token",user_id="17841476010893269")
        api.call=Mock(side_effect=[{"id":"17841476010893269","username":"sarkaripe.exams"},{"data":[{"quota_usage":1,"config":{"quota_total":100}}]}])
        with patch.object(sys,"argv",["publish.py","verify-account"]),patch.object(p,"main_context"),patch.object(p,"meta",return_value=api),patch.object(p,"State") as state,patch.object(p,"build") as render,patch.object(p,"TemporaryMedia") as media:
            p.main()
        self.assertEqual([c.args[0] for c in api.call.call_args_list],["17841476010893269","17841476010893269/content_publishing_limit"])
        self.assertFalse(any(c.kwargs.get("post") or (len(c.args)>2 and c.args[2]) for c in api.call.call_args_list))
        state.assert_not_called();render.assert_not_called();media.assert_not_called()
    def test_safe_fixed_diagnostic_categories_no_credential_echo(self):
        import io
        from contextlib import redirect_stdout
        marker="SYNTHETIC-SECRET-OR-ID-MARKER"
        api=p.ExamsMeta("mock-token",user_id="17841476010893269")
        examples=[
            (RuntimeError("Instagram API HTTP 400; Meta code 200/5258005; check authorization and platform limits. "+marker),"EXAMS_DIRECT_ACCOUNT_PERMISSION_DENIED"),
            (RuntimeError("Untrusted error "+marker),"EXAMS_DIRECT_ACCOUNT_UNAVAILABLE"),
            ({"id":"17841476010893269","username":marker},"EXAMS_ACCOUNT_IDENTITY_MISMATCH")]
        for failure,category in examples:
            api.call=Mock(side_effect=failure) if isinstance(failure,Exception) else Mock(return_value=failure)
            output=io.StringIO()
            with redirect_stdout(output),self.assertRaises(RuntimeError) as err:
                p.verify_account(api)
            self.assertIn(category,output.getvalue());self.assertNotIn(marker,output.getvalue()+str(err.exception))
        api.call=Mock(side_effect=[{"id":"17841476010893269","username":"sarkaripe.exams"},RuntimeError(marker)])
        output=io.StringIO()
        with redirect_stdout(output),self.assertRaises(RuntimeError) as err:p.verify_account(api)
        self.assertIn("EXAMS_QUOTA_UNKNOWN_OR_EXHAUSTED",output.getvalue())
        self.assertNotIn(marker,output.getvalue()+str(err.exception))
    def test_dedicated_exams_gemini_secret_has_no_shared_fallback(self):
        with patch.dict(os.environ,{"EXAMS_GEMINI_API_KEY":"dedicated-fixture","GEMINI_API_KEY":"shared-fixture"},clear=True),patch.object(p,"prepare",return_value=(self.questions,[],"reviewed_bank",None,None)) as prepare_call:
            p.build(6,DAY,set())
            self.assertEqual(prepare_call.call_args.args[1],"dedicated-fixture")
        with patch.dict(os.environ,{"GEMINI_API_KEY":"shared-fixture"},clear=True),patch.object(p,"prepare",return_value=(self.questions,[],"reviewed_bank",None,None)) as prepare_call:
            p.build(6,DAY,set())
            self.assertEqual(prepare_call.call_args.args[1],"")
    def test_schedule_and_disabled_guards(self):
        now=dt.datetime(2026,12,28,6,0,tzinfo=p.TZ)
        self.assertEqual(p.slot_for(now,"30 0 * * *"),("2026-12-28-0600",6))
        env={"GITHUB_REPOSITORY":p.REPOSITORY,"GITHUB_REPOSITORY_ID":p.REPOSITORY_ID,
            "GITHUB_REF":"refs/heads/main","GITHUB_EVENT_NAME":"schedule","GITHUB_RUN_ATTEMPT":"1","EXAMS_IG_CRON":"30 0 * * *"}
        with patch.dict(os.environ,env,clear=True):
            with self.assertRaises(RuntimeError): p.authorize(now)
            os.environ.update(EXAMS_IG_PUBLISH_ENABLED="true",EXAMS_IG_TOKEN_SOURCE="dedicated")
            self.assertEqual(p.authorize(now),("2026-12-28-0600",6))
            os.environ["GITHUB_RUN_ATTEMPT"]="2"
            with self.assertRaises(RuntimeError): p.authorize(now)
        with self.assertRaises(RuntimeError):p.slot_for(now-dt.timedelta(minutes=1),"30 0 * * *")
        self.assertEqual(set(CRONS.values()),set(NEW_SLOTS)|set(THREE_REEL_SLOTS)|{19})
        for hour in (20,22):
            cron=next(k for k,v in CRONS.items() if v==hour)
            with self.assertRaises(RuntimeError):p.slot_for(dt.datetime(2026,12,30,hour,tzinfo=p.TZ),cron)
            self.assertEqual(p.slot_for(dt.datetime(2026,12,31,hour,tzinfo=p.TZ),cron),(f"2026-12-31-{hour:02d}00",hour))
    def test_nominal_publisher_reels_hold_carousel_continues(self):
        env={"GITHUB_REPOSITORY":p.REPOSITORY,"GITHUB_REPOSITORY_ID":p.REPOSITORY_ID,
            "GITHUB_REF":"refs/heads/main","GITHUB_EVENT_NAME":"schedule","GITHUB_RUN_ATTEMPT":"1",
            "EXAMS_IG_PUBLISH_ENABLED":"true","EXAMS_IG_TOKEN_SOURCE":"dedicated"}
        for hour in (6,10,16,20):
            cron=next(k for k,v in CRONS.items() if v==hour)
            now=dt.datetime(2027,1,2,hour,5,tzinfo=p.TZ)
            with patch.dict(os.environ,{**env,"EXAMS_IG_CRON":cron},clear=True):
                if hour==10:
                    self.assertEqual(p.authorize(now),("2027-01-02-1000",10))
                else:
                    with self.assertRaisesRegex(ValueError,"EXAMS_NOMINAL_REEL_HELD"):
                        p.authorize(now)
    def test_verified_archived_oneoff_stays_compatible(self):
        from bank import history_dates
        data=p.fresh()
        data["slots"]["2027-01-01-manual-exams-approved-moon"]={"status":"published","kind":"concept_reel",
          "trigger":"owner_approved_prerendered","nominal_slot":False,"media_id":"123","permalink_verified":True,
          "permalink":"https://www.instagram.com/reel/TestExample/","voice":"Kore"}
        p.validate_state(data)
        self.assertEqual(history_dates(data["slots"]),{})
        self.assertNotIn("2027-01-02-1000",data["slots"])
    def test_latest_four_slots_and_old_cron_rejected(self):
        for cron,hour in CRONS.items():
            now=dt.datetime.combine(THREE_REELS_CUTOVER,dt.time(hour,5),tzinfo=p.TZ)
            if hour in THREE_REEL_SLOTS:
                self.assertEqual(p.slot_for(now,cron),(f"{THREE_REELS_CUTOVER.isoformat()}-{hour:02d}00",hour))
            else:
                with self.assertRaises(RuntimeError):p.slot_for(now,cron)
        self.assertEqual(format_for(20,THREE_REELS_CUTOVER),"concept_reel")
        self.assertEqual(format_for(20,SCHEDULE_CUTOVER),"mcq_reel")
    def test_delayed_native_cron_never_becomes_current_slot(self):
        import io
        from contextlib import redirect_stdout
        env={"GITHUB_REPOSITORY":p.REPOSITORY,"GITHUB_REPOSITORY_ID":p.REPOSITORY_ID,
            "GITHUB_REF":"refs/heads/main","GITHUB_EVENT_NAME":"schedule","GITHUB_RUN_ATTEMPT":"1",
            "EXAMS_IG_PUBLISH_ENABLED":"true","EXAMS_IG_TOKEN_SOURCE":"dedicated"}
        # Exact nominal cron/running-hour pairs from the December 31 incident.
        for cron,nominal,observed,minute in (("30 4 * * *",10,18,7),("30 8 * * *",14,22,10)):
            with self.subTest(cron=cron),patch.dict(os.environ,{**env,"EXAMS_IG_CRON":cron},clear=True):
                now=dt.datetime(2026,12,31,observed,minute,tzinfo=p.TZ)
                output=io.StringIO()
                with redirect_stdout(output),self.assertRaisesRegex(RuntimeError,"Outside the scheduled delivery window."):
                    p.authorize(now)
                self.assertIn(f"EXAMS_SCHEDULE_WINDOW_MISSED: nominal {nominal:02d}:00 IST event is late",output.getvalue())
                self.assertNotIn(f"nominal {observed:02d}:00",output.getvalue())
                start=dt.datetime(2026,12,31,nominal,tzinfo=p.TZ)
                self.assertEqual(p.authorize(start+dt.timedelta(minutes=90)),(f"2026-12-31-{nominal:02d}00",nominal))
                with redirect_stdout(io.StringIO()),self.assertRaises(RuntimeError):
                    p.authorize(start+dt.timedelta(minutes=90,seconds=1))
                # Live entry point must stop before even checking configured
                # identity, Git state, ledger, account, or media.
                with patch.object(p,"authorize",side_effect=lambda _:p.slot_for(now,cron)),patch.object(p,"configured_exams_user_id") as configured,patch.object(p,"current_main") as git,patch.object(p,"State") as state,patch.object(p,"meta") as meta:
                    with redirect_stdout(io.StringIO()),self.assertRaises(RuntimeError):
                        p.live()
                    for call in (configured,git,state,meta):call.assert_not_called()

    def test_schedule_diagnostics_do_not_echo_unrecognized_input(self):
        import io
        from contextlib import redirect_stdout
        now=dt.datetime(2026,12,31,6,tzinfo=p.TZ)
        output=io.StringIO()
        with redirect_stdout(output),self.assertRaises(RuntimeError):
            p.slot_for(now,"untrusted-test-input")
        self.assertIn("EXAMS_SCHEDULE_UNKNOWN_CRON",output.getvalue())
        self.assertNotIn("untrusted-test-input",output.getvalue())
        output=io.StringIO()
        with redirect_stdout(output),self.assertRaises(RuntimeError):
            p.slot_for(dt.datetime(2026,12,30,20,tzinfo=p.TZ),"30 14 * * *")
        self.assertIn("EXAMS_SCHEDULE_SLOT_NOT_APPROVED: nominal 20:00 IST",output.getvalue())

    def test_ledger_independent_and_ambiguous_intent_blocks(self):
        self.assertNotEqual(p.STATE_BRANCH,"sarkaripe-social-publisher-state")
        self.assertTrue(p.MEDIA_PREFIX.startswith("refs/heads/sarkaripe-exams-"))
        data=p.fresh();p.validate_state(data)
        data["slots"]["test"]={"status":"publishing"}
        with self.assertRaises(RuntimeError):p.validate_state(data)
        data["slots"]["test"]={"status":"published","media_id":"17841476010893269","permalink_verified":True,"permalink":"https://www.instagram.com/p/example/"}
        p.validate_state(data)
    def test_source_bound_ai_success(self):
        client=FakeGemini()
        generated,images,mode,_,_=prepare(self.questions,"mock",True,lambda q:["image"],client_factory=lambda key:client)
        self.assertEqual(mode,"gemini"); self.assertEqual(client.calls,[PRIMARY,LITE])
        self.assertEqual(generated,self.questions)
    def test_quota_tries_one_light_model_then_review(self):
        client=FakeGemini([Unavailable("quota",True)])
        generated,_,mode,_,_=prepare(self.questions,"mock",True,lambda q:[],client_factory=lambda key:client)
        self.assertEqual(mode,"gemini");self.assertEqual(client.calls,[PRIMARY,LITE,LITE_REVIEW])
        self.assertEqual(generated,self.questions)
    def test_quota_exhaustion_falls_back_exact_original(self):
        client=FakeGemini([Unavailable("quota",True),Unavailable("quota",True)])
        generated,_,mode,_,_=prepare(self.questions,"mock",True,lambda q:[],client_factory=lambda key:client)
        self.assertEqual((generated,mode),(self.questions,"reviewed_bank"))
        self.assertEqual(len(client.calls),2)
    def test_missing_secret_and_bad_ai_review_fallback(self):
        def missing(_): raise Unavailable("missing")
        self.assertEqual(prepare(self.questions,"",True,lambda q:[],client_factory=missing)[2],"reviewed_bank")
        client=FakeGemini()
        original=client.call
        def fail_review(model,prompt,records,schema):
            result=original(model,prompt,records,schema)
            if "answer" in schema["items"]["properties"]:result[0]["no_new_facts"]=False
            return result
        client.call=fail_review
        self.assertEqual(prepare(self.questions,"mock",True,lambda q:[],client_factory=lambda key:client)[0],self.questions)
    def test_invalid_layout_and_require_live_ai(self):
        calls=[]
        def fail_once(q):
            calls.append(q)
            if len(calls)==1: raise ValueError("overflow")
            return []
        self.assertEqual(prepare(self.questions,"mock",True,fail_once,client_factory=lambda key:FakeGemini())[2],"reviewed_bank")
        with self.assertRaises(RuntimeError):
            prepare(self.questions,"",False,lambda q:[],require=True)
    def test_bank_integrity_and_no_repeat(self):
        rows=bank()
        self.assertGreaterEqual(len(rows),1000)
        self.assertGreaterEqual(sum(eligible(q) for q in rows),1000)
        self.assertEqual(len({q.id for q in rows}),len(rows))
        for q in rows:
            self.assertEqual(len(set(q.options)),4)
            self.assertIn(q.answer,"ABCD")
            self.assertIn(q.difficulty,("Easy","Medium"))
        used=set(q.id for q in self.questions)
        self.assertFalse(used.intersection(q.id for q in choose(6,DAY,used)))
        # Exhaustion of the initial bank now triggers a checked numerical/grammar variant.
        all_ids={q.id for q in rows}
        renewable=choose(next(h for h in SLOTS if subject_for(h,DAY)=="Quantitative aptitude"),DAY,all_ids)
        self.assertTrue(all(q.id.startswith("renew-") for q in renewable))
        self.assertFalse(all_ids.intersection(q.id for q in renewable))
    def test_every_slot_has_readable_six_card_preview(self):
        for hour in (6,14):
            with self.subTest(hour=hour):
                questions=choose(hour,DAY,set()); images=render(questions)
                self.assertEqual(len(images),6)
                self.assertTrue(all(im.size==(1080,1350) for im in images))
                cap=caption(questions,hour,DAY)
                self.assertIn("@sarkaripe.exams",cap)
                self.assertIn("www.justmockai.com",cap)
                self.assertIn("#JustMockAI",cap)
                self.assertNotIn("sarkaripe.pages.dev",cap)
                self.assertNotIn("nursing",cap.lower())
                self.assertIn("not an official previous-year paper",cap)
                self.assertNotIn("CORRECT ANSWER",cap)
    def test_four_slots_and_topic_rotation(self):
        from collections import Counter
        used=set(); subjects=Counter()
        for offset in range(8):
            day=DAY-dt.timedelta(days=20+DAY.toordinal()%4)+dt.timedelta(days=offset)
            seen=set()
            for h,kind in SLOTS.items():
                qs=choose(h,day,used)
                self.assertEqual(len(qs),{"carousel":3,"concept_reel":1,"mcq_reel":2}[kind])
                self.assertEqual(len({q.topic for q in qs}),2 if kind=="mcq_reel" else 1)
                self.assertTrue(all(eligible(q) and q.difficulty in (("Easy","Medium") if kind=="mcq_reel" else ("Easy",)) for q in qs))
                if kind=="mcq_reel":self.assertNotEqual(qs[0].correct.casefold(),qs[1].correct.casefold())
                self.assertFalse(used.intersection(q.id for q in qs))
                self.assertNotIn(qs[0].subject,seen)
                seen.add(qs[0].subject);subjects[h,qs[0].subject]+=1
                used.update(q.id for q in qs)
            self.assertEqual(len(seen),4)
        self.assertEqual(set(subjects.values()),{2})
    def test_6_slide_sequence_challenge_unanswered(self):
        with patch("render.question",side_effect=lambda q,n,s:(q.id,n,s)),patch("render.answer",side_effect=lambda q,n,s,bonus=None:(q.id,n,s)),patch("render.promo",return_value="promo"):
            a,b,c=self.questions
            self.assertEqual(mcq_carousel(self.questions),[(a.id,1,1),(a.id,1,2),(b.id,2,3),(b.id,2,4),(c.id,3,5),"promo"])
    def test_reel_timelines_and_challenge(self):
        with patch("reels.question_frame",side_effect=lambda q,remaining=None,challenge=False:(q.id,remaining,challenge)),patch("reels.answer_frame",side_effect=lambda q,bonus=None:("answer",q.id)),patch("reels.promo_frame",return_value="promo"):
            qs=choose(18,DAY,set())
            plan=timed_plan(qs)
            self.assertEqual(plan.seconds,53)
            self.assertEqual(plan.durations,[1]*15+[15]+[1]*15+[8])
            self.assertEqual([r[1] for r in plan.frames[:15]],list(range(15,0,-1)))
            self.assertEqual(plan.frames[15],("answer",qs[0].id))
            self.assertEqual(plan.frames[16:31],[(qs[1].id,n,True) for n in range(15,0,-1)])
            self.assertEqual(plan.frames[-1],"promo")
            self.assertNotEqual(qs[0].topic,qs[1].topic)
            self.assertEqual(qs[0].subject,qs[1].subject)
            self.assertNotEqual(qs[0].fingerprint,qs[1].fingerprint)
            with self.assertRaises(ValueError):timed_plan([qs[0],qs[0]])
            from dataclasses import replace
            with self.assertRaises(ValueError):timed_plan([replace(qs[0],explanation=qs[1].correct),qs[1]])
        with patch("reels.concept_frame",return_value="concept"),patch("reels.promo_frame",return_value="promo"):
            plan=concept_plan(choose(10,DAY,set()))
            self.assertEqual(plan.durations,[11,12,17,12,4]);self.assertEqual(plan.seconds,56)
    def test_reel_render_fit_and_original_audio_metadata(self):
        for h in (10,18):
            qs=choose(h,DAY,set());plan=p.renderer_for(h,DAY)(qs)
            self.assertTrue(all(i.size==(1080,1920) for i in plan.frames))
        from reels import reel_caption
        qs=choose(18,DAY,set());caption=reel_caption(qs,"mcq_reel")
        self.assertNotIn(qs[1].stem,caption)
        self.assertIn("15 seconds",caption)
        self.assertIn("Save this for your next revision",caption)
        self.assertNotIn(qs[1].explanation,caption)
        self.assertNotIn(qs[1].tip,caption)
    def test_reel_container_requires_finished_and_exact_account(self):
        api=Mock();api.call.side_effect=[{"id":"111"},{"status_code":"FINISHED"}]
        u={"reel.mp4":"https://example/video","cover.jpg":"https://example/cover"}
        self.assertEqual(p.build_reel(api,"17841476010893269",u,"caption"),"111")
        self.assertEqual(api.call.call_args_list[0].args[1]["media_type"],"REELS")
        api.call=Mock(return_value={"id":"303","media_type":"VIDEO","permalink":"https://www.instagram.com/reel/abc/","owner":{"id":"17841476010893269"},"username":"sarkaripe.exams"})
        self.assertEqual(p.verified_reel_permalink(api,"17841476010893269","303"),"https://www.instagram.com/reel/abc/")
        api.call.return_value["username"]="sarkaripe.nursing"
        with self.assertRaises(RuntimeError):p.verified_reel_permalink(api,"17841476010893269","303")
        data=p.fresh()
        data["slots"]["test"]={"status":"published","media_id":"303","permalink_verified":True,"permalink":"https://www.instagram.com/reel/abc/","kind":"mcq_reel"};p.validate_state(data)
        data["slots"]["test"]["permalink"]="https://www.instagram.com/p/abc/"
        with self.assertRaises(RuntimeError):p.validate_state(data)
    def test_live_reel_reserves_and_verifies_before_publish(self):
        state=Mock(data=p.fresh());fake=Mock(verified_username=p.ACCOUNT);fake.verify.return_value="17841476010893269";fake.publish.return_value="303"
        host=Mock();host.ref="refs/heads/sarkaripe-exams-social-media/2026-12-28-1800";host.commit="a"*40
        qs=choose(18,DAY,set())
        def save(message):
            if message.startswith("Reserve Exams slot"):
                self.assertEqual(state.data["slots"]["2026-12-28-1800"]["status"],"reserved")
                self.assertEqual(state.data["slots"]["2026-12-28-1800"]["questions"],[q.id for q in qs])
                self.assertEqual(state.data["used_ids"],[q.id for q in qs])
                self.assertEqual(state.data["used_stems"],[q.fingerprint for q in qs])
                fake.publish.assert_not_called()
        state.save.side_effect=save
        with patch("bank.THREE_REELS_CUTOVER",dt.date(2099,1,1)),patch.dict(os.environ,{"EXAMS_IG_USER_ID":"17841476010893269"}),patch.object(p,"authorize",return_value=("2026-12-28-1800",18)),patch.object(p,"current_main"),patch.object(p,"State",return_value=state),patch.object(p,"meta",return_value=fake),patch.object(p,"build",return_value=(qs,"plan","caption","gemini")),patch.object(p,"encode",return_value={"reel.mp4":"digest","cover.jpg":"digest"}),patch.object(p,"TemporaryReelMedia",return_value=host),patch.object(p,"validate_public_reel"),patch.object(p,"build_reel",return_value="111"),patch.object(p,"verified_reel_permalink",return_value="https://www.instagram.com/reel/abc/"):
            p.live()
        self.assertEqual(fake.verify.call_count,3);self.assertEqual(fake.verify_quota.call_count,3)
        fake.publish.assert_called_once_with("17841476010893269","111")
        self.assertEqual(state.data["slots"]["2026-12-28-1800"]["kind"],"mcq_reel")
        self.assertEqual(state.data["slots"]["2026-12-28-1800"]["questions"],[q.id for q in qs])
        self.assertEqual(state.data["used_ids"],[q.id for q in qs])
        self.assertEqual(state.data["used_stems"],[q.fingerprint for q in qs])
        self.assertTrue(state.data["slots"]["2026-12-28-1800"]["permalink_verified"])
    def test_no_live_publish_on_account_auth_failure(self):
        state=Mock(data=p.fresh())
        fake=Mock(verified_username=p.ACCOUNT);fake.verify.side_effect=RuntimeError("account mismatch")
        with patch.dict(os.environ,{"EXAMS_IG_USER_ID":"17841476010893269"}),patch.object(p,"authorize",return_value=("2026-12-28-0600",6)),patch.object(p,"current_main"),patch.object(p,"State",return_value=state),patch.object(p,"meta",return_value=fake):
            with self.assertRaises(RuntimeError):p.live()
            fake.build.assert_not_called();fake.publish.assert_not_called()
            state.save.assert_not_called()
            state.close.assert_called_once()
    def test_live_duplicate_slot_no_meta(self):
        data=p.fresh();data["slots"]["2026-12-28-0600"]={"status":"published"}
        state=Mock(data=data)
        with patch.dict(os.environ,{"EXAMS_IG_USER_ID":"17841476010893269"}),patch.object(p,"authorize",return_value=("2026-12-28-0600",6)),patch.object(p,"current_main"),patch.object(p,"State",return_value=state),patch.object(p,"meta") as met:
            p.live();met.assert_not_called()
    def test_live_rechecks_account_and_quota_before_reserve_and_intent(self):
        state=Mock(data=p.fresh())
        fake=Mock(verified_username=p.ACCOUNT);fake.verify.return_value="17841476010893269";fake.publish.return_value="303"
        fake.verified_permalink.return_value="https://www.instagram.com/p/example/"
        host=Mock();host.ref="refs/heads/sarkaripe-exams-social-media/2026-12-28-0600"
        host.commit="a"*40
        def rendering(*args,**kwargs):
            self.assertEqual(fake.verify.call_count,1)
            self.assertEqual(fake.verify_quota.call_count,1)
            state.save.assert_not_called()
            return self.questions,[],"caption","reviewed_bank"
        with patch.dict(os.environ,{"EXAMS_IG_USER_ID":"17841476010893269"}),patch.object(p,"authorize",return_value=("2026-12-28-0600",6)),patch.object(p,"current_main"),patch.object(p,"State",return_value=state),patch.object(p,"meta",return_value=fake),patch.object(p,"build",side_effect=rendering),patch.object(p,"TemporaryMedia",return_value=host),patch.object(p,"validate_public_images"):
            p.live()
        self.assertEqual(fake.verify.call_count,3);self.assertEqual(fake.verify_quota.call_count,3)
        fake.publish.assert_called_once();host.remove_confirmed.assert_called_once()
        self.assertTrue(state.data["slots"]["2026-12-28-0600"]["permalink_verified"])
    def test_changed_account_before_reserve_fails_closed(self):
        state=Mock(data=p.fresh())
        fake=Mock(verified_username=p.ACCOUNT);fake.verify.side_effect=["17841476010893269","101"]
        with patch.dict(os.environ,{"EXAMS_IG_USER_ID":"17841476010893269"}),patch.object(p,"authorize",return_value=("2026-12-28-0600",6)),patch.object(p,"current_main"),patch.object(p,"State",return_value=state),patch.object(p,"meta",return_value=fake),patch.object(p,"build",return_value=(self.questions,[],"caption","reviewed_bank")),patch.object(p,"TemporaryMedia") as host:
            with self.assertRaisesRegex(RuntimeError,"not verified"):p.live()
        state.save.assert_not_called();host.assert_not_called();fake.publish.assert_not_called()
    def test_lost_quota_before_intent_leaves_reserved_state_no_publish(self):
        state=Mock(data=p.fresh())
        fake=Mock(verified_username=p.ACCOUNT);fake.verify.return_value="17841476010893269";fake.verify_quota.side_effect=[None,None,RuntimeError("unavailable")]
        host=Mock();host.ref="refs/heads/sarkaripe-exams-social-media/2026-12-28-0600";host.commit="a"*40
        with patch.dict(os.environ,{"EXAMS_IG_USER_ID":"17841476010893269"}),patch.object(p,"authorize",return_value=("2026-12-28-0600",6)),patch.object(p,"current_main"),patch.object(p,"State",return_value=state),patch.object(p,"meta",return_value=fake),patch.object(p,"build",return_value=(self.questions,[],"caption","reviewed_bank")),patch.object(p,"TemporaryMedia",return_value=host),patch.object(p,"validate_public_images"):
            with self.assertRaisesRegex(RuntimeError,"quota not verified"):p.live()
        self.assertEqual(state.data["slots"]["2026-12-28-0600"]["status"],"reserved")
        fake.publish.assert_not_called();host.remove_confirmed.assert_not_called()
    def test_scheduled_workflow_opt_in(self):
        wf=(p.ROOT/".github/workflows/sarkaripe-exams-instagram.yml").read_text()
        self.assertIn("vars.EXAMS_IG_PUBLISH_ENABLED == 'true'",wf)
        self.assertIn("verify-dedicated-token",wf)
        self.assertNotIn("verify-existing-token",wf)
        self.assertEqual(wf.count("secrets.EXAMS_IG_ACCESS_TOKEN"),2)
        self.assertNotIn("secrets[",wf)
        self.assertIn("issue_comment:",wf)
        self.assertIn("github.event.issue.number == 886",wf)
        self.assertIn("needs.owner-gate.result == 'success'",wf)
        self.assertIn("needs: [owner-gate]",wf)
        self.assertNotIn("pull_request_target:",wf)
        self.assertNotIn("secrets.IG_ACCESS_TOKEN",wf) # exact selected secret through indexed access
        self.assertEqual(wf.count("secrets.EXAMS_GEMINI_API_KEY"),2)
        self.assertNotIn("secrets.GEMINI_API_KEY",wf)
class HeldProgramTests(unittest.TestCase):
    def test_prospective_program_native_nominal_route(self):
        from bank import program
        day=dt.date(2027,1,5)
        self.assertIsNone(program.CUTOVER)
        self.assertEqual(slots_for(day)[20],"concept_reel")
        with patch.object(program,"CUTOVER",day):
            self.assertEqual(slots_for(day),{6:"mcq_reel",10:"carousel",16:"concept_reel",19:"mcq_reel"})
            self.assertEqual(format_for(16,day),"concept_reel")
            self.assertEqual(p.slot_for(dt.datetime.combine(day,dt.time(19,5),tzinfo=p.TZ),"30 13 * * *"),("2027-01-05-1900",19))
            with self.assertRaises(RuntimeError):
                p.slot_for(dt.datetime.combine(day,dt.time(20,5),tzinfo=p.TZ),"30 14 * * *")
            self.assertEqual(slots_for(day-dt.timedelta(days=1))[20],"concept_reel")
            with self.assertRaisesRegex(RuntimeError,"requires approved narration"):
                program.require_program_reel(day,19,narrated=False)

if __name__=="__main__": unittest.main()
