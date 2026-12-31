"""Content-only regression: actual visible worked steps and comment CTAs."""
import datetime as dt
import random
import re
import unittest
import tempfile
import json
from pathlib import Path
from fractions import Fraction
from unittest.mock import patch

# The production entrypoint configures the shared Nursing template import path.
import publish
from bank import bank, indexed_bank, choose, SLOTS, NEW_SLOTS, SCHEDULE_CUTOVER, slots_for, format_for, subject_for, SUBJECTS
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
            self.assertEqual(reels.promo_frame(save_tip=True).size,(1080,1920))
            self.assertIn("Save this for your next revision.",[c.args[3] for c in fitted.call_args_list])
            self.assertIn("Comment Q2: A, B, C or D!",[c.args[3] for c in fitted.call_args_list])
            self.assertEqual(reels.promo_frame("Comment one rule about percentage.").size,(1080,1920))
        pair=choose(18,dt.date(2026,12,29),set())
        with patch("reels.fit",wraps=reels.fit) as fitted,patch("reels.t.tx",wraps=reels.t.tx) as labels:
            self.assertEqual(reels.question_frame(pair[1],15,challenge=True).size,(1080,1920))
            drawn=[c.args[3] for c in fitted.call_args_list]+[c.args[2] for c in labels.call_args_list]
            for opt in pair[1].options:self.assertIn(opt,drawn)
            self.assertIn(pair[1].stem,drawn);self.assertIn("00:15",drawn)
            self.assertNotIn(pair[1].explanation,drawn);self.assertNotIn(pair[1].tip,drawn)
            self.assertIn("Comment A, B, C or D!",drawn)
        self.assertIn("15 seconds",reels.reel_caption(pair,"mcq_reel"))
        self.assertIn("comment A, B, C or D",reels.reel_caption([q,other],"mcq_reel"))
        self.assertIn("Comment one percentage rule",reels.reel_caption([q],"concept_reel"))
        for command in ("concept","visual","mcq"):
            self.assertIn("Comment",manual_content.manual_caption([q,other],command))

    def test_live_registry_counts_and_readable_promo(self):
        counts=render.published_ssc_counts()
        self.assertIsNotNone(counts)
        label=f"{counts[0]:,} SSC questions  ·  {counts[1]} full mocks"
        with patch("reels.fit",wraps=reels.fit) as fitted:
            reels.promo_frame(save_tip=True)
            drawn=[call.args[3] for call in fitted.call_args_list]
            self.assertIn(label,drawn)
            self.assertIn("Free full mock tests",drawn)
            self.assertIn("Daily study streak · weekly activity",drawn)
            self.assertIn("Accuracy · performance · mock history",drawn)
            self.assertIn("Follow for free daily practice.",drawn)
        with tempfile.TemporaryDirectory() as directory:
            p=Path(directory)/"source-index.json"
            p.write_text(json.dumps({"schema":1,"exam":"nursing","expectedCounts":{"questionCount":40000}}))
            self.assertIsNone(render.published_ssc_counts(p))
            self.assertIsNone(render.published_ssc_counts(p.with_name("absent.json")))
        with patch("reels.published_ssc_counts",return_value=None),patch("reels.fit",wraps=reels.fit) as fitted:
            reels.promo_frame()
            self.assertIn("Free MCQs & full mock tests",[call.args[3] for call in fitted.call_args_list])

    def test_detailed_caption_only_revealed_answers_and_length(self):
        day=dt.date(2026,12,29)
        for i in range(28):
            d=day+dt.timedelta(days=i)
            for hour,kind in slots_for(d).items():
                qs=choose(hour,d,set())
                fmt=format_for(hour,d)
                cap=publish.caption_for(qs,hour,d)
                if kind=="mcq_reel":
                    cap=reels.reel_caption(qs,kind)
                    self.assertNotIn(qs[1].explanation,cap)
                    self.assertNotIn(qs[1].tip,cap)
                    self.assertNotIn("Q2 answer:",cap)
                    revealed=qs[:1]
                elif kind=="concept_reel":
                    cap=reels.reel_caption(qs,kind)
                    revealed=qs
                else:
                    revealed=qs if fmt in ("concept_carousel","formula_carousel") or fmt=="carousel" and render.formula_mode(qs) else qs[:2]
                if kind=="carousel" and (fmt=="mcq_carousel" or fmt=="carousel" and not render.formula_mode(qs)):
                    notes=render.revealed_answer_notes(revealed,qs[2])
                    self.assertTrue(render.does_not_disclose(notes,qs[2]))
                    self.assertNotIn('Q3 answer:',cap)
                    self.assertIn(notes,cap)
                else:
                    for q in revealed:
                        self.assertIn(q.tip,cap)
                        if q.calculation:
                            for step in q.calculation:self.assertIn(step,cap)
                        else:self.assertIn(q.explanation,cap)
                self.assertLessEqual(len(cap),2200)
        for command in manual_content.COUNTS:
            qs=manual_content.select(command,"caption-regression-"+command,[],[])
            cap=manual_content.manual_caption(qs,command)
            self.assertLessEqual(len(cap),2200)

    @patch("bank.FIVE_REELS_CUTOVER", dt.date(2099,1,1))
    def test_historical_schedule_exact_four_reels_and_two_distinct_carousels(self):
        found=set()
        for offset in range(32):
            day=SCHEDULE_CUTOVER+dt.timedelta(days=offset)
            formats={h:format_for(h,day) for h in slots_for(day)}
            self.assertEqual([h for h,k in slots_for(day).items() if k!="carousel"],[6,18,20,22])
            self.assertIn(formats[10],("concept_carousel","formula_carousel"))
            self.assertEqual(formats[14],"mcq_carousel")
            self.assertEqual(set(subject_for(h,day) for h in (6,10,14,18)),set(SUBJECTS))
            self.assertIn(subject_for(20,day),("Quantitative aptitude","Reasoning"))
            for h in (10,14):
                fmt=formats[h]
                if fmt in found:continue
                qs=choose(h,day,set())
                images=publish.renderer_for(h,day)(qs)
                self.assertEqual(len(images),6)
                self.assertTrue(all(im.size==(1080,1350) for im in images))
                cap=publish.caption_for(qs,h,day)
                if h==10:self.assertNotIn("Comment your answer to Question 3",cap)
                else:
                    self.assertIn("Comment your answer to Question 3",cap)
                    self.assertNotIn("Q3 answer:",cap)
                found.add(fmt)
        self.assertEqual(found,{"concept_carousel","formula_carousel","mcq_carousel"})

    def test_five_reels_and_one_concept_carousel(self):
        from bank import FIVE_REELS_CUTOVER
        for offset in range(32):
            day=FIVE_REELS_CUTOVER+dt.timedelta(days=offset)
            formats={h:format_for(h,day) for h in slots_for(day)}
            self.assertEqual([h for h,k in slots_for(day).items() if k!="carousel"],[6,14,18,20,22])
            self.assertIn(formats[10],("concept_carousel","formula_carousel"))
            self.assertEqual(formats[14],"mcq_reel")
            self.assertEqual(set(subject_for(h,day) for h in (6,10,14,18)),set(SUBJECTS))
            self.assertIn(subject_for(20,day),("Quantitative aptitude","Reasoning"))
            qs=choose(14,day,set())
            self.assertEqual(len(qs),2)
            self.assertNotIn(qs[1].explanation,publish.caption_for(qs,14,day))
        day=SCHEDULE_CUTOVER
        self.assertEqual(format_for(14,day),"mcq_carousel")
    def test_short_historical_caption_inputs_do_not_reveal_second(self):
        day=dt.date(2026,12,29);qs=choose(18,day,set())
        cap=render.caption(qs,18,day)
        self.assertEqual(cap,reels.reel_caption(qs,"mcq_reel"))
        self.assertNotIn("Q2 answer:",cap)
        self.assertNotIn(qs[1].explanation,cap)
        single=next(iter(indexed_bank().values()))
        self.assertEqual(render.caption([single],22,day),reels.reel_caption([single],"concept_reel"))

    def test_bonus_caption_cross_clue_does_not_cut_checked_explanations(self):
        from dataclasses import replace
        qs=next(choose(6,dt.date(2026,12,25)+dt.timedelta(days=i),set()) for i in range(4)
                if not render.formula_mode(choose(6,dt.date(2026,12,25)+dt.timedelta(days=i),set())))
        first,second,bonus=qs
        # A synthetic phrase allows isolated coverage without changing real content.
        bonus=replace(bonus,options=("Unique mock clue","One","Two","Three"),answer="A")
        first=replace(first,explanation="Source reason.",tip="Unique mock clue",calculation=())
        second=replace(second,explanation="The Unique mock clue is the reason.",calculation=())
        notes=render.revealed_answer_notes([first,second],bonus)
        self.assertIn("Source reason.",notes)
        self.assertNotIn("Unique mock clue",notes)
        self.assertNotIn("Q2 answer:",notes)
        self.assertTrue(render.does_not_disclose(notes,bonus))
        self.assertIn("Unique mock clue",render.revealed_answer_notes([first,second]))

    def test_randomized_rotation_balanced_and_retry_deterministic(self):
        day=dt.date(2026,11,28)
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
