"""Offline all-format Gemini tests; no provider or account requests."""
import copy
import datetime as dt
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch
from urllib.error import HTTPError
from gemini_concept import (generate_lesson, render_or_fallback, bound_to_source,
                            CHECKS, LIMITS, GEN_SCHEMA)
from gemini_mcq import Gemini, Rejected, PRIMARY, LITE, LITE_REVIEW
from publisher import fresh_state, prepare_slot, ROOT
from question_bank import load_bank
from concept_reel_preview import REEL_LESSONS, preflight_concept
from daily_reel_publisher import prepare_reel, verify_concept_preview

DAY = dt.date(2026,12,29)
ANCHOR = REEL_LESSONS[0]
MODE = "concept_reel"
DRAFT_ROWS = [{"index":i,"explanation":c[2],"takeaway":c[3]} for i,c in enumerate(ANCHOR["cards"],1)]
DRAFT_ROWS[0]["explanation"] = "The skull protects the brain. The bones of the spine (vertebrae) protect the spinal cord."
REVIEWS = [{"index":i,**{k:True for k in CHECKS}} for i in range(1,6)]


def response(payload):
    resp = Mock()
    resp.read.return_value = json.dumps({"candidates":[{"finishReason":"STOP","content":{"parts":[{"text":json.dumps(payload)}]}}]}).encode()
    ctx = Mock()
    ctx.__enter__=Mock(return_value=resp)
    ctx.__exit__=Mock(return_value=False)
    return ctx


def quota():
    return HTTPError("https://example.invalid",429,"RESOURCE_EXHAUSTED",{},None)


class GeminiConceptTests(unittest.TestCase):
    def test_immutable_five_card_source_and_real_layout(self):
        client=Mock(); client.call.side_effect=[DRAFT_ROWS,REVIEWS]
        draft,model,reviewer=generate_lesson(client,ANCHOR,MODE)
        self.assertEqual((model,reviewer),(PRIMARY,LITE))
        self.assertEqual(client.call.call_count,2)
        self.assertTrue(bound_to_source(ANCHOR,draft,MODE))
        self.assertEqual(GEN_SCHEMA["maxItems"],5)
        preflight_concept(draft)
        for key in ("source","id","topic","subject"):
            self.assertFalse(bound_to_source(ANCHOR,{**draft,key:"tampered"},MODE))
        cards=list(draft["cards"]);cards[0]=("changed title",*cards[0][1:])
        self.assertFalse(bound_to_source(ANCHOR,{**draft,"cards":tuple(cards)},MODE))
        self.assertEqual(ANCHOR,REEL_LESSONS[0])

    def test_http_429_alternate_generation_or_review_once(self):
        for replies,models in (([quota(),response(DRAFT_ROWS),response(REVIEWS)],[PRIMARY,LITE,LITE_REVIEW]),
                               ([response(DRAFT_ROWS),quota(),response(REVIEWS)],[PRIMARY,LITE,LITE_REVIEW])):
            api=Gemini("fixture")
            with self.subTest(models=models),patch.object(api.opener,"open",side_effect=replies) as op:
                draft,_,_=generate_lesson(api,ANCHOR,MODE)
                self.assertTrue(bound_to_source(ANCHOR,draft,MODE))
                self.assertEqual([c.args[0].full_url.split("/")[-1].split(":")[0] for c in op.call_args_list],models)

    @patch.dict(os.environ,{"IG_GEMINI_ENABLED":"true","GEMINI_API_KEY":"fixture"})
    def test_quota_exhausted_generation_and_review_use_exact_original(self):
        for replies in ([quota(),quota()],[quota(),response(DRAFT_ROWS),quota()],
                        [response(DRAFT_ROWS),quota(),quota()]):
            api=Gemini("fixture");render=Mock(return_value="original render")
            with self.subTest(n=len(replies)),patch.object(api.opener,"open",side_effect=replies) as op,patch("gemini_concept.Gemini",return_value=api):
                original=copy.deepcopy(ANCHOR)
                lesson,result,origin=render_or_fallback(ANCHOR,MODE,render,gemini=True)
                self.assertEqual((lesson,result,origin),(original,"original render",{"origin":"verified-bank","reason":"Gemini HTTP 429"}))
                render.assert_called_once_with(ANCHOR)
                self.assertEqual(op.call_count,len(replies))

    @patch.dict(os.environ,{"IG_GEMINI_ENABLED":"true","GEMINI_API_KEY":"fixture"})
    def test_invalid_draft_review_and_layout_fallback_all_or_nothing(self):
        for bad in ([dict(DRAFT_ROWS[0],explanation="An invented claim of 99 days."),*DRAFT_ROWS[1:]],
                    [dict(DRAFT_ROWS[0],explanation="X"*(LIMITS[MODE]+1)),*DRAFT_ROWS[1:]],DRAFT_ROWS[:-1]):
            client=Mock();client.call.return_value=bad
            with patch("gemini_concept.Gemini",return_value=client):
                lesson,_,origin=render_or_fallback(ANCHOR,MODE,Mock(),gemini=True)
                self.assertEqual(lesson,ANCHOR);self.assertEqual(origin["origin"],"verified-bank")
                self.assertEqual(client.call.call_count,1)
        for key in CHECKS:
            client=Mock();client.call.side_effect=[DRAFT_ROWS,[dict(REVIEWS[0],**{key:False}),*REVIEWS[1:]]]
            with patch("gemini_concept.Gemini",return_value=client):
                lesson,_,origin=render_or_fallback(ANCHOR,MODE,Mock(),gemini=True)
                self.assertEqual(lesson,ANCHOR);self.assertEqual(origin["origin"],"verified-bank")
        client=Mock();client.call.side_effect=[DRAFT_ROWS,REVIEWS]
        render=Mock(side_effect=[ValueError("raw draft must never be logged"),"baseline"])
        with patch("gemini_concept.Gemini",return_value=client):
            lesson,result,origin=render_or_fallback(ANCHOR,MODE,render,gemini=True)
            self.assertEqual((lesson,result),(ANCHOR,"baseline"));self.assertEqual(render.call_count,2)
            self.assertEqual(origin["reason"],"draft does not fit approved concept layout")

    @patch.dict(os.environ,{"IG_GEMINI_ENABLED":"false","GEMINI_API_KEY":""})
    def test_disabled_never_calls_api_required_preview_fails(self):
        with patch("gemini_concept.Gemini",wraps=Gemini) as api:
            _,_,origin=render_or_fallback(ANCHOR,MODE,Mock(),gemini=True)
            self.assertEqual(origin["reason"],"disabled");api.assert_not_called()
            with self.assertRaisesRegex(RuntimeError,"missing Gemini secret"):
                render_or_fallback(ANCHOR,MODE,Mock(),gemini=True,required=True)

    @patch.dict(os.environ,{"IG_GEMINI_ENABLED":"true","GEMINI_API_KEY":"fixture"})
    def test_three_carousel_slots_actual_render_quota_fallback_and_metadata(self):
        bank=load_bank(ROOT)
        for hour in (6,13,18):
            ledger=fresh_state();snapshot=copy.deepcopy(ledger)
            _,base,caption,meta,lesson=prepare_slot(bank,ledger,hour,DAY)
            api=Gemini("fixture")
            with self.subTest(hour=hour),patch.object(api.opener,"open",side_effect=[quota(),quota()]) as op,patch("gemini_concept.Gemini",return_value=api):
                _,images,cap,actual,reviewed=prepare_slot(bank,ledger,hour,DAY,gemini=True)
                self.assertEqual(op.call_count,2)
                self.assertEqual(actual["content_generation"],{"origin":"verified-bank","reason":"Gemini HTTP 429"})
                self.assertEqual({k:v for k,v in actual.items() if k!="content_generation"},{k:v for k,v in meta.items() if k!="content_generation"})
                self.assertEqual((reviewed,cap,ledger),(lesson,caption,snapshot))
                self.assertEqual([im.tobytes() for im in images],[im.tobytes() for im in base])

    @patch.dict(os.environ,{"IG_GEMINI_ENABLED":"true","GEMINI_API_KEY":"fixture"})
    def test_22_reel_quota_fallback_preserves_selected_lesson(self):
        api=Gemini("fixture");ledger=fresh_state()
        with patch.object(api.opener,"open",side_effect=[quota(),quota()]) as op,patch("gemini_concept.Gemini",return_value=api),patch("concept_reel_preview.render_concept_reel") as render,patch("daily_reel_publisher.verify_concept_preview",return_value=("caption",{},{})) as verify:
            _,_,_,meta=prepare_reel(ROOT,Path("unused"),ledger,[],DAY,22,gemini=True)
            self.assertEqual(meta["content_generation"],{"origin":"verified-bank","reason":"Gemini HTTP 429"})
            self.assertEqual(meta["concept_id"],ANCHOR["id"]);self.assertEqual(op.call_count,2)
            self.assertEqual(render.call_args.kwargs["lesson"],ANCHOR)
            self.assertIsNone(render.call_args.kwargs["draft"])
            self.assertIsNone(verify.call_args.kwargs["draft"])

    @patch.dict(os.environ,{"IG_GEMINI_ENABLED":"true","GEMINI_API_KEY":"fixture"})
    def test_22_reel_success_renders_reviewed_draft(self):
        client=Mock();client.call.side_effect=[DRAFT_ROWS,REVIEWS]
        with patch("gemini_concept.Gemini",return_value=client),patch("concept_reel_preview.render_concept_reel") as render,patch("daily_reel_publisher.verify_concept_preview",return_value=("caption",{},{})):
            _,_,_,meta=prepare_reel(ROOT,Path("unused"),fresh_state(),[],DAY,22,gemini=True)
            self.assertEqual(meta["content_generation"]["origin"],"gemini-reviewed")
            self.assertTrue(bound_to_source(ANCHOR,render.call_args.kwargs["draft"],MODE))

    @patch.dict(os.environ,{"IG_GEMINI_ENABLED":"true","GEMINI_API_KEY":"fixture"})
    def test_required_concept_acceptance_does_not_claim_fallback_success(self):
        api=Gemini("fixture");render=Mock()
        with patch.object(api.opener,"open",side_effect=[quota(),quota()]),patch("gemini_concept.Gemini",return_value=api):
            with self.assertRaisesRegex(RuntimeError,"Gemini read-only verification failed"):
                render_or_fallback(ANCHOR,MODE,render,gemini=True,required=True)
        render.assert_not_called()

    @patch.dict(os.environ,{"IG_GEMINI_ENABLED":"true","GEMINI_API_KEY":"fixture"})
    def test_all_three_carousels_accept_reviewed_draft_render_with_unchanged_promo(self):
        bank=load_bank(ROOT)
        replacements={
            6:"When you breathe in, air moves through branching airways to tiny air sacs called alveoli.",
            13:"The epidermis is above the dermis. Below them is a fatty layer called the subcutaneous tissue.",
            18:"Before providing care, check two approved patient identifiers using the facility's identification policy.",
        }
        for hour in (6,13,18):
            ledger=fresh_state()
            _,base,caption,meta,anchor=prepare_slot(bank,ledger,hour,DAY)
            rows=[{"index":i,"explanation":c[2],"takeaway":c[3]} for i,c in enumerate(anchor["cards"],1)]
            rows[0]["explanation"]=replacements[hour]
            client=Mock();client.call.side_effect=[rows,REVIEWS]
            with self.subTest(hour=hour),patch("gemini_concept.Gemini",return_value=client):
                _,images,cap,actual,draft=prepare_slot(bank,ledger,hour,DAY,gemini=True)
                self.assertEqual(actual["content_generation"]["origin"],"gemini-reviewed")
                self.assertTrue(bound_to_source(anchor,draft,{6:"concept",13:"image_concept",18:"revision"}[hour]))
                self.assertEqual((cap,actual["concept_id"],actual["evidence"]),(caption,meta["concept_id"],meta["evidence"]))
                self.assertNotEqual(images[0].tobytes(),base[0].tobytes())
                self.assertEqual(images[-1].tobytes(),base[-1].tobytes())
                self.assertEqual(client.call.call_count,2)
