"""Offline exact font, language gates and actual 1080px rendering."""
import datetime as dt
from dataclasses import replace
from unittest import TestCase
from unittest.mock import patch
from PIL import features
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"social_carousel"))
from bank import indexed_bank,choose,SCHEDULE_CUTOVER,format_for
from carousel_lessons import LESSONS,verified_font,hindi_font,translated_question,FONT_SHA,carousel_bonus_safe,safe_carousel_group,hindi_answer,source_reference
from priority import TOPICS
import render
import reels
import manual_content

class BilingualEducationalTests(TestCase):
    def pool(self,topic):
        return [q for q in indexed_bank().values() if q.topic==topic]

    def test_exact_local_shaped_font_and_language_gate(self):
        self.assertTrue(features.check("raqm"))
        self.assertTrue(verified_font().is_file())
        self.assertGreater(hindi_font(36,True).getlength("प्रतिशत",language="hi"),0)
        self.assertEqual(set(LESSONS),set(TOPICS))
        for name,lesson in LESSONS.items():
            self.assertGreaterEqual(len(lesson.intro.split()),27)
            self.assertGreater(len(lesson.method.split()),15)
            self.assertTrue(lesson.mistake)
            self.assertEqual(bool(lesson.hindi),TOPICS[name][0]!="English")
        for q in indexed_bank().values():
            if q.subject=="English":self.assertIsNone(translated_question(q))
        q=self.pool("Percentage")[0]
        self.assertIsNotNone(translated_question(q))
        self.assertIsNone(translated_question(replace(q,stem="An unsupported new wording?")))

    def test_actual_concept_cards_cover_all_reviewed_topics_and_preserve_source(self):
        for topic,lesson in LESSONS.items():
            qs=self.pool(topic)[:2]
            with self.subTest(topic=topic):
                with patch("manual_content.fit",wraps=manual_content.fit) as en,patch("render.hindi_fit",wraps=render.hindi_fit) as hi:
                    images=manual_content.teaching(qs)
                self.assertEqual([im.size for im in images],[(1080,1350)]*6)
                self.assertIn(lesson.intro,[c.args[3] for c in en.call_args_list])
                self.assertIn(lesson.method,[c.args[3] for c in en.call_args_list])
                self.assertEqual(bool(hi.call_count),bool(lesson.hindi))
                cap=manual_content.manual_caption(qs,"concept")
                self.assertLessEqual(len(cap),2200)
                for q in qs:
                    self.assertIn(q.correct,cap)
                    if q.calculation:
                        for step in q.calculation:self.assertIn(step,cap)
                    else:self.assertIn(q.explanation,cap)
                self.assertNotIn("Q3 answer:",cap)

    def test_exact_bilingual_math_and_gk_questions_and_english_section(self):
        math=self.pool("Percentage")[0]
        science=next(q for q in self.pool("General science") if q.stem=="What is the SI unit of electric current?")
        english=self.pool("One-word substitution")[0]
        for q in (math,science,english):
            with self.subTest(topic=q.topic):
                translation=translated_question(q)
                with patch("render.hindi_fit",wraps=render.hindi_fit) as hi,patch("render.fit",wraps=render.fit) as en:
                    image=render.question(q,3,5)
                captured=[c.args[3] for c in en.call_args_list]
                self.assertEqual(image.size,(1080,1350))
                self.assertIn(q.stem,captured)
                self.assertTrue(all(opt in captured for opt in q.options))
                self.assertNotIn(q.explanation,captured)
                self.assertNotIn(q.tip,captured)
                self.assertEqual(bool(hi.call_count),q.subject!="English")
                if translation:self.assertEqual(hi.call_args_list[0].args[3],translation[0])
                with patch("reels.hindi_fit",wraps=reels.hindi_fit) as hi:
                    frame=reels.question_frame(q,15,challenge=True)
                self.assertEqual(frame.size,(1080,1920))
                self.assertEqual(bool(hi.call_count),q.subject!="English")

    def test_exact_known_cross_clues_and_post_ai_recheck(self):
        bank=indexed_bank()
        for first,bonus in ((bank["gk-015"],bank["gk-016"]),(bank["gk-013"],bank["gk-022"])):
            unsafe=[first,bank["gk-001"],bonus]
            self.assertFalse(carousel_bonus_safe(unsafe))
            with self.assertRaisesRegex(ValueError,"overlaps revealed"):
                render.mcq_carousel(unsafe)
            qs=safe_carousel_group([*unsafe,*self.pool("General science")])
            self.assertTrue(carousel_bonus_safe(qs))
            # Simulate an otherwise approved AI wording disclosing the Q3
            # choice: renderer must fail before any media or ledger creation.
            bad=[replace(qs[0],explanation=qs[0].explanation+" "+qs[2].correct),*qs[1:]]
            with self.assertRaisesRegex(ValueError,"overlaps revealed"):
                render.mcq_carousel(bad)
        math=self.pool("Percentage")[0]
        self.assertIn(math.correct,hindi_answer(math))
        self.assertIn("https://ssc.gov.in/",source_reference(math))
        self.assertIn("ऑक्सीजन",hindi_answer(bank["gk-001"]))

    @patch("bank.THREE_REELS_CUTOVER", dt.date(2099,1,1))
    def test_historical_formats_stay_separate_and_challenge_answer_not_revealed(self):
        dates=[SCHEDULE_CUTOVER+dt.timedelta(days=i) for i in range(8)]
        for day in dates:
            self.assertIn(format_for(10,day),("concept_carousel","formula_carousel"))
            self.assertEqual(format_for(14,day),"mcq_carousel")
            qs=choose(14,day,set())
            self.assertTrue(carousel_bonus_safe(qs))
            with patch("render.fit",wraps=render.fit) as drawn:
                self.assertEqual(len(render.mcq_carousel(qs)),6)
                text=[c.args[3] for c in drawn.call_args_list]
                self.assertNotIn(qs[2].explanation,text)
                if qs[2].tip not in (qs[0].tip,qs[1].tip):self.assertNotIn(qs[2].tip,text)
            cap=render.caption(qs,14,day,forced_mode="mcq")
            self.assertNotIn("Q3 answer:",cap)
            self.assertNotIn(qs[2].explanation,cap)
            self.assertLessEqual(len(cap),2200)
            self.assertIn("Topic reference:",cap)
        q=self.pool("Percentage")[0]
        plan=reels.concept_plan([q])
        self.assertEqual(plan.durations,[11,12,17,12,4])
        self.assertEqual(plan.seconds,56)

if __name__=="__main__":
    import unittest
    unittest.main()
