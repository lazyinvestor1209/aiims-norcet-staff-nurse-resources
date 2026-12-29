"""Offline visual/caption regression for the Nursing-only rebrand."""
import unittest
from unittest.mock import patch
from PIL import Image, ImageDraw
from types import SimpleNamespace
from publisher import caption
import approved_template as theme
import nursing_brand as nursing
import reel_preview as reel
from concept_lessons import LESSONS, lesson_caption
from concept_reel_preview import REEL_LESSONS, concept_caption
from education_schedule import REVISION_EXAMPLES, VISUAL_LESSONS, _revision_caption, _visual_caption


class NursingBrandTest(unittest.TestCase):
    def test_legacy_shared_render_helpers_remain_unchanged(self):
        im=Image.new("RGB",(1080,1350),theme.WHITE);d=ImageDraw.Draw(im)
        with patch.object(theme,"tx",wraps=theme.tx) as txt:
            theme.wordmark(d,20,20,44)
        self.assertEqual([call.args[2] for call in txt.call_args_list],["Sarkari","Pe"])
        self.assertIn("SarkariPe",theme.LOGO_SVG)
        self.assertEqual(theme.BRAND,"#245EA7")
        self.assertEqual((theme.DOMAIN,nursing.DOMAIN,nursing.URL),("justmockai.com","justmockai.com","https://justmockai.com/"))

    def test_current_website_logo_and_violet_wordmark_fit(self):
        self.assertEqual((nursing.NAVY,nursing.VIOLET,nursing.VIOLET_DARK),("#163B66","#6D28D9","#C4B5FD"))
        self.assertEqual(theme.nursing_logo().size,(512,512))
        im=Image.new("RGB",(1080,1350),theme.WHITE);d=ImageDraw.Draw(im)
        with patch.object(theme,"tx",wraps=theme.tx) as txt:
            theme.nursing_wordmark(d,147,45,44,max_x=650)
        self.assertEqual([(call.args[2],call.args[4]) for call in txt.call_args_list],
                         [("JustMock",nursing.NAVY),("AI",nursing.VIOLET)])

    def test_actual_nursing_card_reel_header_footer_and_captions(self):
        def check_caption(cap,handle):
            self.assertIn(handle,cap);self.assertIn(nursing.URL,cap)
            self.assertNotIn("www.justmockai.com",cap)
        fixture="@"+nursing.LEGACY_USERNAME+" "+nursing.URL
        check_caption(fixture,"@"+nursing.LEGACY_USERNAME)
        with self.assertRaises(AssertionError):
            check_caption(fixture.replace("justmockai.com","www.justmockai.com"),"@"+nursing.LEGACY_USERNAME)
        for username in (None,nursing.NEW_USERNAME):
            with self.subTest(username=username),patch.object(nursing,"_verified_username",username):
                handle="@"+(username or nursing.LEGACY_USERNAME)
                im=theme.bg();d=ImageDraw.Draw(im)
                with patch.object(theme,"tx",wraps=theme.tx) as txt:
                    theme.header(im,d,"NURSING FOUNDATIONS")
                    theme.footer(d,1)
                    promotion=theme.promo()
                self.assertEqual(promotion.size,(1080,1350))
                words=[call.args[2] for call in txt.call_args_list]
                self.assertIn("JustMock",words);self.assertIn("AI",words)
                self.assertIn(handle,words);self.assertIn(nursing.DOMAIN,words)
                self.assertFalse(any("www.justmockai.com" in str(word) for word in words))
                base=reel.background();rd=ImageDraw.Draw(base)
                with patch.object(reel,"tx",wraps=reel.tx) as txt:
                    reel.header(base,rd,"NURSING QUIZ")
                    reel.footer(rd)
                words=[call.args[2] for call in txt.call_args_list]
                self.assertIn(handle,words);self.assertIn(nursing.DOMAIN,words)
                self.assertFalse(any("www.justmockai.com" in str(word) for word in words))
                for lesson in LESSONS:
                    cap=lesson_caption(lesson)
                    check_caption(cap,handle)
                    self.assertIn(nursing.HASHTAG,cap);self.assertLessEqual(len(cap),2200)
                for lesson in LESSONS:
                    if lesson["id"] in REVISION_EXAMPLES:
                        cap=_revision_caption(lesson)
                        check_caption(cap,handle)
                for lesson in VISUAL_LESSONS:
                    cap=_visual_caption(lesson)
                    check_caption(cap,handle)
                q=SimpleNamespace(subject="Nursing",difficulty="Easy",exam="NORCET-style",label="Original")
                cap=caption([q],"")
                check_caption(cap,handle)
                self.assertIn(nursing.HASHTAG,cap)
                for lesson in REEL_LESSONS:
                    cap=concept_caption(lesson)
                    check_caption(cap,handle)
                    self.assertIn(nursing.HASHTAG,cap);self.assertLessEqual(len(cap),2200)
