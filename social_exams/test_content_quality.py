"""Content-only regression: actual visible worked steps and comment CTAs."""
import datetime as dt
import random
import re
import unittest
from fractions import Fraction
from unittest.mock import patch

# The production entrypoint configures the shared Nursing template import path.
import publish
from bank import bank, indexed_bank, choose, SLOTS, subject_for, SUBJECTS
from renewable import variant, TOPIC_KEYS
from priority import TOPICS
import render
import reels
import manual_content


class SocialContentTests(unittest.TestCase):
    def numeric(self,q):
        numbers=list(map(int,re.findall(r"\d+",q.stem)))
        if q.topic=="Percentage":
            if q.id.startswith("renew-"):total,pct=numbers
            else:pct,total=numbers
            answer=Fraction(total*pct,100)
        elif q.topic=="Averages":
            a,b=numbers; answer=Fraction(a+b,2)
        elif q.topic=="Ratio and proportion":
            total,a,b=numbers; answer=Fraction(total*a,a+b)
        elif q.topic=="Profit and loss":
            a,b=numbers; answer=Fraction((b-a)*100,a)
        elif q.topic=="Time and work":
            if q.id.startswith("renew-"):workers,days=numbers
            else:workers,days=2,numbers[0]
            answer=Fraction(days,workers)
        else:self.fail("Unexpected quantitative topic")
        self.assertEqual(Fraction(q.correct.rstrip("%")),answer)
        self.assertEqual(len(q.calculation),4)
        self.assertIn(q.correct,q.calculation[-1])
        self.assertTrue(all("=" in line for line in q.calculation))
        return answer

    def test_all_bank_math_and_renewable_variants_are_exact(self):
        for q in bank():
            if q.subject=="Quantitative aptitude":self.numeric(q)
            else:self.assertEqual(q.calculation,())
        for topic in render.FORMULAS:
            for i in range(35):self.numeric(variant(topic,random.Random(i)))

    def test_actual_carousel_and_reels_draw_every_step(self):
        for topic in render.FORMULAS:
            qs=[q for q in indexed_bank().values() if q.topic==topic][:3]
            q=qs[0]
            with self.subTest(topic=topic):
                # Wrap the real image fitter: not a mock preview plan.
                with patch("render.fit",wraps=render.fit) as fitted:
                    self.assertEqual(render.answer(q,1,2).size,(1080,1350))
                    actual=[call.args[3] for call in fitted.call_args_list]
                    for step in q.calculation:self.assertIn(step,actual)
                    for call in fitted.call_args_list:
                        _,x,y,_,width,height=call.args[:6]
                        self.assertLessEqual(x+width,1020)
                        self.assertLessEqual(y+height,1193)
                with patch("render.fit",wraps=render.fit) as fitted:
                    self.assertEqual(reels.answer_frame(q).size,(1080,1920))
                    for step in q.calculation:
                        self.assertIn(step,[call.args[3] for call in fitted.call_args_list])
                    for call in fitted.call_args_list:
                        _,x,y,_,width,height=call.args[:6]
                        self.assertLessEqual(x+width,944)
                        self.assertLessEqual(y+height,1546)
                with patch("render.fit",wraps=render.fit) as fitted:
                    concept=reels.concept_plan([q])
                    self.assertEqual(concept.seconds,56)
                    for step in q.calculation:self.assertIn(step,[call.args[3] for call in fitted.call_args_list])
                with patch("render.fit",wraps=render.fit) as fitted:
                    images=render.formula_carousel(qs)
                    self.assertEqual(len(images),6)
                    self.assertTrue(all(im.size==(1080,1350) for im in images))
                    for item in qs:
                        for step in item.calculation:self.assertIn(step,[call.args[3] for call in fitted.call_args_list])
                    self.assertIn(render.formula_prompt(q),[call.args[3] for call in fitted.call_args_list])

    def test_scheduled_formula_variation_never_changes_manual_mcq_format(self):
        pool=[q for q in indexed_bank().values() if q.topic=="Percentage"]
        groups=[(q,[q,*[x for x in pool if x.id!=q.id][:2]]) for q in pool[:30]]
        formula=next(qs for _,qs in groups if render.formula_mode(qs))
        ordinary=next(qs for _,qs in groups if not render.formula_mode(qs))
        with patch("render.formula_carousel",return_value="formula"),patch("render.mcq_carousel",return_value="mcq"):
            self.assertEqual(render.render(formula),"formula")
            self.assertEqual(render.render(ordinary),"mcq")
        self.assertIs(manual_content.renderer("mcq"),render.mcq_carousel)
        self.assertIn("which step comes first",render.caption(formula,6,dt.date(2026,12,29)))
        self.assertIn("Question 3",render.caption(ordinary,6,dt.date(2026,12,29)))

    def test_all_final_frames_and_captions_have_explicit_comment_prompt(self):
        q=next(q for q in indexed_bank().values() if q.topic=="Percentage")
        other=next(x for x in indexed_bank().values() if x.topic==q.topic and x.id!=q.id)
        with patch("render.fit",wraps=render.fit) as fitted:
            self.assertEqual(render.promo().size,(1080,1350))
            self.assertIn("Comment your Q3 answer: A, B, C or D!",[c.args[3] for c in fitted.call_args_list])
        with patch("reels.fit",wraps=reels.fit) as fitted:
            self.assertEqual(reels.promo_frame().size,(1080,1920))
            self.assertIn("Comment Q2: A, B, C or D!",[c.args[3] for c in fitted.call_args_list])
            self.assertEqual(reels.promo_frame("Comment one rule about percentage.").size,(1080,1920))
        self.assertIn("15 seconds",reels.reel_caption([q,other],"mcq_reel"))
        self.assertIn("comment A, B, C or D",reels.reel_caption([q,other],"mcq_reel"))
        self.assertIn("Comment one percentage rule",reels.reel_caption([q],"concept_reel"))
        for command in ("concept","visual","mcq"):
            self.assertIn("Comment",manual_content.manual_caption([q,other],command))

    def test_randomized_rotation_balanced_and_retry_deterministic(self):
        day=dt.date(2026,12,29)
        day-=dt.timedelta(days=day.toordinal()%4)
        sequences=[]
        for cycle in range(8):
            block=[day+dt.timedelta(days=cycle*4+i) for i in range(4)]
            orders=[[subject_for(h,d) for h in SLOTS] for d in block]
            for order in orders:self.assertEqual(set(order),set(SUBJECTS))
            for position in range(4):self.assertEqual({order[position] for order in orders},set(SUBJECTS))
            sequences.append(tuple(orders[0]))
        self.assertGreater(len(set(sequences)),1)
        for h in SLOTS:
            self.assertEqual(choose(h,day,set()),choose(h,day,set()))

if __name__=="__main__":unittest.main()
