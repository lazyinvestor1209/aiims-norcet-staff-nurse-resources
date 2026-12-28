"""Offline Gemini security, reviewed output and fallback checks."""
import json
import unittest
from dataclasses import replace
from unittest.mock import Mock,patch
from urllib.error import HTTPError
from gemini_mcq import (Gemini,Rejected,Unavailable,generate_batch,PRIMARY,LITE,LITE_REVIEW,CHECKS,GEN_SCHEMA,bound_to_source)
from question_bank import Question
from publisher import fresh_state
import daily_reel_publisher as p

Q=Question("fact:fixture","Which sample object is used in the fixture?",
           ("Alpha","Beta","Gamma","Delta"),"A",
           "The first item is the designated fixture answer.",
           "Fixture hint","NORCET-style practice","NORCET-style practice","Test",
           ("https://www.cdc.gov/fixture",),"social_carousel/verified_facts.tsv","Easy")
D=[{"index":1,"stem":"What object does this example select?",
    "explanation":"The example selects the first item as its answer."}]
R=[{"index":1,"answer":"A",**{k:True for k in CHECKS}}]

class GeminiTests(unittest.TestCase):
    def generate(self,client,duplicate=lambda s:False):
        return generate_batch(client,[Q],lambda q,s:[],duplicate)

    def test_review_and_immutable_source(self):
        client=Mock();client.call.side_effect=[D,R]
        drafted,model,reviewer=self.generate(client)
        self.assertEqual((model,reviewer),(PRIMARY,LITE))
        self.assertEqual(client.call.call_count,2)
        self.assertTrue(bound_to_source(Q,drafted[0]))
        self.assertFalse(bound_to_source(Q,replace(drafted[0],letter="B")))
        self.assertFalse(bound_to_source(Q,replace(drafted[0],evidence=())))
        self.assertEqual(client.call.call_args_list[0].args[3]["maxItems"],1)

    def test_transient_fallback_once(self):
        client=Mock();client.call.side_effect=[Unavailable("quota",True),D,R]
        _,model,reviewer=self.generate(client)
        self.assertEqual((model,reviewer),(LITE,LITE_REVIEW))
        self.assertEqual([c.args[0] for c in client.call.call_args_list],[PRIMARY,LITE,LITE_REVIEW])

    def test_no_retry_auth(self):
        client=Mock();client.call.side_effect=Unavailable("permission")
        with self.assertRaises(Rejected):self.generate(client)
        self.assertEqual(client.call.call_count,1)

    def test_invalid_or_duplicate_rejected(self):
        for value in ([],[dict(D[0],index=2)],[dict(D[0],stem=Q.stem)],
                      [dict(D[0],stem="Which item is found in 999 cases?")],
                      [dict(D[0],stem="Which option Alpha is correct?")],
                      [dict(D[0],stem="Which item <script> is correct?")],
                      [dict(D[0],explanation="The example needs 100 additional units.")]):
            client=Mock();client.call.return_value=value
            with self.subTest(value=value),self.assertRaises(Rejected):self.generate(client)
            self.assertEqual(client.call.call_count,1)
        for value in ([dict(R[0],answer="B")],[dict(R[0],supported=False)],[dict(R[0],supported="true")]):
            client=Mock();client.call.side_effect=[D,value]
            with self.subTest(value=value),self.assertRaises(Rejected):self.generate(client)
        client=Mock();client.call.return_value=D
        with self.assertRaises(Rejected):self.generate(client,lambda s:True)

    def test_api_header_bound(self):
        api=Gemini("fake-key");response=Mock()
        response.read.return_value=json.dumps({"candidates":[{"finishReason":"STOP","content":{"parts":[{"text":json.dumps(D)}]}}]}).encode()
        with patch.object(api.opener,"open") as op:
            op.return_value.__enter__.return_value=response
            self.assertEqual(api.call(PRIMARY,"prompt",[],GEN_SCHEMA),D)
            req=op.call_args.args[0]
            self.assertNotIn("fake-key",req.full_url)
            self.assertEqual(req.get_header("X-goog-api-key"),"fake-key")
            self.assertNotIn("tools",json.loads(req.data))
        with patch.object(api.opener,"open",side_effect=HTTPError("https://example.invalid",429,"secret",{},None)):
            with self.assertRaisesRegex(Unavailable,"Gemini HTTP 429"):api.call(PRIMARY,"prompt",[],GEN_SCHEMA)

    @patch.dict("os.environ",{"IG_GEMINI_ENABLED":"true","GEMINI_API_KEY":"fixture"})
    def test_scheduled_fallback_and_required_failure(self):
        with patch("gemini_mcq.generate_batch",side_effect=Rejected("invalid")):
            draft,meta=p.gemini_draft(Q,fresh_state(),[Q])
            self.assertIsNone(draft);self.assertEqual(meta["origin"],"verified-bank")
            with self.assertRaises(RuntimeError):p.gemini_draft(Q,fresh_state(),[Q],required=True)

    @patch.dict("os.environ",{"IG_GEMINI_ENABLED":"true","GEMINI_API_KEY":"fixture"})
    def test_live_draft_keeps_reel_layout_and_source(self):
        with patch("gemini_mcq.Gemini") as api,patch("daily_reel_preview.question_frame") as question_frame,patch("daily_reel_preview.answer_frame") as answer_frame,patch("daily_reel_preview.design.background",return_value=object()):
            api.return_value.call.side_effect=[D,R]
            draft,meta=p.gemini_draft(Q,fresh_state(),[Q])
            self.assertTrue(bound_to_source(Q,draft))
            self.assertEqual(meta["origin"],"gemini-reviewed")
            self.assertEqual(meta["source_stem_hash"],Q.stem_hash)
            self.assertEqual(question_frame.call_args.args[1],draft)
            self.assertEqual(answer_frame.call_args.args[1],draft)
            self.assertEqual(api.return_value.call.call_count,2)

    @patch.dict("os.environ",{"IG_GEMINI_ENABLED":"true","GEMINI_API_KEY":"fixture"})
    def test_layout_overflow_falls_back_without_sending_again(self):
        with patch("gemini_mcq.Gemini") as api,patch("daily_reel_preview.question_frame",side_effect=ValueError("overflow")),patch("daily_reel_preview.design.background",return_value=object()):
            api.return_value.call.side_effect=[D,R]
            draft,meta=p.gemini_draft(Q,fresh_state(),[Q])
            self.assertIsNone(draft)
            self.assertEqual(meta["origin"],"verified-bank")
            self.assertEqual(api.return_value.call.call_count,2)

    @patch.dict("os.environ",{"IG_GEMINI_ENABLED":"false"})
    def test_disabled_has_no_api_call(self):
        with patch("gemini_mcq.Gemini") as api:
            draft,meta=p.gemini_draft(Q,fresh_state(),[Q])
            self.assertEqual(meta["reason"],"disabled");self.assertIsNone(draft);api.assert_not_called()

if __name__=="__main__":unittest.main()
