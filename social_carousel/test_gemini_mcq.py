"""Offline Gemini security, reviewed output and fallback checks."""
import json
import unittest
from dataclasses import replace
from unittest.mock import Mock,patch
from urllib.error import HTTPError
from gemini_mcq import (Gemini,Rejected,Unavailable,generate_batch,PRIMARY,LITE,LITE_REVIEW,CHECKS,GEN_SCHEMA,bound_to_source,DRAFT,REVIEW,MAX_EXPLANATION_CHARS,PLAIN_LANGUAGE_GUIDE)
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

    @staticmethod
    def response(payload):
        response=Mock()
        response.read.return_value=json.dumps({"candidates":[{"finishReason":"STOP","content":{"parts":[{"text":json.dumps(payload)}]}}]}).encode()
        context=Mock()
        context.__enter__=Mock(return_value=response)
        context.__exit__=Mock(return_value=False)
        return context

    @staticmethod
    def rate_limit():
        return HTTPError("https://example.invalid",429,"RESOURCE_EXHAUSTED",{},None)

    def test_real_http_429_generation_alternate_then_review(self):
        api=Gemini("fake-key")
        with patch.object(api.opener,"open",side_effect=[self.rate_limit(),self.response(D),self.response(R)]) as op:
            drafted,model,reviewer=self.generate(api)
        self.assertTrue(bound_to_source(Q,drafted[0]))
        self.assertEqual((model,reviewer),(LITE,LITE_REVIEW))
        self.assertEqual(op.call_count,3)
        self.assertEqual([c.args[0].full_url.split("/")[-1].split(":")[0] for c in op.call_args_list],[PRIMARY,LITE,LITE_REVIEW])

    def test_real_http_429_review_alternate_is_distinct(self):
        api=Gemini("fake-key")
        with patch.object(api.opener,"open",side_effect=[self.response(D),self.rate_limit(),self.response(R)]) as op:
            drafted,model,reviewer=self.generate(api)
        self.assertTrue(bound_to_source(Q,drafted[0]))
        self.assertEqual((model,reviewer),(PRIMARY,LITE_REVIEW))
        self.assertEqual(op.call_count,3)

    @patch.dict("os.environ",{"IG_GEMINI_ENABLED":"true","GEMINI_API_KEY":"fixture"})
    def test_all_generation_or_review_rate_limits_use_bank_without_fourth_call(self):
        for responses,calls in (
                ([self.rate_limit(),self.rate_limit()],2),
                ([self.rate_limit(),self.response(D),self.rate_limit()],3),
                ([self.response(D),self.rate_limit(),self.rate_limit()],3)):
            api=Gemini("fake-key")
            with self.subTest(calls=calls),patch.object(api.opener,"open",side_effect=responses) as op,patch("gemini_mcq.Gemini",return_value=api):
                draft,meta=p.gemini_draft(Q,fresh_state(),[Q])
                self.assertIsNone(draft)
                self.assertEqual(meta,{"origin":"verified-bank","reason":"Gemini HTTP 429"})
                self.assertEqual(op.call_count,calls)

    @patch.dict("os.environ",{"IG_GEMINI_ENABLED":"true","GEMINI_API_KEY":"fixture"})
    def test_quota_exhaustion_in_required_verification_cannot_claim_ai_success(self):
        api=Gemini("fake-key")
        with patch.object(api.opener,"open",side_effect=[self.rate_limit(),self.rate_limit()]) as op,patch("gemini_mcq.Gemini",return_value=api):
            with self.assertRaisesRegex(RuntimeError,"Gemini read-only verification failed: Gemini HTTP 429"):
                p.gemini_draft(Q,fresh_state(),[Q],required=True)
            self.assertEqual(op.call_count,2)

    def test_plain_english_detail_contract_and_independent_reviewer_rejections(self):
        self.assertIn(PLAIN_LANGUAGE_GUIDE,DRAFT)
        self.assertIn(PLAIN_LANGUAGE_GUIDE,REVIEW)
        self.assertIn("why the answer is correct",PLAIN_LANGUAGE_GUIDE)
        self.assertIn("available text space",PLAIN_LANGUAGE_GUIDE)
        self.assertIn(str(MAX_EXPLANATION_CHARS),DRAFT)
        for key in ("layman_clear","explains_why"):
            client=Mock();client.call.side_effect=[D,[dict(R[0],**{key:False})]]
            with self.subTest(key=key),self.assertRaisesRegex(Rejected,"independent review rejected"):
                self.generate(client)
        client=Mock();client.call.return_value=[dict(D[0],explanation="A"*(MAX_EXPLANATION_CHARS+1))]
        with self.assertRaisesRegex(Rejected,"plain-English explanation"):self.generate(client)
        self.assertEqual(client.call.call_count,1)

    def test_medium_anchor_never_sent_to_gemini(self):
        client=Mock()
        with self.assertRaisesRegex(Rejected,"invalid source anchors"):
            generate_batch(client,[replace(Q,difficulty="Medium")],lambda q,s:[],lambda s:False)
        client.call.assert_not_called()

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

    def test_transport_errors_never_log_credential_values(self):
        import traceback
        from http.client import HTTPException
        marker="SYNTHETIC-CREDENTIAL-MARKER"
        with self.assertRaisesRegex(Unavailable,"invalid Gemini secret format") as invalid:
            Gemini(marker+"\n")
        self.assertNotIn(marker,str(invalid.exception))
        api=Gemini(marker)
        for exc in (ValueError("bad header "+marker),HTTPException(marker),OSError(marker)):
            with patch.object(api.opener,"open",side_effect=exc):
                try: api.call(PRIMARY,"prompt",[],GEN_SCHEMA)
                except Unavailable as failure:
                    rendered="".join(traceback.format_exception(failure))
                    self.assertNotIn(marker,rendered)
                    self.assertIn("Gemini",rendered)
                else: self.fail("Expected sanitized failure")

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
