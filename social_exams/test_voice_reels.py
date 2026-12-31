"""Offline only: no real Gemini key, no Meta requests."""
import datetime as dt
import random
import unittest
from unittest.mock import Mock
import publish as p
from bank import quality_bank, quiz_pair_distinct
from quality import variant, accepted
from voice_reels import (reserve_voice_attempt, validate_voice_attempts, voice_enabled,
                         question_script, answer_script, voice_plan, DISCLOSURE,
                         SpeechPhase, CountdownPhase)
from render import does_not_disclose

class VoiceTests(unittest.TestCase):
    def setUp(self):
        self.now=dt.datetime(2027,1,1,10,tzinfo=dt.timezone.utc)
        self.data={}
    def reserve(self,slot,calls,n=0):
        reserve_voice_attempt(self.data,slot,"123",self.now+dt.timedelta(hours=n),calls)
    def test_daily_cap_and_immutable(self):
        self.reserve("2027-01-01-0600",3)
        self.reserve("2027-01-01-1600",3,2)
        self.reserve("2027-01-01-2000",1,4)
        with self.assertRaises(RuntimeError):self.reserve("2027-01-01-2100",1,5)
        with self.assertRaises(RuntimeError):self.reserve("2027-01-01-0600",3,30)
        self.reserve("2027-01-02-0600",3,30)
        self.assertEqual(len(validate_voice_attempts(self.data)),4)
    def test_spacing_reset_and_invalid(self):
        self.reserve("2027-01-01-0600",3)
        with self.assertRaises(RuntimeError):
            reserve_voice_attempt(self.data,"2027-01-01-0601","123",self.now+dt.timedelta(minutes=20),1)
        with self.assertRaises(RuntimeError):
            reserve_voice_attempt(self.data,"2027-01-02-0600","123",dt.datetime(2027,1,2,7,45,tzinfo=dt.timezone.utc),1)
        with self.assertRaises(RuntimeError):validate_voice_attempts({"voice_attempts":None})
    def test_activation_is_explicit_and_no_downgrade(self):
        api=Mock(base="https://graph.facebook.com/v27.0/")
        self.assertFalse(voice_enabled({},api,{}))
        with self.assertRaises(RuntimeError):voice_enabled({},api,{},required=True)
        env={"EXAMS_VOICE_ENABLED":"true","EXAMS_VOICE_FREE_TIER_VERIFIED":"true","EXAMS_VOICE_PROJECT_ISOLATED":"true","EXAMS_GEMINI_API_KEY":"mock"}
        self.assertTrue(voice_enabled({},api,env))
        with self.assertRaises(RuntimeError):voice_enabled({},api,{**env,"EXAMS_VOICE_PROJECT_ISOLATED":"false"})
        self.reserve("2027-01-01-0600",3)
        with self.assertRaises(RuntimeError):voice_enabled(self.data,api,{})
    def test_meta_disclosure_once(self):
        api=Mock(base="https://graph.facebook.com/v27.0/")
        api.call.side_effect=[{"id":"123"},{"status_code":"FINISHED"}]
        urls={"reel.mp4":"video","cover.jpg":"cover"}
        self.assertEqual(p.build_reel(api,"1",urls,DISCLOSURE,narrated=True),"123")
        self.assertEqual(api.call.call_args_list[0].args[1]["is_ai_generated"],"true")
        api.reset_mock();api.base="https://graph.facebook.com/v25.0/"
        with self.assertRaises(RuntimeError):p.build_reel(api,"1",urls,DISCLOSURE,narrated=True)
        api.call.assert_not_called()
    def test_source_scripts_and_quiz_frames(self):
        qs=[q for q in quality_bank().values() if accepted(q)]
        pair=next((a,b) for a in qs for b in qs if quiz_pair_distinct(a,b) and does_not_disclose(question_script(a)[0],b) and does_not_disclose(answer_script(a)[0],b))
        phases=voice_plan("mcq_reel",pair)
        self.assertEqual(sum(isinstance(x,SpeechPhase) for x in phases),3)
        self.assertEqual(sum(isinstance(x,CountdownPhase) for x in phases),2)
        self.assertEqual(len(phases[1].visual_frames),15)
        self.assertEqual(len(phases[4].visual_frames),15)
        self.assertNotIn("correct answer",phases[3].transcript.lower())
        self.assertEqual(len(voice_plan("concept_reel",(pair[0],))),2)
    def test_english_subject_never_translated(self):
        q=next(q for q in quality_bank().values() if q.subject=="English" and accepted(q))
        script,lang=question_script(q)
        self.assertEqual(lang,"en")
        for option in q.options:self.assertIn(option,script)

if __name__=="__main__":unittest.main()
