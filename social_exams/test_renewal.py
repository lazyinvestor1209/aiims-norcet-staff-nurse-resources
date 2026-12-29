"""No network or secret is required to exercise long-term selection and recovery."""
import datetime as dt
import io
import json
import unittest
from contextlib import redirect_stdout
from unittest.mock import Mock
from urllib.error import HTTPError
import publish
from ai import ExamsGemini, Diagnostic, prepare, CHECKS, PRIMARY, LITE, LITE_REVIEW
from bank import bank, choose, SLOTS, REVISION_COOLDOWN, original_id, history_dates, subject_for, QUESTION_COUNTS,BASE_ROTATION
from renewable import candidates, TOPIC_KEYS
from priority import eligible

class RenewalTests(unittest.TestCase):
    def setUp(self):
        self.day=dt.date(2026,12,29)

    def test_provider_status_is_safe_and_alternate_models_recover(self):
        marker="private-provider-body-or-key"
        client=ExamsGemini("synthetic-key")
        client.opener=Mock()
        client.opener.open.side_effect=HTTPError("https://example.invalid/"+marker,429,marker,{},None)
        with self.assertRaises(Diagnostic) as err: client.call(PRIMARY,"prompt",[],{})
        self.assertEqual(str(err.exception),"HTTP_QUOTA")
        self.assertNotIn(marker,str(err.exception))
        req=client.opener.open.call_args.args[0]
        self.assertNotIn("synthetic-key",req.full_url)
        self.assertEqual(json.loads(req.data)["generationConfig"]["thinkingConfig"],{"thinkingLevel":"low"})
        qs=choose(6,self.day,set())
        mock=Mock(); calls=[]
        def call(model,prompt,records,schema):
            calls.append(model)
            if len(calls)==1: raise Diagnostic("HTTP_MODEL_UNAVAILABLE")
            if "explanation" in schema["items"]["properties"]:
                return [{"index":r["index"],"stem":r["source_stem"],"explanation":r["source_explanation"]} for r in records]
            return [{"index":r["index"],"answer":r["source_answer"],**{k:True for k in CHECKS}} for r in records]
        mock.call.side_effect=call
        out=io.StringIO()
        with redirect_stdout(out):
            generated,_,mode,_,_=prepare(qs,"synthetic-key",True,lambda q:[],True,lambda _:mock)
        self.assertEqual(mode,"gemini");self.assertEqual(generated,qs)
        self.assertEqual(calls,[PRIMARY,LITE,LITE_REVIEW])
        self.assertIn("EXAMS_GEMINI_DRAFT_HTTP_MODEL_UNAVAILABLE",out.getvalue())
        self.assertNotIn("synthetic-key",out.getvalue())

    def test_quota_auth_and_unknown_errors_not_leaked(self):
        qs=choose(6,self.day,set())
        for exc,calls in [(Diagnostic("HTTP_PERMISSION",False),1),(Diagnostic("HTTP_QUOTA"),2)]:
            client=Mock();client.call.side_effect=exc
            out=io.StringIO()
            with redirect_stdout(out):
                self.assertEqual(prepare(qs,"synthetic",True,lambda q:[],client_factory=lambda _:client)[2],"reviewed_bank")
            self.assertEqual(client.call.call_count,calls)
        client=Mock();client.call.side_effect=Diagnostic("untrusted-secret-marker",False)
        out=io.StringIO()
        with redirect_stdout(out),self.assertRaises(RuntimeError):
            prepare(qs,"synthetic",True,lambda q:[],require=True,client_factory=lambda _:client)
        self.assertNotIn("untrusted-secret-marker",out.getvalue())
        self.assertIn("UNKNOWN_DIAGNOSTIC",out.getvalue())

    def test_new_variants_all_topics_render(self):
        for topic in TOPIC_KEYS:
            qs=candidates(topic,self.day,6)[:3]
            self.assertEqual(len(qs),3)
            self.assertEqual(len({q.id for q in qs}),3)
            self.assertTrue(all(eligible(q) and q.difficulty=="Easy" and len(set(q.options))==4 for q in qs))
            self.assertEqual(len(publish.renderer_for(14)(qs)),6)
            self.assertIs(publish.renderer_for(10),publish.renderer_for(20))
            self.assertEqual(len(publish.renderer_for(10)(qs[:1])),6)
            self.assertIs(publish.renderer_for(6),publish.renderer_for(18))
            self.assertIs(publish.renderer_for(18),publish.renderer_for(22))
            self.assertEqual(publish.renderer_for(6)(qs[:2]).seconds,51)

    def test_revision_labels_and_history_compatibility(self):
        from render import caption
        initial={q.id for q in bank()}
        hour=next(h for h in SLOTS if subject_for(h,self.day)=="General awareness")
        history={qid:self.day-dt.timedelta(days=REVISION_COOLDOWN) for qid in initial}
        qs=choose(hour,self.day,initial,history=history)
        self.assertTrue(all(q.revision_of and q.id not in initial and original_id(q.id)==q.revision_of for q in qs))
        self.assertIn("Spaced revision",caption(qs,hour,self.day))
        dates=history_dates({self.day.isoformat()+"-0600":{"questions":[q.id for q in qs]}})
        self.assertEqual(dates,{q.revision_of:self.day for q in qs})
        with self.assertRaises(RuntimeError):
            choose(hour,self.day,initial,history={qid:self.day for qid in initial})

    def test_five_years_without_provider_or_new_bank_files(self):
        # Model all six daily slots for 1,827 days, including leap day.
        # No API calls, rendering or publication: exercise inventory, not uptime.
        used=set();stems=set();seen={};revision=0;generated=0
        for offset in range(1827):
            day=self.day+dt.timedelta(days=offset)
            subjects=set();topics=set()
            for hour,kind in SLOTS.items():
                qs=choose(hour,day,used,stems,seen,day_topics=topics)
                self.assertEqual(len(qs),QUESTION_COUNTS[kind])
                self.assertEqual(len({q.topic for q in qs}),1)
                self.assertNotIn(qs[0].topic,topics);topics.add(qs[0].topic)
                if hour in BASE_ROTATION:
                    self.assertNotIn(qs[0].subject,subjects);subjects.add(qs[0].subject)
                for q in qs:
                    self.assertNotIn(q.id,used)
                    self.assertTrue(eligible(q) and q.difficulty=="Easy")
                    if q.revision_of:
                        self.assertGreaterEqual((day-seen[q.revision_of]).days,REVISION_COOLDOWN)
                        revision+=1
                    else:
                        self.assertNotIn(q.fingerprint,stems)
                    if q.id.startswith("renew-"):generated+=1
                    used.add(q.id);stems.add(q.fingerprint);seen[original_id(q.id)]=day
            self.assertEqual(len(subjects),4);self.assertEqual(len(topics),6)
        self.assertEqual(len(used),20097)
        self.assertGreater(generated,7000)
        self.assertGreater(revision,0)
        print(f"EXAMS_5_YEAR_SIMULATION_OK slots=10962 question_slots={len(used)} fresh_rule_variants={generated} spaced_revision_slots={revision}",flush=True)

if __name__=="__main__": unittest.main()
