"""Actual nursing promotional artwork carries a specific viewer prompt."""
import unittest
from unittest.mock import patch
import approved_template as theme
import reel_preview as design
from concept_lessons import LESSONS, lesson_caption
from supplemental_lessons import MORNING_LESSONS
from education_schedule import VISUAL_LESSONS, _revision_caption, _visual_caption, REVISION_EXAMPLES
from concept_reel_preview import REEL_LESSONS, concept_caption, SECONDS, TEACH_SECONDS
from daily_reel_preview import QUESTION_SECONDS

class NursingContentTests(unittest.TestCase):
    def test_actual_mcq_and_topic_specific_carousel_finales(self):
        with patch("approved_template.para",wraps=theme.para) as drawn:
            promo=theme.promo()
            self.assertEqual(promo.size,(1080,1350))
            self.assertIn("Comment Q3: A, B, C or D. Save & share!",[c.args[3] for c in drawn.call_args_list])
            for lesson in (*LESSONS,*MORNING_LESSONS,*VISUAL_LESSONS):
                prompt=f"Comment one key point about {lesson['topic']}."
                self.assertEqual(theme.promo_comment_prompt(promo,prompt).size,(1080,1350))
                self.assertEqual(drawn.call_args.args[3],prompt)
            for call in drawn.call_args_list:
                if call.args[3].startswith("Comment"):
                    self.assertGreaterEqual(call.args[4],24)
                    self.assertEqual(call.args[2],932)

    def test_actual_mcq_and_concept_reel_finales_and_caption_bounds(self):
        base=design.background()
        with patch("reel_preview.text_block",wraps=design.text_block) as drawn:
            self.assertEqual(design.cta_frame(base).size,(1080,1920))
            self.assertIn("Comment A, B, C or D!",[c.args[3] for c in drawn.call_args_list])
            for lesson in REEL_LESSONS:
                prompt=f"Comment one key point about {lesson['topic']}."
                self.assertEqual(design.cta_frame(base,prompt).size,(1080,1920))
                self.assertEqual(drawn.call_args.args[3],prompt)
                self.assertLessEqual(len(concept_caption(lesson)),2200)
                self.assertIn(lesson["topic"],concept_caption(lesson))
                self.assertIn("Comment one key point",concept_caption(lesson))
        self.assertEqual((SECONDS,TEACH_SECONDS,QUESTION_SECONDS),(50,9,15))

    def test_current_full_platform_promotion_and_timing(self):
        import datetime as dt
        from daily_reel_preview import daily_promo,SECONDS as QUIZ_SECONDS,ANSWER_SECONDS,SECOND_QUESTION_SECONDS,PROMO_SECONDS,tx,WARM_CTA
        from publisher import stats_for
        fresh=dt.date(2026,12,30)
        stats=stats_for(fresh)
        self.assertEqual((stats["scoreable_questions"],stats["mock_sets"],stats["topic_mocks"],stats["full_mocks"]),(37949,137,126,11))
        self.assertEqual((QUESTION_SECONDS,ANSWER_SECONDS,SECOND_QUESTION_SECONDS,PROMO_SECONDS,QUIZ_SECONDS),(15,15,15,8,53))
        with patch("daily_reel_preview.tx",wraps=tx) as drawn:
            self.assertEqual(daily_promo(design.background(),fresh).size,(1080,1920))
            labels=[call.args[2] for call in drawn.call_args_list]
            for label in ("37,000+","100+","FREE MOCK TESTS","Topic-wise + full mocks","Free full and chapter/topic mocks","Daily study streaks","Accuracy and performance","Daily and weekly study history"):
                self.assertIn(label,labels)
            drawn.reset_mock()
            daily_promo(design.background(),fresh+dt.timedelta(days=8))
            labels=[call.args[2] for call in drawn.call_args_list]
            self.assertNotIn("37,000+",labels)
            self.assertNotIn("100+",labels)
        self.assertEqual(theme.promo(stats=stats).size,(1080,1350))
        self.assertIn("follow for free daily nursing practice",WARM_CTA)

    def test_all_carousel_education_captions_have_topic_prompt(self):
        for lesson in (*LESSONS,*MORNING_LESSONS):
            cap=lesson_caption(lesson)
            self.assertIn("Comment one key point about "+lesson["topic"],cap)
            for card in lesson["cards"]:self.assertIn(card[2],cap)
            self.assertLessEqual(len(cap),2200)
            if lesson["id"] in REVISION_EXAMPLES:
                cap=_revision_caption(lesson)
                self.assertIn("Comment one key point about "+lesson["topic"],cap)
                self.assertLessEqual(len(cap),2200)
        for lesson in VISUAL_LESSONS:
            cap=_visual_caption(lesson)
            self.assertIn("Comment which detail about "+lesson["topic"],cap)
            for card in lesson["cards"]:self.assertIn(card[2],cap)
            self.assertLessEqual(len(cap),2200)

if __name__=="__main__":unittest.main()
