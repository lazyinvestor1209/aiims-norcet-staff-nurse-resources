"""Offline regression tests. No API calls or secret access."""
import datetime as dt
import json
import unittest
from dataclasses import replace
from unittest.mock import Mock, patch
from urllib.error import HTTPError
from gemini_mcq import (Gemini, Rejected, Unavailable, generate_batch, PRIMARY,
                        LITE, LITE_REVIEW, CHECKS, GEN_SCHEMA)
from question_bank import Question, fingerprint, normalized_stem
from publisher import (choose_with_gemini, fresh_state, remember_questions,
                       immediate_slot_for, difficulty_plan, TZ)


def anchors():
    return [Question(str(i), f"Which sample object is used for fixture {i}?",
                     ("Alpha","Beta","Gamma","Delta"), "A",
                     "The first item is the designated fixture answer.",
                     f"Fixture hint {i}", "Mock exam", "Mock exam", "Test",
                     ("https://example.gov/test",), "Chapters/Test/fixture.md", d)
            for i,d in enumerate(difficulty_plan(dt.date(2026,12,28),6),1)]


def drafts():
    stems=["What is the example item identified by this exercise?",
           "Which choice belongs to the sample practice activity?",
           "What object does the demonstration select?"]
    return [{"index":i,"stem":s,"explanation":"The example selects the first item as its answer."}
            for i,s in enumerate(stems,1)]


def reviews():
    return [{"index":i,"answer":"A",**{k:True for k in CHECKS}} for i in range(1,4)]


class GeminiTests(unittest.TestCase):
    def draft(self,client,duplicate=lambda s:False):
        return generate_batch(client,anchors(),lambda q,s:[],duplicate)

    def test_reviews_complete_batch_and_preserves_source_key(self):
        client=Mock()
        client.call.side_effect=[drafts(),reviews()]
        generated,model,reviewer=self.draft(client)
        self.assertEqual((model,reviewer),(PRIMARY,LITE))
        self.assertEqual(client.call.call_count,2)
        for new,old in zip(generated,anchors()):
            self.assertNotEqual(new.stem,old.stem)
            self.assertEqual((new.id,new.options,new.letter,new.evidence,new.path,new.difficulty),
                             (old.id,old.options,old.letter,old.evidence,old.path,old.difficulty))
            self.assertEqual(new.label,"NORCET-style practice")
        ledger=fresh_state()
        remember_questions(ledger,generated,anchors())
        for q in anchors()+generated:
            self.assertIn(q.stem_hash,ledger["used_stems"])
            self.assertIn(normalized_stem(q.stem),ledger["used_stem_texts"])

    def test_transient_primary_failure_bounded_lite_fallback(self):
        client=Mock()
        client.call.side_effect=[Unavailable("quota",True), drafts(),reviews()]
        _,model,reviewer=self.draft(client)
        self.assertEqual((model,reviewer),(LITE,LITE_REVIEW))
        self.assertEqual([c.args[0] for c in client.call.call_args_list],[PRIMARY,LITE,LITE_REVIEW])

    def test_auth_failure_no_retry(self):
        client=Mock()
        client.call.side_effect=Unavailable("permission")
        with self.assertRaises(Rejected): self.draft(client)
        self.assertEqual(client.call.call_count,1)

    def test_every_invalid_batch_rejected(self):
        cases=[drafts()[:2],
               [dict(drafts()[0],index=2),*drafts()[1:]],
               [dict(drafts()[0],stem=anchors()[0].stem),*drafts()[1:]],
               [dict(drafts()[0],stem="Which item is found in 999 cases?"),*drafts()[1:]],
               [dict(drafts()[0],stem="Which option Alpha is correct here?"),*drafts()[1:]],
               [dict(drafts()[0],stem="Which source <script> is used here?"),*drafts()[1:]],
               [dict(drafts()[0],explanation="The example needs 100 additional units."),*drafts()[1:]]]
        for payload in cases:
            client=Mock()
            client.call.return_value=payload
            with self.subTest(payload=payload),self.assertRaises(Rejected): self.draft(client)
            self.assertEqual(client.call.call_count,1)
        for payload in ([dict(reviews()[0],answer="B"),*reviews()[1:]],
                        [dict(reviews()[0],supported=False),*reviews()[1:]],
                        [dict(reviews()[0],supported="true"),*reviews()[1:]]):
            client=Mock()
            client.call.side_effect=[drafts(),payload]
            with self.assertRaises(Rejected): self.draft(client)

    def test_duplicate_rejected_before_review(self):
        client=Mock()
        client.call.return_value=drafts()
        with self.assertRaises(Rejected): self.draft(client,lambda s:True)
        self.assertEqual(client.call.call_count,1)

    def test_api_key_only_header_and_bounded_request(self):
        api=Gemini("fake-api-key")
        response=Mock()
        response.read.return_value=json.dumps({"candidates":[{"finishReason":"STOP",
                "content":{"parts":[{"text":json.dumps(drafts())}]}}]}).encode()
        with patch.object(api.opener,"open") as op:
            op.return_value.__enter__.return_value=response
            self.assertEqual(api.call(PRIMARY,"prompt",[],GEN_SCHEMA),drafts())
            req=op.call_args.args[0]
            self.assertNotIn("fake-api-key",req.full_url)
            self.assertEqual(req.get_header("X-goog-api-key"),"fake-api-key")
            body=json.loads(req.data)
            self.assertNotIn("tools",body)
            self.assertNotIn("fake-api-key",str(body))
        with patch.object(api.opener,"open",side_effect=HTTPError("https://example.invalid",429,"secret",{},None)):
            with self.assertRaisesRegex(Unavailable,"Gemini HTTP 429"): api.call(PRIMARY,"prompt",[],GEN_SCHEMA)
        with self.assertRaises(Rejected): api.call("paid-unknown-model","prompt",[],GEN_SCHEMA)

    def test_missing_key_and_validation_error_fall_back_whole_batch(self):
        q=anchors(); images=["1","2","3","4","5"]
        with patch("publisher.choose",return_value=(q,images)),patch("publisher.generate_batch",side_effect=Rejected("invalid")):
            for key in ("","fake"):
                chosen,rendered,data=choose_with_gemini(q,fresh_state(),6,dt.date(2026,12,28),key,True)
                self.assertEqual((chosen,rendered),(q,images))
                self.assertEqual(data["origin"],"verified-bank")
            with self.assertRaises(RuntimeError):
                choose_with_gemini(q,fresh_state(),6,dt.date(2026,12,28),"fake",True,True)

    def test_immediate_slot_uses_only_unused_slot_and_is_idempotent(self):
        now=dt.datetime(2026,12,28,7,5,tzinfo=TZ)
        ledger=fresh_state()
        ledger["slots"]["2026-12-28-06"]={"status":"published"}
        self.assertEqual(immediate_slot_for(now,ledger),("2026-12-28-10",10))
        ledger["slots"]["2026-12-28-10"]={"status":"published","manual_test":True}
        with self.assertRaises(RuntimeError): immediate_slot_for(now,ledger)
        with self.assertRaises(RuntimeError):
            immediate_slot_for(dt.datetime(2026,12,29,23,0,tzinfo=TZ),ledger)


if __name__=="__main__":
    unittest.main()
