import copy
import datetime as dt
from dataclasses import replace
import unittest
from approved_nursing_heart_publish import *

class TestHeart(unittest.TestCase):
    def setUp(self):
        self.now=dt.datetime(2027,1,1,16,20,tzinfo=dt.timezone.utc)
        self.env={"GITHUB_EVENT_NAME":"issue_comment","GITHUB_REF":"refs/heads/main","GITHUB_REPOSITORY":REPOSITORY,
                  "GITHUB_REPOSITORY_ID":str(REPOSITORY_ID),"GITHUB_RUN_ATTEMPT":"1","GITHUB_ACTOR_ID":str(OWNER_ID),
                  "GITHUB_WORKFLOW_REF":f"{REPOSITORY}/.github/workflows/{WORKFLOW}@refs/heads/main","GITHUB_RUN_ID":"99"}
        owner={"id":OWNER_ID,"login":OWNER}
        self.payload={"action":"created","repository":{"id":REPOSITORY_ID,"full_name":REPOSITORY,"default_branch":"main","owner":owner},
                      "issue":{"number":ISSUE,"locked":True,"state":"open"},"sender":owner,
                      "comment":{"id":10,"user":owner,"author_association":"OWNER","body":COMMAND,
                                 "created_at":"2027-01-01T16:15:00Z","updated_at":"2027-01-01T16:15:00Z"}}
        self.spec=AssetSpec(True,"a"*40,"b"*64,1234,"c"*64,1080,1920,55_000,"d"*64,1650)
    def test_disabled_or_incomplete_asset_fails_closed(self):
        if REVIEWED.enabled:validate_asset_spec(REVIEWED)
        else:
            with self.assertRaises(ValueError):validate_asset_spec(REVIEWED)
        with self.assertRaises(ValueError):validate_asset_spec(AssetSpec(False,"","",0,"",0,0,0,"",0))
        for changes in ({"enabled":False},{"commit":""},{"sha256":"bad"},{"receipt_sha256":""},{"attribution_sha256":""},{"frames":1000},{"duration_ms":49_999},{"width":540}):
            with self.assertRaises(ValueError):validate_asset_spec(replace(self.spec,**changes))
        self.assertTrue(asset_url(self.spec).endswith("/"+"a"*40+"/reel.mp4"))
    def test_exact_owner_context(self):
        self.assertEqual(validate_event(self.payload,self.now,self.env),(10,"99","2027-01-01T16:15:00Z"))
    def test_reject_wrong_actor_branch_command_and_expiry(self):
        for key,value in (("GITHUB_ACTOR_ID","123"),("GITHUB_RUN_ATTEMPT","2"),("GITHUB_REF","refs/heads/test")):
            with self.assertRaises(ValueError):validate_event(self.payload,self.now,{**self.env,key:value})
        for cmd in ("reel","quiz","reel-recover 2027-01-01 20",COMMAND+"-retry1"):
            bad=copy.deepcopy(self.payload);bad["comment"]["body"]=cmd
            with self.assertRaises(ValueError):validate_event(bad,self.now,self.env)
        with self.assertRaises(ValueError):validate_event(self.payload,self.now+dt.timedelta(hours=2),self.env)
    def test_live_recheck(self):
        event=validate_event(self.payload,self.now,self.env)
        comment={**self.payload["comment"],"issue_url":f"https://api.github.com/repos/{REPOSITORY}/issues/{ISSUE}"}
        validate_live(event,comment,self.payload["issue"])
        with self.assertRaises(ValueError):validate_live(event,{**comment,"body":"reel"},self.payload["issue"])
    def test_exact_label_and_no_fallback(self):
        spec=self.spec
        class API:
            def call(self,path,body,post):
                assert path=="1/media" and post is True and body["video_url"]==asset_url(spec) and body["is_ai_generated"]=="true"
                return {"id":"123"}
            def wait_ready(self,cid):assert cid=="123"
        self.assertEqual(create_container(API(),"1",spec),"123")
        class Denied(API):
            def call(self,*args):raise RuntimeError("label denied")
        with self.assertRaises(RuntimeError):create_container(Denied(),"1",spec)
    def test_exact_attribution_readback(self):
        raw=b"licensed combined source attribution"
        spec=replace(self.spec,attribution_sha256=hashlib.sha256(raw).hexdigest())
        expected=f"https://raw.githubusercontent.com/{REPOSITORY}/{spec.commit}/COMBINED-ATTRIBUTION.txt"
        class Response:
            status=200
            def __enter__(self):return self
            def __exit__(self,*args):pass
            def geturl(self):return expected
            def read(self,n):return raw
        class Opener:
            def open(self,req,timeout):
                assert req.full_url==expected
                return Response()
        verify_attribution(Opener(),spec)
        with self.assertRaises(RuntimeError):verify_attribution(Opener(),self.spec)
    def test_attribution_caption_and_exact_pin(self):
        self.assertIn("CC BY 4.0",CAPTION)
        self.assertIn(HRA_SOURCE,CAPTION)
        self.assertIn(HRA_LICENSE,CAPTION)
        self.assertIn(CUTAWAY_SOURCE,CAPTION)
        self.assertIn(CUTAWAY_LICENSE,CAPTION)
        self.assertIn("Volker Wasmut,Patrick Zeilhofer/Tobias Adams/Jochen Schmidt",CAPTION)
        self.assertIn("cropped, looped, muted",CAPTION)
        self.assertLess(len(CAPTION),2200)
        self.assertEqual(REVIEWED.sha256,"22662641923f1897a9c43134e029f7fb75609dd34a2a01d18a05f6b28efbcd19")
        self.assertEqual(REVIEWED.frames,1535)
        validate_asset_spec(REVIEWED)
    def test_ledger_duplicate_and_unknown_hold(self):
        ledger={"version":1,"slots":{}}
        self.assertTrue(clean_or_duplicate(ledger,self.spec,lambda _:False))
        ledger["slots"][KEY]={"status":"publishing"}
        self.assertFalse(clean_or_duplicate(ledger,self.spec,lambda _:False))
        ledger["slots"]={"other":{"status":"reserved"}}
        with self.assertRaises(RuntimeError):clean_or_duplicate(ledger,self.spec,lambda _:False)
        ledger["slots"]={"other":{"status":"published","approved_asset_sha256":self.spec.sha256}}
        with self.assertRaises(RuntimeError):clean_or_duplicate(ledger,self.spec,lambda _:False)
        ledger["slots"]={"other":{"status":"published","concept_reel_id":LESSON_ID}}
        with self.assertRaises(RuntimeError):clean_or_duplicate(ledger,self.spec,lambda _:False)
        ledger["slots"]={}
        with self.assertRaises(RuntimeError):clean_or_duplicate(ledger,self.spec,lambda _:True)

if __name__=="__main__":unittest.main()
