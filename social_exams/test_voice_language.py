"""Offline-only verification of owner English→Hindi SSC narration policy."""
from dataclasses import replace
import random
import re
import unittest
from bank import quality_bank, choose_quiz_pair, THREE_REELS_CUTOVER, quiz_pair_distinct
from quality import KEYS, variant
from voice_hindi import hindi_rationale, challenge_safe, reviewed_voice_pair
from voice_hindi_static import STATIC_HI
from voice_reels import question_script,answer_script,voice_plan,spoken,SpeechPhase,CountdownPhase
from social_voice.narration import STYLES,VOICE,MODEL,_validate_transcript

DEVANAGARI=re.compile(r"[\u0900-\u097f]")

class SpokenLanguageTests(unittest.TestCase):
    def test_every_static_anchor_is_exact_source_bound_and_spoken_in_hindi(self):
        bank=quality_bank()
        self.assertEqual(set(bank),set(STATIC_HI))
        for q in bank.values():
            with self.subTest(q=q.id):
                script,lang=question_script(q)
                self.assertEqual(lang,"en")
                self.assertFalse(DEVANAGARI.search(script))
                self.assertIn(spoken(q.stem,"en"),script)
                for i,o in enumerate(q.options):
                    self.assertIn(f"Option {'ABCD'[i]}. {spoken(o,'en').rstrip('.')}.",script)
                answer,alang=answer_script(q)
                self.assertEqual(alang,"hi")
                self.assertIn(spoken(q.correct,"hi"),answer)
                self.assertTrue(DEVANAGARI.search(answer))
                self.assertIn(spoken(hindi_rationale(q),"hi"),answer)
                _validate_transcript(answer,"hi")
                _validate_transcript(script,"en")
                from carousel_lessons import translated_question
                if q.subject=="English":self.assertIsNone(translated_question(q))
        q=bank["quality-history-01"]
        for changed in (replace(q,stem=q.stem+"?"),replace(q,explanation=q.explanation+" Extra."),replace(q,options=(*q.options[:3],"Changed")),replace(q,answer=next(x for x in "ABCD" if x!=q.answer))):
            with self.assertRaises(ValueError):hindi_rationale(changed)
        revised=replace(q,id="revision--"+q.id+"--2027-02-01",revision_of=q.id)
        self.assertEqual(hindi_rationale(q),hindi_rationale(revised))

    def test_every_generated_family_uses_checked_hindi_calculation_or_rule(self):
        patterns=set()
        for topic in KEYS:
            for i in range(100):
                q=variant(topic,random.Random(i));patterns.add(q.quality_pattern)
                script,lang=question_script(q)
                self.assertEqual(lang,"en")
                self.assertFalse(DEVANAGARI.search(script))
                rationale=hindi_rationale(q)
                self.assertTrue(DEVANAGARI.search(rationale))
                if q.calculation:
                    self.assertIn(q.correct.rstrip("%"),rationale)
                ans,lang=answer_script(q)
                self.assertEqual(lang,"hi")
                self.assertIn(spoken(q.correct,"hi"),ans)
                _validate_transcript(ans,"hi")
        self.assertEqual(len(patterns),20)

    def test_cross_language_alias_guard_and_narrated_selection(self):
        bank=quality_bank()
        self.assertFalse(challenge_safe("ऊर्जा।",bank["gk-026"]))
        self.assertFalse(challenge_safe("यहाँ अनुच्छेद 14 लागू है।",bank["gk-polity-3"]))
        self.assertTrue(challenge_safe("सुप्रीम कोर्ट का काम अलग है।",bank["gk-026"]))
        # Every source-selected narrated pair remains safe under its expanded
        # Hindi answer, including English vocabulary with exact English words.
        for hour in (6,16):
            pair=choose_quiz_pair(THREE_REELS_CUTOVER,set(),hour=hour,force_quality=True)
            self.assertTrue(quiz_pair_distinct(*pair))
            self.assertTrue(reviewed_voice_pair(*pair))
            phases=voice_plan("mcq_reel",pair)
            speech=[x for x in phases if isinstance(x,SpeechPhase)]
            self.assertEqual([x.language for x in speech],["en","hi","en"])
            self.assertFalse(DEVANAGARI.search(speech[0].transcript))
            self.assertTrue(DEVANAGARI.search(speech[1].transcript))
            self.assertFalse(DEVANAGARI.search(speech[2].transcript))
            self.assertTrue(challenge_safe(speech[1].transcript,pair[1]))
            self.assertNotIn("correct answer",speech[2].transcript.lower())
            self.assertEqual([len(x.visual_frames) for x in phases if isinstance(x,CountdownPhase)],[15,15])

    def test_concept_is_one_same_voice_call_in_english_then_hindi(self):
        q=quality_bank()["quality-geography-01"]
        phases=voice_plan("concept_reel",(q,))
        speech=[x for x in phases if isinstance(x,SpeechPhase)]
        self.assertEqual(len(speech),1)
        phase=speech[0]
        self.assertEqual(phase.language,"en_hi")
        english,_=question_script(q,concept=True);hindi,_=answer_script(q)
        self.assertEqual(phase.transcript,english+" "+hindi)
        self.assertEqual(len(phase.visual_frames),2)
        self.assertEqual(len(phase.weights),2)
        self.assertFalse(any(isinstance(x,CountdownPhase) for x in phases))
        self.assertIn("Indian English",STYLES["en_hi"])
        self.assertIn("Hindi",STYLES["en_hi"])
        self.assertEqual(VOICE,"Kore")
        self.assertEqual(MODEL,"gemini-3.8-flash-lite-tts")
        _validate_transcript(phase.transcript,"en_hi")

if __name__=="__main__":unittest.main()
