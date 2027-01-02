import copy,datetime as dt,hashlib,json,unittest
from dataclasses import replace
from approved_nursing_pulseox_publish import *
class TestPulseox(unittest.TestCase):
    def setUp(self):
        self.now=dt.datetime(2027,1,2,2,0,tzinfo=dt.timezone.utc)
        self.env={"GITHUB_EVENT_NAME":"issue_comment","GITHUB_REF":"refs/heads/main","GITHUB_REPOSITORY":REPOSITORY,"GITHUB_REPOSITORY_ID":str(REPOSITORY_ID),"GITHUB_RUN_ATTEMPT":"1","GITHUB_ACTOR_ID":str(OWNER_ID),"GITHUB_WORKFLOW_REF":f"{REPOSITORY}/.github/workflows/{WORKFLOW}@refs/heads/main","GITHUB_RUN_ID":"99"}
        owner={"id":OWNER_ID,"login":OWNER};stamp="2027-01-02T01:55:00Z";self.payload={"action":"created","repository":{"id":REPOSITORY_ID,"full_name":REPOSITORY,"default_branch":"main","owner":owner},"issue":{"number":ISSUE,"locked":True,"state":"open"},"sender":owner,"comment":{"id":10,"user":owner,"author_association":"OWNER","body":COMMAND,"created_at":stamp,"updated_at":stamp}}
        self.spec=AssetSpec(True,"a"*40,"b"*64,1234,"c"*64,"d"*64,"e"*64,"f"*64,"1"*64,"2"*40,"3"*64,"4"*40,"12345",1080,1920,55_000,1650)
        self.preview={"account":"nursing","nominal":NOMINAL,"source_id":SOURCE_ID,"transcript_sha256":TRANSCRIPT_SHA,"source_file_sha256":SOURCE_PINS,"video_sha256":self.spec.preview_video_sha256,"audio_sha256":self.spec.raw_audio_sha256,"model":MODEL,"voice":VOICE,"requests":1,"run_id":self.spec.preview_run_id,"source_head":self.spec.preview_head,"provider_day":PROVIDER_DAY,"owner_comment_id":321,"project_sha256":PROJECT_SHA,"concept_50_60_target_met":True,"seconds":55,"delivery_fps":30,"complete_mcq":False}
        self.qa={"schema":1,"account":"nursing","nominal":NOMINAL,"source_id":SOURCE_ID,"transcript_sha256":TRANSCRIPT_SHA,"video_sha256":self.spec.sha256,"preview_video_sha256":self.spec.preview_video_sha256,"preview_receipt_sha256":self.spec.preview_receipt_sha256,"audio_sha256":self.spec.raw_audio_sha256,"attribution_sha256":self.spec.attribution_sha256,"width":1080,"height":1920,"duration_ms":55_000,"frames":1650,"model":MODEL,"voice":VOICE,"actual_audio_listened":True,"actual_visual_reviewed":True,"source_accuracy_verified":True,"original_3d_verified":True,"ai_disclosure_visible":True,"full_decode_verified":True,"approved_exact_media":True,"audio_peak_dbfs":-3.0}
        self.res={"schema":1,"status":"reserved-do-not-replay","preview_only":True,"nominal":NOMINAL,"account":"nursing","provider_day":PROVIDER_DAY,"model":MODEL,"voice":VOICE,"calls":1,"run_id":self.spec.preview_run_id,"owner_comment_id":321,"source_head":self.spec.preview_head,"source_id":SOURCE_ID,"transcript_sha256":TRANSCRIPT_SHA,"project_sha256":PROJECT_SHA}
    def test_held_and_incomplete_pin_fail_closed(self):
        if REVIEWED.enabled:validate_asset_spec(REVIEWED)
        else:
            with self.assertRaises(ValueError):validate_asset_spec(REVIEWED)
        for changes in ({"enabled":False},{"commit":"bad"},{"sha256":""},{"qa_receipt_sha256":""},{"preview_reservation_commit":""},{"preview_run_id":"bad"},{"raw_audio_sha256":"bad"},{"frames":1000},{"width":720},{"duration_ms":61000}):
            with self.assertRaises(ValueError):validate_asset_spec(replace(self.spec,**changes))
        self.assertTrue(asset_url(self.spec).endswith("/"+"a"*40+"/reel.mp4"))
    def test_exact_locked_owner_route(self):self.assertEqual(validate_event(self.payload,self.now,self.env),(10,"99","2027-01-02T01:55:00Z"))
    def test_no_other_command_attempt_date_or_actor(self):
        for key,value in (("GITHUB_ACTOR_ID","123"),("GITHUB_RUN_ATTEMPT","2"),("GITHUB_REF","refs/heads/test"),("GITHUB_EVENT_NAME","schedule")):
            with self.assertRaises(ValueError):validate_event(self.payload,self.now,{**self.env,key:value})
        for cmd in ("reel","quiz","reel-recover 2027-01-02 06","approved-heart-flow-hindi-reel-2027-01-01",COMMAND+"-retry1"):
            bad=copy.deepcopy(self.payload);bad["comment"]["body"]=cmd
            with self.assertRaises(ValueError):validate_event(bad,self.now,self.env)
        for now in (self.now+dt.timedelta(days=1),self.now+dt.timedelta(hours=2),dt.datetime(2027,1,2,0,20,tzinfo=dt.timezone.utc)):
            with self.assertRaises(ValueError):validate_event(self.payload,now,self.env)
    def test_live_recheck_no_edit(self):
        event=validate_event(self.payload,self.now,self.env);comment={**self.payload["comment"],"issue_url":f"https://api.github.com/repos/{REPOSITORY}/issues/{ISSUE}"};validate_live(event,comment,self.payload["issue"])
        with self.assertRaises(ValueError):validate_live(event,{**comment,"body":"reel"},self.payload["issue"])
    def test_exact_disclosure_container_no_fallback(self):
        class API:
            calls=0
            def call(s,path,body,post):s.calls+=1;assert path=="1/media" and post is True and body["video_url"]==asset_url(self.spec) and body["is_ai_generated"]=="true";return {"id":"123"}
            def wait_ready(s,cid):assert cid=="123"
        self.assertEqual(create_container(API(),"1",self.spec),"123")
        class Denied(API):
            def call(s,*args):s.calls+=1;raise RuntimeError("label denied")
        bad=Denied()
        with self.assertRaises(RuntimeError):create_container(bad,"1",self.spec)
        self.assertEqual(bad.calls,1)
    def test_preview_receipt_exact_kore_one_call_and_source(self):
        self.assertEqual(validate_preview_receipt(self.preview,self.spec),self.preview)
        for k,v in [("requests",2),("voice","other"),("model","other"),("source_id","wrong"),("audio_sha256","wrong"),("project_sha256","f"*64),("nominal","wrong"),("source_file_sha256",{}),("source_head","bad")]:
            with self.assertRaises(RuntimeError):validate_preview_receipt({**self.preview,k:v},self.spec)
    def test_actual_audio_visual_qa_required_and_exact(self):
        validate_qa_receipt(self.qa,self.spec)
        for k,v in [("actual_audio_listened",False),("actual_visual_reviewed",False),("original_3d_verified",False),("source_accuracy_verified",False),("ai_disclosure_visible",False),("full_decode_verified",False),("approved_exact_media",False),("audio_peak_dbfs",0),("video_sha256","different"),("preview_receipt_sha256","different"),("frames",1500)]:
            with self.assertRaises(RuntimeError):validate_qa_receipt({**self.qa,k:v},self.spec)
    def test_exact_short_only_not_general_or_false_listening(self):
        spec=replace(self.spec,preview_run_id="53230985765",preview_head="e4653b4a4b2235c4efe0c1c2e9cdb61dae1f3210",preview_video_sha256="0ff31a9b20f580ec1d245e3b082bf3ff0d045c5eb0d791337a28ce6d7b58d815",raw_audio_sha256="2a6571f8c8b941759fc0af4880fe74dc416cafc26abcb661ae838573f24a448e",sha256="255eacad45bde343583d34a8f49a3e60508c3bfe3da871479a61665ffa5bf5fc",duration_ms=46367,frames=1391)
        validate_asset_spec(spec)
        for v in (replace(spec,sha256="a"*64),replace(spec,preview_run_id="999"),replace(spec,frames=1390)):
            with self.assertRaises(ValueError):validate_asset_spec(v)
        preview={**self.preview,"run_id":spec.preview_run_id,"source_head":spec.preview_head,"audio_sha256":spec.raw_audio_sha256,"video_sha256":spec.preview_video_sha256,"concept_50_60_target_met":False,"seconds":46.36666666666667,"actual_voice_seconds":46.36}
        validate_preview_receipt(preview,spec)
        with self.assertRaises(RuntimeError):validate_preview_receipt({**preview,"concept_50_60_target_met":True},spec)
        qa={**self.qa,"video_sha256":spec.sha256,"preview_video_sha256":spec.preview_video_sha256,"audio_sha256":spec.raw_audio_sha256,"duration_ms":46367,"frames":1391,"actual_audio_listened":False,"audio_review_mode":"offline ASR and objective audio QA; subjective listening not performed","offline_asr_verified":True,"concept_50_60_target_met":False}
        validate_qa_receipt(qa,spec)
        for k,v in (("offline_asr_verified",False),("audio_review_mode","unknown"),("concept_50_60_target_met",True)):
            with self.assertRaises(RuntimeError):validate_qa_receipt({**qa,k:v},spec)
    def test_preview_reservation_binding(self):
        validate_preview_reservation(self.res,self.preview,self.spec)
        for k,v in [("calls",2),("run_id","different"),("owner_comment_id",999),("nominal","different"),("source_id","different"),("voice","different"),("preview_only",False)]:
            with self.assertRaises(RuntimeError):validate_preview_reservation({**self.res,k:v},self.preview,self.spec)
    def test_pinned_receipt_hash_no_redirect(self):
        raw=b"source evidence";expected=f"https://raw.githubusercontent.com/{REPOSITORY}/{self.spec.commit}/SOURCE-ATTRIBUTION.txt"
        class Response:
            status=200
            def __enter__(s):return s
            def __exit__(s,*args):pass
            def geturl(s):return expected
            def read(s,n):return raw
        class Opener:
            def open(s,req,timeout):assert req.full_url==expected;return Response()
        self.assertEqual(read_pinned(Opener(),self.spec.commit,"SOURCE-ATTRIBUTION.txt",hashlib.sha256(raw).hexdigest()),raw)
        with self.assertRaises(RuntimeError):read_pinned(Opener(),self.spec.commit,"SOURCE-ATTRIBUTION.txt","f"*64)
    def test_nominal_alias_and_uncertain_duplicate_blocks(self):
        ledger={"version":1,"slots":{}};self.assertTrue(clean_or_duplicate(ledger,self.spec,lambda _:False))
        for k in ALIASES:
            ledger["slots"]={k:{"status":"publishing"}};self.assertFalse(clean_or_duplicate(ledger,self.spec,lambda _:False))
        ledger["slots"]={k:{"status":"published"} for k in ALIASES}
        with self.assertRaises(RuntimeError):clean_or_duplicate(ledger,self.spec,lambda _:False)
        for e in [{"status":"reserved"},{"status":"published","approved_asset_sha256":self.spec.sha256},{"status":"published","concept_reel_id":LESSON_ID},{"status":"published","source_id":SOURCE_ID}]:
            ledger["slots"]={"other":e}
            with self.assertRaises(RuntimeError):clean_or_duplicate(ledger,self.spec,lambda _:False)
        self.assertEqual(KEY,"reel-2027-01-02-06");self.assertNotIn("manual",KEY)
    def test_source_caption_correct_and_non_diagnostic(self):
        for x in (SOURCE,NIH_SOURCE,"AI-generated narration","original educational 3D","not a real device or diagnostic demonstration"):self.assertIn(x,CAPTION)
        self.assertLess(len(CAPTION),2200)
    def test_strict_receipt_duplicate_nonfinite_rejected(self):
        for raw in [b'{"x":1,"x":2}',b'{"x":NaN}']:
            with self.assertRaises(ValueError):strict_json(raw)
    def test_preview_ref_drift_fails_closed(self):
        class Git:
            ROOT='fixture';reply=self.spec.preview_reservation_commit+'\t'+PREVIEW_REF
            def run_git(s,*args):return s.reply
        g=Git();check_preview_ref(g,self.spec);g.reply=''
        with self.assertRaises(RuntimeError):check_preview_ref(g,self.spec)
if __name__=='__main__':unittest.main()
