"""Offline Nursing voice cutover, durable budget, disclosure and actual media fixtures."""
import array
import datetime as dt
import io
import math
from pathlib import Path
import shutil
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock,patch
import wave

from publisher import fresh_state
from fact_bank import load_facts
from daily_reel_preview import distinct_second
from concept_reel_preview import REEL_LESSONS
from reel_test_publisher import build_reel
import nursing_voice as v

UTC=dt.timezone.utc
NOW=dt.datetime(2027,1,1,2,tzinfo=UTC) # Dec 31 Pacific
def trigger(key):
    return SimpleNamespace(slot=key,run_id="111")
def state():
    return SimpleNamespace(data=fresh_state(),save=Mock())
def tone():
    # Synthetic non-speech sample only; no provider credentials or network.
    pcm=array.array("h",(int(6000*math.sin(2*math.pi*330*i/24000)) for i in range(24000*3)))
    with io.BytesIO() as out:
        with wave.open(out,"wb") as w:
            w.setnchannels(1);w.setsampwidth(2);w.setframerate(24000);w.writeframes(pcm.tobytes())
        return out.getvalue()
class FakeClient:
    attempted=0
    def generate_many(self,phases):
        self.attempted=len(phases)
        return tuple(tone() for _ in phases)

class VoiceBudgetTests(unittest.TestCase):
    def test_cutover_uses_actual_ist_day_instead_of_nominal_date(self):
        with patch("schedule_profile.THREE_REELS_CUTOVER",dt.date(2027,1,1),create=True):
            self.assertFalse(v.voice_required(dt.datetime(2026,12,31,18,29,tzinfo=UTC)))
            self.assertTrue(v.voice_required(dt.datetime(2026,12,31,18,30,tzinfo=UTC)))
    def test_requires_explicit_evidence_and_supported_disclosure(self):
        meta=SimpleNamespace(base=v.META_AI_BASE)
        proof={"IG_VOICE_FREE_TIER_VERIFIED":"true","IG_VOICE_PROJECT_ISOLATED":"true"}
        for env in ({}, {"IG_VOICE_FREE_TIER_VERIFIED":"true"}):
            with self.assertRaises(v.VoiceError):v.require_voice_evidence(meta,env)
        with self.assertRaises(v.VoiceError):v.require_voice_evidence(SimpleNamespace(base="https://graph.facebook.com/v25.0/"),proof)
        self.assertIsNone(v.require_voice_evidence(meta,proof))
    def test_actual_pacific_day_and_total_and_repeat_slot(self):
        s=state()
        self.assertTrue(v.reserve_voice_calls(s,trigger("a"),3,NOW))
        self.assertEqual(s.data["voice_attempts"]["a"]["provider_day"],"2026-12-31")
        self.assertFalse(v.reserve_voice_calls(s,trigger("b"),3,NOW+dt.timedelta(seconds=60)))
        self.assertTrue(v.reserve_voice_calls(s,trigger("b"),3,NOW+dt.timedelta(hours=1)))
        self.assertTrue(v.reserve_voice_calls(s,trigger("c"),1,NOW+dt.timedelta(hours=2)))
        self.assertFalse(v.reserve_voice_calls(s,trigger("d"),1,NOW+dt.timedelta(hours=3)))
        self.assertFalse(v.reserve_voice_calls(s,trigger("a"),3,NOW+dt.timedelta(days=1)))
        self.assertTrue(v.reserve_voice_calls(s,trigger("d"),3,NOW+dt.timedelta(days=1)))
        self.assertEqual(s.save.call_count,4)
    def test_nominal_alias_never_reserves_twice(self):
        s=state()
        self.assertTrue(v.reserve_voice_calls(s,trigger("reel-2026-12-31-20"),3,NOW))
        self.assertFalse(v.reserve_voice_calls(s,trigger("2026-12-31-20"),3,NOW+dt.timedelta(days=1)))
        self.assertEqual(s.save.call_count,1)
    def test_owner_event_recheck_precedes_reservation(self):
        s=state();authorize=Mock(side_effect=RuntimeError("authorization changed"))
        proof={"IG_VOICE_FREE_TIER_VERIFIED":"true","IG_VOICE_PROJECT_ISOLATED":"true","GEMINI_API_KEY":"synthetic-test-key"}
        with patch.object(v,"VoiceClient") as client:
            v.narration_client(SimpleNamespace(base=v.META_AI_BASE),s,trigger("a"),authorize=authorize,environ=proof)
            reserve=client.call_args.kwargs["reserve_calls"]
            with self.assertRaises(RuntimeError):reserve(3)
            s.save.assert_not_called()
        authorize.assert_called_once()
    def test_pacific_day_boundary_and_malformed_state_fail_closed(self):
        s=state()
        with self.assertRaises(v.VoiceError):
            v.reserve_voice_calls(s,trigger("a"),3,dt.datetime(2027,1,1,7,45,tzinfo=UTC))
        self.assertEqual(s.save.call_count,0)
        s.data["voice_attempts"]={"bad":{"calls":3}}
        with self.assertRaises(v.VoiceError):v.reserve_voice_calls(s,trigger("a"),3,NOW)
    def test_persist_failure_never_authorizes_provider(self):
        s=state();s.save.side_effect=RuntimeError("none")
        with self.assertRaises(RuntimeError):v.reserve_voice_calls(s,trigger("a"),3,NOW)
    def test_disclosure_parameter_only_for_supported_version(self):
        meta=Mock();meta.base=v.META_AI_BASE
        meta.call.side_effect=[{"id":"123"},{"status_code":"FINISHED"}]
        urls={"reel.mp4":"https://example.invalid/a","cover.jpg":"https://example.invalid/b"}
        self.assertEqual(build_reel(meta,"123",urls,"Caption. "+v.DISCLOSURE+".",ai_generated=True),"123")
        self.assertEqual(meta.call.call_args_list[0].args[1]["is_ai_generated"],"true")
        meta=Mock();meta.base="https://graph.facebook.com/v25.0/"
        with self.assertRaises(RuntimeError):build_reel(meta,"123",urls,v.DISCLOSURE,ai_generated=True)
        meta.call.assert_not_called()

class VoiceVisualTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        facts=load_facts(v.ROOT)
        cls.q=next(x for x in facts if x.id=="fact:neuro-cns")
        cls.second=next(x for x in facts if x.id=="fact:body-unit" and distinct_second(cls.q,x))
    def test_source_exact_scripts_and_second_question_is_not_answered(self):
        phases=v.quiz_plan(self.q,self.second,NOW.date())
        self.assertEqual([type(x) for x in phases],[v.SpeechPhase,v.CountdownPhase,v.SpeechPhase,v.SpeechPhase,v.CountdownPhase,v.HoldPhase])
        self.assertEqual(phases[0].transcript,v.spoken_question(self.q))
        self.assertIn(self.q.explanation,phases[2].transcript)
        self.assertIn(self.q.tip,phases[2].transcript)
        self.assertEqual(phases[3].transcript,v.spoken_question(self.second))
        for choice in self.second.options:self.assertIn(choice.rstrip("."),phases[3].transcript)
        self.assertNotIn(self.second.explanation,phases[3].transcript)
        self.assertEqual(len(phases[1].visual_frames),15)
        self.assertEqual(len(phases[4].visual_frames),15)
        concept=v.concept_plan(REEL_LESSONS[0],NOW.date())
        self.assertEqual(len(concept[0].visual_frames),5)
        for _,_,explain,tip in REEL_LESSONS[0]["cards"]:
            self.assertIn(explain,concept[0].transcript);self.assertIn(tip,concept[0].transcript)
    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),"offline media tools required")
    def test_actual_fixture_quiz_and_verified_boundary_frames(self):
        from daily_reel_preview import daily_caption
        with tempfile.TemporaryDirectory() as td:
            folder=Path(td);client=FakeClient()
            phases=v.quiz_plan(self.q,self.second,NOW.date())
            caption,hashes,narration=v.render_verified(folder,phases,daily_caption(self.q,self.second),client)
            self.assertEqual(client.attempted,3)
            self.assertIn(v.DISCLOSURE,caption)
            self.assertEqual(narration["speech_requests"],3)
            self.assertEqual(narration["phase_seconds"][1],15)
            self.assertEqual(narration["phase_seconds"][4],15)
            self.assertEqual(hashes["reel.mp4"],narration["video_sha256"])

if __name__=="__main__":unittest.main()
