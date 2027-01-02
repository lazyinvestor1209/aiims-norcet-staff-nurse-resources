import datetime as dt,hashlib,json,tempfile,unittest,subprocess,wave
from pathlib import Path
from social_pipeline import recurring_voice_continuation as c,recurring_voice_media as m,recurring_source_release as s
from social_pipeline.remote_slot_journal import Journal,Slot,Held,encode,STAGES
from social_pipeline.test_remote_slot_journal import FakeGit
from social_voice.test_narration import FakeOpener,make_wav,response
from social_voice.expressive_kore import build_review_payload
class Test(unittest.TestCase):
    def setUp(self):
        self.clock=dt.datetime(2027,1,3,13,45,tzinfo=c.UTC);self.slot=Slot("nursing","2027-01-03",19,"a"*64,"b"*64,"c"*64,"d"*40)
        self.text="क्या आप इसको जानते हैं? यह बात याद रखो।";h=lambda x:hashlib.sha256(x.encode()).hexdigest()
        self.key="fixture-only-key";self.a={"account":"nursing","day":self.slot.day,"hour":19,"provider_day":self.clock.astimezone(c.PT).date().isoformat(),"source_id":"fixture-source",
          "transcript_sha256":h(self.text),"project_sha256":"e"*64,"key_hint_sha256":h(self.key[-4:]),"model_lock_sha256":"f"*64,"owner_approval_sha256":"a"*64,
          "checked_at":self.clock.isoformat(),"expires_at":(self.clock+dt.timedelta(hours=1)).isoformat(),"free_tier":True,"remaining":"unknown","owner_one_attempt_unknown_quota":True,"style":"proven","expressive_request_sha256":None}
        self.sa={"files":{k:"a"*64 for k in c.VOICE_FILES}}
    def test_null_and_current_project_day_key(self):
        with self.assertRaisesRegex(Held,"VOICE_PREVIEW_DISABLED"):c.admission({"schema":1,"admission":None},self.sa,self.slot,self.clock)
        self.assertEqual(c.admission({"schema":1,"admission":self.a},self.sa,self.slot,self.clock),self.a)
        key,commit=c.bind_key(" "+self.key+" ",self.a,self.slot,"100");self.assertEqual(key,self.key)
        with self.assertRaisesRegex(Held,"HINT_MISMATCH"):c.bind_key("other",self.a,self.slot,"100")
        self.assertNotEqual(c.bind_key(self.key,self.a,self.slot,"101")[1],commit)
        with self.assertRaises(Held):c.admission({"schema":1,"admission":self.a},self.sa,self.slot,self.clock+dt.timedelta(days=1))
    def test_remote_one_preview_per_project_day(self):
        g=FakeGit();j=Journal(g)
        b={"slot":self.slot.value,"run_id":"100","source_id":"fixture-source","transcript_sha256":self.a["transcript_sha256"],"template_sha256":"a"*64,"request_id":"b"*32,"actual_voice":False,"publication_authorized":False}
        sd=c.descriptor("100","200","bundle.json",encode(b));s.commit_source_prefix(j,self.slot,b,sd,"a"*32)
        _,commitment=c.bind_key(self.key,self.a,self.slot,"100")
        res=c.reserve(j,g,self.slot,self.a,b,sd,"100",commitment);rd=c.descriptor("100","201","reservation.json",encode(res))
        permit=c.promote(j,g,self.slot,res,rd);c.verify_effect(j,g,self.slot,self.a,res,permit,rd,"100")
        with self.assertRaises(Held):c.reserve(j,g,self.slot,self.a,b,sd,"100",commitment)
        with self.assertRaises(Held):c.verify_effect(j,g,self.slot,self.a,res,permit,rd,"101")
        # Lost provider outcome remains held and never permits another claim.
        tip,row=j.load(self.slot);self.assertEqual(row["status"],"effect_reserved")
        with self.assertRaises(Held):j.claim(self.slot,"b"*32,"voice_generate",tip)
    def test_atomic_invocation_same_run_race_and_lost_ack(self):
        import threading
        from concurrent.futures import ThreadPoolExecutor
        from social_pipeline import recurring_voice_spend as spend
        class AtomicGit(FakeGit):
            def __init__(self):
                super().__init__();self.lock=threading.Lock();self.lost=False
            def create(self,ref,row):
                with self.lock:
                    commit=super().create(ref,row)
                    if self.lost:raise TimeoutError("lost create response")
                    return commit
        permit={"tip":"a"*40,"claim":{"nonce":"b"*32}}
        desc=c.descriptor("100","201","reservation.json",b"fixture")
        git=AtomicGit();barrier=threading.Barrier(2)
        def contender():
            barrier.wait(timeout=5)
            try:return spend.consume(git,self.slot,self.a,"100",permit,desc)
            except Held:return None
        with ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(lambda _:contender(),range(2)))
        self.assertEqual(sum(x is not None for x in results),1)
        winner=next(x for x in results if x is not None)
        receipt=spend.validate_handoff(winner,self.slot,self.a,"100",permit,desc)
        self.assertNotIn("capability",receipt)
        spend.verify_consumed_receipt(git,self.slot,self.a,"100",permit,desc,receipt)
        with self.assertRaises(Held):spend.consume(git,self.slot,self.a,"100",permit,desc)
        lost=AtomicGit();lost.lost=True
        with self.assertRaisesRegex(Held,"CREATE_UNCONFIRMED"):spend.consume(lost,self.slot,self.a,"100",permit,desc)
        with self.assertRaisesRegex(Held,"ALREADY_CONSUMED"):spend.consume(lost,self.slot,self.a,"100",permit,desc)
    def test_pipe_one_use_and_no_direct_replay(self):
        import os
        from unittest.mock import patch
        from social_pipeline import recurring_voice_spend as spend
        permit={"tip":"a"*40,"claim":{"nonce":"b"*32}}
        desc=c.descriptor("100","201","reservation.json",b"fixture")
        handoff=spend.consume(FakeGit(),self.slot,self.a,"100",permit,desc)
        r,w=os.pipe();os.write(w,encode(handoff));os.close(w)
        duplicate=os.dup(r)
        with patch.dict(os.environ,{"VOICE_CONSUMPTION_FD":str(r)}):
            self.assertEqual(spend.read_handoff(self.slot,self.a,"100",permit,desc)["commit"],handoff["commit"])
        with patch.dict(os.environ,{"VOICE_CONSUMPTION_FD":str(duplicate)}):
            with self.assertRaisesRegex(Held,"HANDOFF_REQUIRED"):spend.read_handoff(self.slot,self.a,"100",permit,desc)
        with patch.dict(os.environ,{},clear=True):
            with self.assertRaisesRegex(Held,"HANDOFF_REQUIRED"):spend.read_handoff(self.slot,self.a,"100",permit,desc)
    def test_proven_and_expressive_one_call_no_retry(self):
        manifest={"transcript":self.text,"category":"nursing_concept"}
        for style in ("proven","expressive"):
            a={**self.a,"style":style}
            if style=="expressive":a["expressive_request_sha256"]=build_review_payload(self.text,expected_transcript_sha256=a["transcript_sha256"],language="en_hi",mode="concept").request_sha256
            events=[];opener=FakeOpener([response(make_wav(4))],events)
            raw=m.one_call(self.key,a,manifest,lambda n:events.append(("reserve",n)) or True,opener=opener)
            self.assertTrue(raw.startswith(b"RIFF"));self.assertEqual(events,[("reserve",1),"request"])
            payload=json.loads(opener.requests[0].data);self.assertEqual(payload["generation_config"]["speech_config"],[{"voice":"Kore"}]);self.assertEqual(payload["input"][0]["content"][0]["text"],self.text)
            denied=FakeOpener([],[])
            with self.assertRaises(m.voice.VoiceError):m.one_call(self.key,a,manifest,lambda n:False,opener=denied)
            self.assertEqual(denied.requests,[])
        import urllib.error
        op=FakeOpener([urllib.error.HTTPError("https://example.invalid",429,"quota",{},None)],[])
        with self.assertRaisesRegex(m.voice.VoiceError,"VOICE_QUOTA_EXHAUSTED"):m.one_call(self.key,self.a,manifest,lambda n:True,opener=op)
        self.assertEqual(len(op.requests),1)
    def test_scene_mix_preserves_real_video_stream(self):
        with tempfile.TemporaryDirectory() as d:
            work=Path(d)/"work";work.mkdir();final=Path(d)/"final";final.mkdir()
            (work/"voice-48k.wav").write_bytes(make_wav(2,rate=48000))
            subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i","color=size=720x1280:rate=24:color=navy","-i",str(work/"voice-48k.wav"),"-t","2","-c:v","libx264","-threads","2","-c:a","aac",str(work/"narrated-native-REVIEW.mp4")],check=True,timeout=60)
            receipt=m.stronger_mix(work,final,{"sections":[{"title":"Hook"},{"title":"Contrast reveal"}]},{"frames":48,"fps":24,"seconds":2,"scene_starts":[0,24],"native_dimensions":[720,1280],"quality_warnings":[]})
            self.assertTrue(receipt["native_video_stream_unchanged"]);self.assertTrue(receipt["decoded_full"]);self.assertEqual(len(receipt["sound_cues"]),2)
            self.assertFalse(receipt["publication_authorized"])
if __name__=="__main__":unittest.main()
