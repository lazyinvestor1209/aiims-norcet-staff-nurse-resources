import datetime as dt
import os
import unittest
from unittest.mock import Mock, patch
from dataclasses import replace
from pathlib import Path

# Load shared dependencies exactly as production entrypoint does.
import publish as p
from bank import bank,choose,CRONS
from ai import prepare,CHECKS
from gemini_mcq import Unavailable, PRIMARY,LITE,LITE_REVIEW
from render import render, caption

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
        api=p.ExamsMeta("mock-token",user_id="202")
        api.call=Mock(return_value={"id":"202","username":"sarkaripe.exams"})
        self.assertEqual(api.verify(),"202")
        api.call.assert_called_once_with("202",{"fields":"id,username"})
        self.assertFalse(any(c.kwargs.get("post") or (len(c.args)>2 and c.args[2]) for c in api.call.call_args_list))
    def test_nursing_only_token_fails_closed(self):
        api=p.ExamsMeta("mock-token",user_id="202")
        api.call=Mock(return_value={"id":"202","username":"sarkaripe.nursing"})
        with self.assertRaises(RuntimeError): api.verify()
        api.call.assert_called_once_with("202",{"fields":"id,username"})
    def test_wrong_explicit_id_rejected(self):
        api=p.ExamsMeta("mock-token",user_id="101")
        for result in ({"id":"101","username":"sarkaripe.nursing"},
                       {"id":"202","username":"sarkaripe.exams"},
                       {"id":"101","username":None}):
            api.call=Mock(return_value=result)
            with self.assertRaises(RuntimeError): api.verify()
    def test_malformed_exams_id_fails_before_network_render_or_state(self):
        for bad in ("","not-id","0","123 ","１２３","1/2"):
            with patch.dict(os.environ,{"EXAMS_IG_USER_ID":bad,"EXAMS_META_TOKEN":"mock-token","IG_USER_ID":"101"},clear=True),patch("publisher.request.build_opener") as network,patch.object(p,"authorize",return_value=("2026-12-28-0630",6)),patch.object(p,"current_main") as checkout,patch.object(p,"State") as state,patch.object(p,"build") as render:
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
        with patch.dict(os.environ,{"EXAMS_IG_USER_ID":"202","IG_USER_ID":"101","EXAMS_META_TOKEN":"mock-token"},clear=True):
            exams=p.meta()
            self.assertEqual(exams.user_id,"202")
            nursing=Meta("mock-token",user_id="101")
            nursing.call=Mock(return_value={"id":"101","username":"sarkaripe.nursing"})
            exams.call=Mock(return_value={"id":"202","username":"sarkaripe.exams"})
            self.assertEqual(nursing.verify(),"101")
            self.assertEqual(exams.verify(),"202")
            nursing.call.assert_called_once_with("101",{"fields":"id,username"})
            exams.call.assert_called_once_with("202",{"fields":"id,username"})
    def test_readonly_account_verification_checks_identity_quota_no_media(self):
        import sys
        api=p.ExamsMeta("mock-token",user_id="202")
        api.call=Mock(side_effect=[{"id":"202","username":"sarkaripe.exams"},{"data":[{"quota_usage":1,"config":{"quota_total":100}}]}])
        with patch.object(sys,"argv",["publish.py","verify-account"]),patch.object(p,"main_context"),patch.object(p,"meta",return_value=api),patch.object(p,"State") as state,patch.object(p,"build") as render,patch.object(p,"TemporaryMedia") as media:
            p.main()
        self.assertEqual([c.args[0] for c in api.call.call_args_list],["202","202/content_publishing_limit"])
        self.assertFalse(any(c.kwargs.get("post") or (len(c.args)>2 and c.args[2]) for c in api.call.call_args_list))
        state.assert_not_called();render.assert_not_called();media.assert_not_called()
    def test_safe_fixed_diagnostic_categories_no_credential_echo(self):
        import io
        from contextlib import redirect_stdout
        marker="SYNTHETIC-SECRET-OR-ID-MARKER"
        api=p.ExamsMeta("mock-token",user_id="202")
        examples=[
            (RuntimeError("Instagram API HTTP 400; Meta code 200/5258005; check authorization and platform limits. "+marker),"EXAMS_DIRECT_ACCOUNT_PERMISSION_DENIED"),
            (RuntimeError("Untrusted error "+marker),"EXAMS_DIRECT_ACCOUNT_UNAVAILABLE"),
            ({"id":"202","username":marker},"EXAMS_ACCOUNT_IDENTITY_MISMATCH")]
        for failure,category in examples:
            api.call=Mock(side_effect=failure) if isinstance(failure,Exception) else Mock(return_value=failure)
            output=io.StringIO()
            with redirect_stdout(output),self.assertRaises(RuntimeError) as err:
                p.verify_account(api)
            self.assertIn(category,output.getvalue());self.assertNotIn(marker,output.getvalue()+str(err.exception))
        api.call=Mock(side_effect=[{"id":"202","username":"sarkaripe.exams"},RuntimeError(marker)])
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
        now=dt.datetime(2026,12,28,6,30,tzinfo=p.TZ)
        self.assertEqual(p.slot_for(now,"0 1 * * *"),("2026-12-28-0630",6))
        env={"GITHUB_REPOSITORY":p.REPOSITORY,"GITHUB_REPOSITORY_ID":p.REPOSITORY_ID,
            "GITHUB_REF":"refs/heads/main","GITHUB_EVENT_NAME":"schedule","GITHUB_RUN_ATTEMPT":"1","EXAMS_IG_CRON":"0 1 * * *"}
        with patch.dict(os.environ,env,clear=True):
            with self.assertRaises(RuntimeError): p.authorize(now)
            os.environ.update(EXAMS_IG_PUBLISH_ENABLED="true",EXAMS_IG_TOKEN_SOURCE="existing")
            self.assertEqual(p.authorize(now),("2026-12-28-0630",6))
            os.environ["GITHUB_RUN_ATTEMPT"]="2"
            with self.assertRaises(RuntimeError): p.authorize(now)
        with self.assertRaises(RuntimeError):p.slot_for(now-dt.timedelta(minutes=1),"0 1 * * *")
        self.assertEqual(len(CRONS),5)
    def test_ledger_independent_and_ambiguous_intent_blocks(self):
        self.assertNotEqual(p.STATE_BRANCH,"sarkaripe-social-publisher-state")
        self.assertTrue(p.MEDIA_PREFIX.startswith("refs/heads/sarkaripe-exams-"))
        data=p.fresh();p.validate_state(data)
        data["slots"]["test"]={"status":"publishing"}
        with self.assertRaises(RuntimeError):p.validate_state(data)
        data["slots"]["test"]={"status":"published","media_id":"202","permalink_verified":True,"permalink":"https://www.instagram.com/p/example/"}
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
        self.assertGreaterEqual(len(rows),400)
        self.assertEqual(len({q.id for q in rows}),len(rows))
        for q in rows:
            self.assertEqual(len(set(q.options)),4)
            self.assertIn(q.answer,"ABCD")
            self.assertIn(q.difficulty,("Easy","Medium"))
        used=set(q.id for q in self.questions)
        self.assertFalse(used.intersection(q.id for q in choose(6,DAY,used)))
        with self.assertRaises(RuntimeError):choose(6,DAY,{q.id for q in rows})
    def test_every_slot_has_readable_six_card_preview(self):
        for hour in (6,10,14,18,22):
            with self.subTest(hour=hour):
                questions=choose(hour,DAY,set()); images=render(questions)
                self.assertEqual(len(images),6)
                self.assertTrue(all(im.size==(1080,1350) for im in images))
                cap=caption(questions,hour)
                self.assertIn("@sarkaripe.exams",cap)
                self.assertNotIn("nursing",cap.lower())
                self.assertIn("not an official previous-year paper",cap)
                self.assertNotIn("CORRECT ANSWER",cap)
    def test_no_live_publish_on_account_auth_failure(self):
        state=Mock(data=p.fresh())
        fake=Mock();fake.verify.side_effect=RuntimeError("account mismatch")
        with patch.dict(os.environ,{"EXAMS_IG_USER_ID":"202"}),patch.object(p,"authorize",return_value=("2026-12-28-0630",6)),patch.object(p,"current_main"),patch.object(p,"State",return_value=state),patch.object(p,"meta",return_value=fake):
            with self.assertRaises(RuntimeError):p.live()
            fake.build.assert_not_called();fake.publish.assert_not_called()
            state.save.assert_not_called()
            state.close.assert_called_once()
    def test_live_duplicate_slot_no_meta(self):
        data=p.fresh();data["slots"]["2026-12-28-0630"]={"status":"published"}
        state=Mock(data=data)
        with patch.dict(os.environ,{"EXAMS_IG_USER_ID":"202"}),patch.object(p,"authorize",return_value=("2026-12-28-0630",6)),patch.object(p,"current_main"),patch.object(p,"State",return_value=state),patch.object(p,"meta") as met:
            p.live();met.assert_not_called()
    def test_live_rechecks_account_and_quota_before_reserve_and_intent(self):
        state=Mock(data=p.fresh())
        fake=Mock();fake.verify.return_value="202";fake.publish.return_value="303"
        fake.verified_permalink.return_value="https://www.instagram.com/p/example/"
        host=Mock();host.ref="refs/heads/sarkaripe-exams-social-media/2026-12-28-0630"
        host.commit="a"*40
        def rendering(*args,**kwargs):
            self.assertEqual(fake.verify.call_count,1)
            self.assertEqual(fake.verify_quota.call_count,1)
            state.save.assert_not_called()
            return self.questions,[],"caption","reviewed_bank"
        with patch.dict(os.environ,{"EXAMS_IG_USER_ID":"202"}),patch.object(p,"authorize",return_value=("2026-12-28-0630",6)),patch.object(p,"current_main"),patch.object(p,"State",return_value=state),patch.object(p,"meta",return_value=fake),patch.object(p,"build",side_effect=rendering),patch.object(p,"TemporaryMedia",return_value=host),patch.object(p,"validate_public_images"):
            p.live()
        self.assertEqual(fake.verify.call_count,3);self.assertEqual(fake.verify_quota.call_count,3)
        fake.publish.assert_called_once();host.remove_confirmed.assert_called_once()
        self.assertTrue(state.data["slots"]["2026-12-28-0630"]["permalink_verified"])
    def test_changed_account_before_reserve_fails_closed(self):
        state=Mock(data=p.fresh())
        fake=Mock();fake.verify.side_effect=["202","101"]
        with patch.dict(os.environ,{"EXAMS_IG_USER_ID":"202"}),patch.object(p,"authorize",return_value=("2026-12-28-0630",6)),patch.object(p,"current_main"),patch.object(p,"State",return_value=state),patch.object(p,"meta",return_value=fake),patch.object(p,"build",return_value=(self.questions,[],"caption","reviewed_bank")),patch.object(p,"TemporaryMedia") as host:
            with self.assertRaisesRegex(RuntimeError,"not verified"):p.live()
        state.save.assert_not_called();host.assert_not_called();fake.publish.assert_not_called()
    def test_lost_quota_before_intent_leaves_reserved_state_no_publish(self):
        state=Mock(data=p.fresh())
        fake=Mock();fake.verify.return_value="202";fake.verify_quota.side_effect=[None,None,RuntimeError("unavailable")]
        host=Mock();host.ref="refs/heads/sarkaripe-exams-social-media/2026-12-28-0630";host.commit="a"*40
        with patch.dict(os.environ,{"EXAMS_IG_USER_ID":"202"}),patch.object(p,"authorize",return_value=("2026-12-28-0630",6)),patch.object(p,"current_main"),patch.object(p,"State",return_value=state),patch.object(p,"meta",return_value=fake),patch.object(p,"build",return_value=(self.questions,[],"caption","reviewed_bank")),patch.object(p,"TemporaryMedia",return_value=host),patch.object(p,"validate_public_images"):
            with self.assertRaisesRegex(RuntimeError,"quota not verified"):p.live()
        self.assertEqual(state.data["slots"]["2026-12-28-0630"]["status"],"reserved")
        fake.publish.assert_not_called();host.remove_confirmed.assert_not_called()
    def test_scheduled_workflow_opt_in(self):
        wf=(p.ROOT/".github/workflows/sarkaripe-exams-instagram.yml").read_text()
        self.assertIn("vars.EXAMS_IG_PUBLISH_ENABLED == 'true'",wf)
        self.assertIn("verify-existing-token",wf)
        self.assertNotIn("issue_comment:",wf)
        self.assertNotIn("pull_request_target:",wf)
        self.assertNotIn("secrets.IG_ACCESS_TOKEN",wf) # exact selected secret through indexed access
        self.assertEqual(wf.count("secrets.EXAMS_GEMINI_API_KEY"),2)
        self.assertNotIn("secrets.GEMINI_API_KEY",wf)
if __name__=="__main__": unittest.main()
