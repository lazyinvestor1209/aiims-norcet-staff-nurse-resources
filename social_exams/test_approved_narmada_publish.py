import copy
import datetime as dt
import unittest
from approved_narmada_publish import *

class TestNarmada(unittest.TestCase):
    def setUp(self):
        self.now=dt.datetime(2027,1,2,16,10,tzinfo=dt.timezone.utc)
        self.env={"GITHUB_EVENT_NAME":"issue_comment","GITHUB_REF":"refs/heads/main","GITHUB_REPOSITORY":REPOSITORY,
                  "GITHUB_REPOSITORY_ID":str(REPOSITORY_ID),"GITHUB_RUN_ATTEMPT":"1","GITHUB_ACTOR_ID":str(OWNER_ID),
                  "GITHUB_WORKFLOW_REF":f"{REPOSITORY}/.github/workflows/{WORKFLOW}@refs/heads/main","GITHUB_RUN_ID":"99"}
        owner={"id":OWNER_ID,"login":OWNER}
        self.payload={"action":"created","repository":{"id":REPOSITORY_ID,"full_name":REPOSITORY,"default_branch":"main","owner":owner},
                      "issue":{"number":ISSUE,"locked":True,"state":"open"},"sender":owner,
                      "comment":{"id":1,"user":owner,"author_association":"OWNER","body":COMMAND,
                                 "created_at":"2027-01-02T16:05:00Z","updated_at":"2027-01-02T16:05:00Z"}}
    def test_exact_context(self):
        self.assertEqual(validate_event(self.payload,self.now,self.env),(1,"99","2027-01-02T16:05:00Z"))
    def test_reject_other_commands_and_expiry(self):
        for value in ("reel","quiz","exams-recover 2027-01-02 20","approved-moon-reel-2027-01-01","approved-narmada-reel-2027-01-02-retry2"):
            data=copy.deepcopy(self.payload);data["comment"]["body"]=value
            with self.assertRaises(ValueError):validate_event(data,self.now,self.env)
        with self.assertRaises(ValueError):validate_event(self.payload,self.now+dt.timedelta(hours=4),self.env)
    def test_reject_rerun_wrong_actor_and_branch(self):
        for k,v in (("GITHUB_RUN_ATTEMPT","2"),("GITHUB_ACTOR_ID","5"),("GITHUB_REF","refs/heads/dev")):
            with self.assertRaises(ValueError):validate_event(self.payload,self.now,{**self.env,k:v})
    def test_live_readback(self):
        event=validate_event(self.payload,self.now,self.env)
        comment={**self.payload["comment"],"issue_url":f"https://api.github.com/repos/{REPOSITORY}/issues/{ISSUE}"}
        validate_live(event,comment,self.payload["issue"])
        with self.assertRaises(ValueError):validate_live(event,{**comment,"body":"reel"},self.payload["issue"])
    def test_hold_requires_actual_artifact(self):
        import approved_narmada_publish as p
        from unittest.mock import patch
        with patch.object(p,'APPROVED',False):
            with self.assertRaises(ValueError):p.verify_approved()
        valid={"APPROVED":True,"ASSET_COMMIT":"a"*40,"ASSET_SHA":"b"*64,"ASSET_SIZE":5000,
               "PREVIEW_RUN":"123","QA_RECEIPT_SHA":"c"*64,"SOURCE":"https://example.org/",
               "CAPTION":"AI-generated narration and original educational animation."}
        with patch.multiple(p,**valid):
            p.verify_approved()
            for k,v in (("ASSET_COMMIT",""),("ASSET_SHA",""),("ASSET_SIZE",0),("PREVIEW_RUN",""),("QA_RECEIPT_SHA",""),("SOURCE",""),("CAPTION","")):
                with patch.object(p,k,v):
                    with self.assertRaises(ValueError):p.verify_approved()
        # The URL validator pins bytes and no redirect, not just a filename.
    def test_exact_nominal_key_and_aliases(self):
        self.assertEqual(KEY,"2027-01-02-0600")
        self.assertTrue(slot_empty({"slots":{}}))
        for k in ALIASES:self.assertFalse(slot_empty({"slots":{k:{"status":"published"}}}))
    def test_asset_digest_size_redirect(self):
        import hashlib,io
        from unittest.mock import patch
        import approved_narmada_publish as p
        payload=b"test"
        class Response(io.BytesIO):
            status=200
            headers={"Content-Type":"video/mp4"}
            def geturl(self):return p.ASSET_URL
        class Opener:
            def open(self,req,timeout):return Response(payload)
        with patch.multiple(p,ASSET_SHA=hashlib.sha256(payload).hexdigest(),ASSET_SIZE=len(payload)):
            p.verify_asset(Opener())
            with patch.object(p,"ASSET_SHA","0"*64):
                with self.assertRaises(RuntimeError):p.verify_asset(Opener())
            with patch.object(p,"ASSET_SIZE",3):
                with self.assertRaises(RuntimeError):p.verify_asset(Opener())
    def test_exact_evidence_and_no_unsafe_substitution(self):
        import approved_narmada_publish as p
        from unittest.mock import patch
        qa={"account":"exams","provider_run":p.PREVIEW_RUN,"model":"gemini-3.8-flash-lite-tts","voice_pin":"Kore","calls":1,
           "source_id":p.CONTENT_ID,"transcript_sha256":p.TRANSCRIPT_SHA,"raw_narration_sha256":p.RAW_AUDIO_SHA,
           "original":{"sha256":p.SOURCE_VIDEO_SHA},"actual_visual_reviewed":True,"actual_audio_listened":False,
           "music":False,"asr":{"segments":[{"example":"synthetic fixture only"}]},
           "final":{"sha256":p.ASSET_SHA,"bytes":p.ASSET_SIZE,"decode":"PASS","black_segments":[],"frames":1223,
                    "video":[1080,1920,"h264","30/1","yuv420p"],"audio":["aac","48000",2],"seconds":40.766667}}
        res={"schema":1,"status":"reserved-do-not-replay","preview_only":True,"nominal":p.NOMINAL,"account":"exams",
            "provider_day":"2027-01-01","model":"gemini-3.8-flash-lite-tts","voice":"Kore","calls":1,
            "run_id":p.PREVIEW_RUN,"source_head":p.PREVIEW_HEAD,"source_id":p.CONTENT_ID,"transcript_sha256":p.TRANSCRIPT_SHA,
            "manifest_sha256":p.MANIFEST_SHA,"remaining_verified":False}
        with patch.object(p,"pinned_json",side_effect=[qa,res]):p.verify_review_evidence(None)
        with patch.object(p,"pinned_json",side_effect=[dict(qa,actual_audio_listened=True),res]):
            with self.assertRaises(RuntimeError):p.verify_review_evidence(None)
        with patch.object(p,"pinned_json",side_effect=[qa,dict(res,calls=2)]):
            with self.assertRaises(RuntimeError):p.verify_review_evidence(None)
        with patch.object(p,"pinned_json",side_effect=[qa,dict(res,run_id="0")]):
            with self.assertRaises(RuntimeError):p.verify_review_evidence(None)
    def test_actual_publisher_runtime_import(self):
        # Run under /usr/bin/python3 with exactly the live apt dependencies;
        # import executes approved_template.LOGO=make_logo(), catching missing
        # Inkscape before any provider or ledger activity.
        import publish as p
        self.assertEqual(p.EXACT_EXAMS_ID,"17841476010893269")
        self.assertTrue(callable(p.State) and callable(p.ExamsMeta) and callable(p.verify_account))
    def test_label_and_exact_asset_no_fallback(self):
        class API:
            def call(self,path,body,post):
                assert path=="1/media" and post is True and body["video_url"]==ASSET_URL and body["is_ai_generated"]=="true"
                return {"id":"123"}
            def wait_ready(self,cid):assert cid=="123"
        self.assertEqual(create_container(API(),"1"),"123")
        class Denied(API):
            def call(self,*args):raise RuntimeError("label denied")
        with self.assertRaises(RuntimeError):create_container(Denied(),"1")

if __name__=="__main__":unittest.main()
