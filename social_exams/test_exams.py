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
from priority import eligible, TOPICS
from collections import Counter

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
    def test_account_discovery_matches_only_exams(self):
        api=p.ExamsMeta("mock-token")
        api.call=Mock(side_effect=[{"data":[{"id":"101","username":"sarkaripe.nursing"},{"id":"202","username":"sarkaripe.exams"}]},{"id":"202","username":"sarkaripe.exams"}])
        self.assertEqual(api.verify(),"202")
        self.assertEqual(api.call.call_args.args[0],"202")
        self.assertFalse(any(c.kwargs.get("post") or (len(c.args)>2 and c.args[2]) for c in api.call.call_args_list))
    def test_nursing_only_token_fails_closed(self):
        api=p.ExamsMeta("mock-token")
        api.call=Mock(return_value={"data":[{"id":"101","username":"sarkaripe.nursing"}]})
        with self.assertRaises(RuntimeError): api.verify()
        self.assertEqual(api.call.call_count,1)
    def test_wrong_explicit_id_rejected(self):
        api=p.ExamsMeta("mock-token",user_id="101")
        api.call=Mock(return_value={"id":"101","username":"sarkaripe.nursing"})
        with self.assertRaises(RuntimeError): api.verify()
    def test_schedule_and_disabled_guards(self):
        now=dt.datetime(2026,12,28,6,30,tzinfo=p.TZ)
        self.assertEqual(p.slot_for(now,"0 1 * * *"),("2026-12-28-0630",6))
        env={"GITHUB_REPOSITORY":p.REPOSITORY,"GITHUB_REPOSITORY_ID":p.REPOSITORY_ID,
            "GITHUB_REF":"refs/heads/main","GITHUB_EVENT_NAME":"schedule","GITHUB_RUN_ATTEMPT":"1","EXAMS_IG_CRON":"0 1 * * *"}
        with patch.dict(os.environ,env,clear=True):
            with self.assertRaises(RuntimeError): p.authorize(now)
            os.environ.update(EXAMS_IG_PUBLISH_ENABLED="true")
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
        self.assertGreaterEqual(len(rows),1000)
        pool=[q for q in rows if eligible(q)]
        self.assertGreaterEqual(len(pool),1000)
        self.assertEqual({q.topic for q in pool},set(TOPICS))
        self.assertEqual(len({q.id for q in rows}),len(rows))
        for q in rows:
            self.assertEqual(len(set(q.options)),4)
            self.assertIn(q.answer,"ABCD")
            self.assertIn(q.difficulty,("Easy","Medium"))
        used=set(q.id for q in self.questions)
        self.assertFalse(used.intersection(q.id for q in choose(6,DAY,used)))
        with self.assertRaises(RuntimeError):choose(6,DAY,{q.id for q in rows})
    def test_priority_rotation_and_card_order(self):
        used=set()
        mix=Counter()
        for offset in range(4):
            day=DAY+dt.timedelta(days=offset)
            for hour in (6,10,14,18,22):
                qs=choose(hour,day,used)
                self.assertTrue(all(eligible(q) for q in qs))
                self.assertEqual(len({q.topic for q in qs}),3)
                self.assertGreaterEqual(sum(q.difficulty=="Easy" for q in qs),2)
                used.update(q.id for q in qs)
                if hour==22: mix.update(q.subject for q in qs)
        self.assertEqual(set(mix.values()),{3})
        with patch("render.question",side_effect=lambda q,n,s: (q.id,n,s)),patch("render.answer",side_effect=lambda q,n,s: (q.id,n,s)),patch("render.promo",return_value="promo"):
            a,b,c=self.questions
            self.assertEqual(render(self.questions),[(a.id,1,1),(a.id,1,2),(b.id,2,3),(b.id,2,4),(c.id,3,5),"promo"])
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
        with patch.object(p,"authorize",return_value=("2026-12-28-0630",6)),patch.object(p,"current_main"),patch.object(p,"State",return_value=state),patch.object(p,"meta",return_value=fake):
            with self.assertRaises(RuntimeError):p.live()
            fake.build.assert_not_called();fake.publish.assert_not_called()
            state.save.assert_not_called()
            state.close.assert_called_once()
    def test_live_duplicate_slot_no_meta(self):
        data=p.fresh();data["slots"]["2026-12-28-0630"]={"status":"published"}
        state=Mock(data=data)
        with patch.object(p,"authorize",return_value=("2026-12-28-0630",6)),patch.object(p,"current_main"),patch.object(p,"State",return_value=state),patch.object(p,"meta") as met:
            p.live();met.assert_not_called()
    def test_scheduled_workflow_opt_in(self):
        wf=(p.ROOT/".github/workflows/sarkaripe-exams-instagram.yml").read_text()
        self.assertIn("vars.EXAMS_IG_PUBLISH_ENABLED == 'true'",wf)
        self.assertIn("verify-dedicated-token",wf)
        self.assertEqual(wf.count("secrets.EXAMS_IG_ACCESS_TOKEN"),2)
        self.assertNotIn("verify-existing-token",wf)
        self.assertNotIn("EXAMS_IG_TOKEN_SOURCE",wf)
        self.assertNotIn("secrets[",wf)
        self.assertNotIn("issue_comment:",wf)
        self.assertNotIn("pull_request_target:",wf)
        self.assertNotIn("secrets.IG_ACCESS_TOKEN",wf)
if __name__=="__main__": unittest.main()
