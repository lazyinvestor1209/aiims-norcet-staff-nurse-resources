"""SSC-only regression: no provider, account, secret or publication required."""
import datetime as dt
import random
import re
from fractions import Fraction
import unittest
from unittest.mock import Mock
from dataclasses import replace
from bank import bank,choose,quality_bank,slots_for,format_for,original_id,quiz_pair_distinct
from quality import QUALITY_CUTOVER,accepted,variant,KEYS
from carousel_lessons import translated_question,carousel_bonus_safe
from ai import prepare,Diagnostic
from manual_content import select

class EditorialQualityTests(unittest.TestCase):
    def test_scheduled_carousel_does_not_activate_reel_quality_bank(self):
        from unittest.mock import patch
        self.assertIsNone(QUALITY_CUTOVER)
        for day in (dt.date(2027,1,1),dt.date(2027,1,2),dt.date(2030,1,2)):
            with patch("bank.quality_bank",side_effect=AssertionError("carousel cannot select upgraded reel bank")):
                self.assertTrue(choose(10,day,set()))
    def test_flagged_legacy_forms_are_excluded_without_rekeying(self):
        by_id={q.id:q for q in bank()}
        for qid in ("math-average-30","math-percent-51","reason-series-12","reason-analogy-10","reason-code-5"):
            self.assertIn(qid,by_id)
            self.assertFalse(accepted(by_id[qid]))
            self.assertNotIn(qid,quality_bank())
    def test_all_new_variants_are_applied_and_bilingual_where_appropriate(self):
        for topic in KEYS:
            patterns=set()
            for i in range(100):
                q=variant(topic,random.Random(i))
                self.assertTrue(accepted(q))
                self.assertEqual(4,len(set(q.options)))
                self.assertTrue(q.evidence)
                patterns.add(q.quality_pattern)
                self.assertGreaterEqual(len(q.explanation),95)
                self.assertEqual(bool(translated_question(q)),q.subject!="English")
                if q.calculation:
                    self.assertEqual(4,len(q.calculation))
                    nums=list(map(int,re.findall(r"\d+",q.stem)))
                    if q.quality_pattern=="percent-change":
                        before,after=nums;expected=Fraction((after-before)*100,before)
                    elif q.quality_pattern=="reverse-discount":
                        rate,price=nums;expected=Fraction(price*100,100-rate)
                    elif q.quality_pattern=="successive-percent":
                        price,rate,drop=nums;expected=Fraction(price*(100+rate)*(100-drop),10000)
                    elif q.quality_pattern=="added-score":
                        n,avg,after=nums;expected=(n+1)*after-n*avg
                    elif q.quality_pattern=="average-correction":
                        n,avg,wrong,right=nums;expected=avg+Fraction(right-wrong,n)
                    elif q.quality_pattern=="weighted-average":
                        a,first,b,second=nums;expected=Fraction(a*first+b*second,a+b)
                    elif q.quality_pattern=="ratio-difference":
                        a,b,diff=nums;expected=Fraction(diff*(a+b),b-a)
                    elif q.quality_pattern=="known-ratio-share":
                        a,b,first=nums;expected=Fraction(first*b,a)
                    elif q.quality_pattern=="reverse-profit":
                        sale,rate=nums;expected=Fraction(sale*100,100+rate)
                    elif q.quality_pattern=="markup-discount":
                        cost,markup,discount=nums;expected=Fraction((100+markup)*(100-discount),100)-100
                    elif q.quality_pattern=="remaining-worker":
                        both,a=nums;expected=1/(Fraction(1,both)-Fraction(1,a))
                    elif q.quality_pattern=="unequal-rates":
                        a,b=nums;expected=Fraction(a*b,a+b)
                    else:self.fail("Unknown reviewed calculation pattern "+q.quality_pattern)
                    self.assertEqual(Fraction(q.correct.rstrip("%")),Fraction(expected),q.stem)
                self.assertFalse(q.stem.startswith(("What is the average of ","What is 20% of ")))
            self.assertGreaterEqual(len(patterns),2,topic)
    def test_quality_gate_fallback_and_no_provider_weakening(self):
        day=dt.date(2027,1,2)
        for hour in slots_for(day):
            qs=choose(hour,day,set(),force_quality=True)
            self.assertTrue(all(accepted(q) for q in qs))
            self.assertEqual(qs,prepare(qs,"",False,lambda q:[])[0])
            client=Mock();client.call.side_effect=Diagnostic("HTTP_SERVER")
            self.assertEqual(qs,prepare(qs,"synthetic",True,lambda q:[],client_factory=lambda _:client)[0])
            if format_for(hour,day)=="mcq_reel":self.assertTrue(quiz_pair_distinct(*qs))
            if format_for(hour,day)=="mcq_carousel":self.assertTrue(carousel_bonus_safe(qs))
    def test_source_specific_concept_and_readable_reviewed_translations(self):
        import reels,render
        from unittest.mock import patch
        q=quality_bank()["quality-history-02"]
        with patch("reels.concept_frame",wraps=reels.concept_frame) as drawn:
            self.assertEqual(56,reels.concept_plan([q]).seconds)
            rendered=[c.args[3] for c in drawn.call_args_list]
            self.assertIn(q.tip,rendered)
            self.assertIn(q.explanation,rendered)
            self.assertNotIn("Connect an event with its date, place or important person.",rendered)
        for q in quality_bank().values():
            if not q.hindi_stem:continue
            with self.subTest(item=q.id):
                self.assertEqual((1080,1920),reels.question_frame(q,15).size)
                self.assertEqual((1080,1920),reels.answer_frame(q).size)
                self.assertEqual((1080,1350),render.question(q,1,1).size)
                self.assertEqual((1080,1350),render.answer(q,1,2).size)
    def test_manual_quality(self):
        for command in ("mcq","concept","visual","quiz","reel"):
            self.assertTrue(all(accepted(q) for q in select(command,"editorial-test-"+command,set(),set())))
    def test_first_month_preserves_ids_dedup_and_slot_counts(self):
        used=set();stems=set();seen={}
        for i in range(35):
            day=dt.date(2027,1,2)+dt.timedelta(days=i)
            from bank import THREE_REELS_CUTOVER
            self.assertEqual(6 if day<THREE_REELS_CUTOVER else 4,len(slots_for(day)))
            for h in slots_for(day):
                qs=choose(h,day,used,stems,seen,force_quality=True)
                self.assertTrue(all(accepted(q) and q.id not in used for q in qs))
                self.assertTrue(all(q.revision_of or q.fingerprint not in stems for q in qs))
                used.update(q.id for q in qs);stems.update(q.fingerprint for q in qs)
                seen.update({original_id(q.id):day for q in qs})
if __name__=="__main__": unittest.main()
