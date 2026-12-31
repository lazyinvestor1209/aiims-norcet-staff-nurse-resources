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
from bank import bank, choose, SLOTS, slots_for, format_for, REVISION_COOLDOWN, original_id, history_dates, subject_for, indexed_bank, choose_quiz_pair, quiz_pair_distinct, SUBJECTS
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
        from carousel_lessons import safe_carousel_group
        from render import formula_mode
        for topic in TOPIC_KEYS:
            pool=candidates(topic,self.day,6)
            qs=pool[:3]
            if not formula_mode(qs):qs=safe_carousel_group(pool)
            self.assertIsNotNone(qs)
            self.assertEqual(len(qs),3)
            self.assertEqual(len({q.id for q in qs}),3)
            self.assertTrue(all(eligible(q) and q.difficulty=="Easy" and len(set(q.options))==4 for q in qs))
            self.assertEqual(len(publish.renderer_for(6,self.day)(qs)),6)
            self.assertEqual(publish.renderer_for(10,self.day)(qs[:1]).seconds,56)
            other=next(q for q in indexed_bank().values() if quiz_pair_distinct(qs[0],q))
            self.assertEqual(publish.renderer_for(18,self.day)([qs[0],other]).seconds,53)

    def test_quiz_pair_fresh_preference_and_difficulty(self):
        used=set();stems=set();medium=0
        for offset in range(60):
            day=self.day+dt.timedelta(days=offset)
            hour=16 if 16 in slots_for(day) else 18
            qs=choose(hour,day,used,stems)
            self.assertEqual(qs,choose(hour,day,used,stems))
            self.assertNotEqual(qs[0].topic,qs[1].topic)
            self.assertEqual(qs[0].subject,qs[1].subject)
            self.assertTrue(quiz_pair_distinct(qs[0],qs[1]))
            self.assertFalse(any(q.revision_of for q in qs))
            self.assertTrue(all(q.id not in used and q.fingerprint not in stems for q in qs))
            medium+=sum(q.difficulty=="Medium" for q in qs)
            used.update(q.id for q in qs);stems.update(q.fingerprint for q in qs)
        self.assertGreater(medium,0)
        self.assertLess(medium,20)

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
        # Model two original four-slot days, two historical six-slot days, and the current four-slot plan (1,827 days).
        # No API calls, rendering or publication: exercise inventory, not uptime.
        used=set();stems=set();seen={};revision=0;generated=0;question_slots=0;slot_count=0
        for offset in range(1827):
            day=self.day+dt.timedelta(days=offset)
            subjects=set()
            for hour,kind in slots_for(day).items():
                fmt=format_for(hour,day)
                qs=choose(hour,day,used,stems,seen)
                expected=2 if fmt=="concept_carousel" else {"carousel":3,"concept_reel":1,"mcq_reel":2}[kind]
                self.assertEqual(len(qs),expected);question_slots+=expected;slot_count+=1
                self.assertEqual(len({q.topic for q in qs}),2 if kind=="mcq_reel" else 1)
                self.assertEqual(len({q.subject for q in qs}),1)
                subjects.add(qs[0].subject)
                for q in qs:
                    self.assertNotIn(q.id,used)
                    self.assertTrue(eligible(q) and q.difficulty in (("Easy","Medium") if kind=="mcq_reel" else ("Easy",)))
                    if q.revision_of:
                        self.assertGreaterEqual((day-seen[q.revision_of]).days,REVISION_COOLDOWN)
                        revision+=1
                    else:
                        self.assertNotIn(q.fingerprint,stems)
                    if q.id.startswith("renew-"):generated+=1
                    used.add(q.id);stems.add(q.fingerprint);seen[original_id(q.id)]=day
            self.assertEqual(subjects,set(SUBJECTS))
        self.assertEqual(len(used),question_slots)
        self.assertEqual(slot_count,4*2+6*2+4*1823)
        # Retain the historical >7,000/21,918 fresh-variant share, scaled by actual question slots, not by post count.
        self.assertGreater(generated*21918,7000*question_slots)
        self.assertGreater(revision,0)
        print(f"EXAMS_5_YEAR_SIMULATION_OK slots={slot_count} question_slots={len(used)} fresh_rule_variants={generated} spaced_revision_slots={revision}",flush=True)

if __name__=="__main__": unittest.main()
