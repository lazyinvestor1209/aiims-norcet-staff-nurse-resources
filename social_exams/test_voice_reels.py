"""Offline only: no real Gemini key, no Meta requests."""
import datetime as dt
import random
import unittest
from unittest.mock import Mock,patch
from contextlib import ExitStack
from types import SimpleNamespace
import os
import publish as p
from bank import quality_bank, quiz_pair_distinct
from quality import variant, accepted
from voice_reels import (reserve_voice_attempt, validate_voice_attempts, voice_enabled, voice_required, require_voice_epoch,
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
        from bank import THREE_REELS_CUTOVER
        cutover=dt.datetime.combine(THREE_REELS_CUTOVER,dt.time(),p.TZ)
        before=cutover-dt.timedelta(seconds=1)
        api=Mock(base="https://graph.facebook.com/v27.0/")
        env={"EXAMS_VOICE_ENABLED":"true","EXAMS_VOICE_FREE_TIER_VERIFIED":"true","EXAMS_VOICE_PROJECT_ISOLATED":"true","EXAMS_GEMINI_API_KEY":"mock"}
        self.assertFalse(voice_required(before));self.assertFalse(voice_required(cutover))
        with patch("voice_reels.VOICE_RELEASE_DATE",THREE_REELS_CUTOVER):
            self.assertFalse(voice_required(before));self.assertTrue(voice_required(cutover))
        self.assertFalse(voice_enabled({},api,{},now=before))
        self.assertFalse(voice_enabled({},api,env,now=before)) # preconfigured does not activate
        with patch("voice_reels.VOICE_RELEASE_DATE",THREE_REELS_CUTOVER):
            with self.assertRaises(RuntimeError):voice_enabled({},api,{},now=cutover)
        with patch("voice_reels.VOICE_RELEASE_DATE",THREE_REELS_CUTOVER):
            self.assertTrue(voice_enabled({},api,env,now=cutover))
            with self.assertRaises(RuntimeError):voice_enabled({},api,{**env,"EXAMS_VOICE_PROJECT_ISOLATED":"false"},now=cutover)
            self.reserve("2027-01-01-0600",3)
            with self.assertRaises(RuntimeError):voice_enabled(self.data,api,{},now=cutover)
            with self.assertRaises(RuntimeError):voice_enabled(self.data,api,env,now=before)
            require_voice_epoch("mcq_reel",False,before)
            require_voice_epoch("mcq_reel",True,cutover)
            with self.assertRaises(RuntimeError):require_voice_epoch("mcq_reel",False,cutover)
            with self.assertRaises(RuntimeError):require_voice_epoch("mcq_reel",True,before)
            require_voice_epoch("carousel",False,cutover)

    def test_live_silent_reel_straddling_cutover_never_publishes(self):
        from bank import THREE_REELS_CUTOVER
        cutoff=dt.datetime.combine(THREE_REELS_CUTOVER,dt.time(),p.TZ)
        start=cutoff-dt.timedelta(minutes=2);slot=start.date().isoformat()+"-2200"
        actual_datetime=dt.datetime
        for stage in ("render","reservation","hosting","container","intent"):
            with self.subTest(stage=stage):
                data=p.fresh();state=Mock(data=data);api=Mock(verified_username=p.ACCOUNT,base="https://graph.facebook.com/v27.0/")
                qs=[SimpleNamespace(id="fixture",topic=next(iter(p.TOPICS)),evidence=(),fingerprint="fixture-stem")]
                host=Mock(ref="refs/heads/test",commit="a"*40)
                clock=[start]
                class Clock(actual_datetime):
                    @classmethod
                    def now(cls,tz=None):
                        return clock[0].astimezone(tz) if tz else clock[0].replace(tzinfo=None)
                def advance(at,value):
                    if stage==at:clock[0]=cutoff
                    return value
                def save(message):
                    if message.startswith("Reserve Exams slot"):advance("reservation",None)
                    if message.startswith("Record Exams publish intent"):advance("intent",None)
                state.save.side_effect=save
                values={"configured_exams_user_id":Mock(),"current_main":Mock(),"State":Mock(return_value=state),
                        "meta":Mock(return_value=api),"verify_account":Mock(return_value=p.EXACT_EXAMS_ID),
                        "build":Mock(return_value=(qs,[],"caption","reviewed_bank")),
                        "encode":Mock(side_effect=lambda *_:advance("render",{"reel.mp4":"a","cover.jpg":"b"})),
                        "TemporaryReelMedia":Mock(side_effect=lambda *_:advance("hosting",host)),
                        "validate_public_reel":Mock(),"build_reel":Mock(side_effect=lambda *_a,**_kw:advance("container","111")),
                        "render_voice":Mock(),"reserve_voice_attempt":Mock()}
                with ExitStack() as stack:
                    stack.enter_context(patch.object(p.dt,"datetime",Clock))
                    stack.enter_context(patch("voice_reels.VOICE_RELEASE_DATE",THREE_REELS_CUTOVER))
                    stack.enter_context(patch.dict(os.environ,{"EXAMS_VOICE_ENABLED":"true","EXAMS_VOICE_FREE_TIER_VERIFIED":"true","EXAMS_VOICE_PROJECT_ISOLATED":"true","EXAMS_GEMINI_API_KEY":"mock"}))
                    stack.enter_context(patch.object(p.tempfile,"TemporaryDirectory",return_value=SimpleNamespace(name="/tmp/exams-voice-gate",cleanup=lambda:None)))
                    for key,value in values.items():stack.enter_context(patch.object(p,key,value))
                    with self.assertRaisesRegex(RuntimeError,"voice epoch changed"):
                        p.live(authorize_fn=lambda _:(slot,22),trigger="owner_recovery")
                    api.publish.assert_not_called()
                    values["render_voice"].assert_not_called();values["reserve_voice_attempt"].assert_not_called()
                    self.assertNotIn("voice_attempts",data)
                    if stage=="render":
                        self.assertNotIn(slot,data["slots"]);values["TemporaryReelMedia"].assert_not_called()
                    if stage=="reservation":values["TemporaryReelMedia"].assert_not_called()
                    if stage in ("reservation","hosting"):values["build_reel"].assert_not_called()
                    if stage in ("reservation","hosting","container"):self.assertEqual(data["slots"][slot]["status"],"reserved")
                    if stage=="intent":self.assertEqual(data["slots"][slot]["status"],"publishing")
                    # Any existing write-ahead reservation blocks replay;
                    # the unreserved render failure may be reviewed for normal recovery.
                    if stage!="render":
                        p.live(authorize_fn=lambda _:(slot,22),trigger="owner_recovery")
                        api.publish.assert_not_called()

    def test_late_historical_reel_retains_nominal_format_and_uses_current_quality(self):
        from bank import choose,slots_for
        day=dt.date(2026,12,30)
        used=set();stems=set()
        for hour,kind in ((10,"concept_reel"),(18,"mcq_reel")):
            self.assertEqual(slots_for(day)[hour],kind)
            qs=choose(hour,day,used,stems,force_quality=True)
            self.assertTrue(all(accepted(q) and q.id not in used and q.fingerprint not in stems for q in qs))
            self.assertEqual(len(qs),1 if kind=="concept_reel" else 2)
            voice_plan(kind,qs)
            used.update(q.id for q in qs);stems.update(q.fingerprint for q in qs)
        with patch.object(p,"choose",wraps=choose) as selection,patch.dict(os.environ,{"EXAMS_GEMINI_ENABLED":"false"}):
            result=p.build(18,day,set(),preview=True,force_quality=True)
            self.assertTrue(selection.call_args.kwargs["force_quality"])
            self.assertTrue(all(accepted(q) for q in result[0]))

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
