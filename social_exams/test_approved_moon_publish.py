import copy
import datetime as dt
import unittest
from approved_moon_publish import *

class TestMoon(unittest.TestCase):
    def setUp(self):
        self.now=dt.datetime(2027,1,1,16,0,tzinfo=dt.timezone.utc)
        self.env={"GITHUB_EVENT_NAME":"issue_comment","GITHUB_REF":"refs/heads/main","GITHUB_REPOSITORY":REPOSITORY,
                  "GITHUB_REPOSITORY_ID":str(REPOSITORY_ID),"GITHUB_RUN_ATTEMPT":"1","GITHUB_ACTOR_ID":str(OWNER_ID),
                  "GITHUB_WORKFLOW_REF":f"{REPOSITORY}/.github/workflows/{WORKFLOW}@refs/heads/main","GITHUB_RUN_ID":"99"}
        owner={"id":OWNER_ID,"login":OWNER}
        self.payload={"action":"created","repository":{"id":REPOSITORY_ID,"full_name":REPOSITORY,"default_branch":"main","owner":owner},
                      "issue":{"number":ISSUE,"locked":True,"state":"open"},"sender":owner,
                      "comment":{"id":1,"user":owner,"author_association":"OWNER","body":COMMAND,
                                 "created_at":"2027-01-01T15:55:00Z","updated_at":"2027-01-01T15:55:00Z"}}
    def test_exact_context(self):
        self.assertEqual(validate_event(self.payload,self.now,self.env),(1,"99","2027-01-01T15:55:00Z"))
    def test_reject_other_commands_and_expiry(self):
        for value in ("reel","quiz","exams-recover 2027-01-01 20"):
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
