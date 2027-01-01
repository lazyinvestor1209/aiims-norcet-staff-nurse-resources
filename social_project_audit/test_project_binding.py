import copy
import datetime as dt
import hashlib
import unittest
from project_binding import *

class ProjectAuditTest(unittest.TestCase):
    def setUp(self):
        self.now=dt.datetime(2027,1,1,16,20,tzinfo=dt.timezone.utc)
        self.env={"GITHUB_EVENT_NAME":"issue_comment","GITHUB_REF":"refs/heads/main","GITHUB_REPOSITORY":REPOSITORY,
                  "GITHUB_REPOSITORY_ID":str(REPO_ID),"GITHUB_RUN_ATTEMPT":"1","GITHUB_ACTOR_ID":str(OWNER_ID),
                  "GITHUB_WORKFLOW_REF":f"{REPOSITORY}/.github/workflows/{WORKFLOW}@refs/heads/main"}
        owner={"id":OWNER_ID,"login":OWNER}
        self.payload={"action":"created","repository":{"id":REPO_ID,"full_name":REPOSITORY,"default_branch":"main","owner":owner},
                      "issue":{"number":ISSUE,"locked":True,"state":"open"},"sender":owner,
                      "comment":{"id":10,"user":owner,"author_association":"OWNER","body":COMMAND,
                                 "created_at":"2027-01-01T16:15:00Z","updated_at":"2027-01-01T16:15:00Z"}}
    def test_synthetic_project_mapping(self):
        a="AIza"+"a"*31+"ZZ01";b="AIza"+"b"*31+"ZZ02"
        expected={hashlib.sha256(x[-4:].encode()).hexdigest():label for x,label in ((a,"default_project_clear"),(b,"shyatinag_candidate"))}
        self.assertEqual(result(a,b,expected),("default_project_clear","shyatinag_candidate","different"))
        self.assertEqual(result(a,a,expected),("default_project_clear","default_project_clear","same"))
        self.assertEqual(result("",b,expected),("unknown","shyatinag_candidate","unknown"))
        self.assertEqual(result("malformed",b,expected),("unknown","shyatinag_candidate","unknown"))
        self.assertEqual(set(EXPECTED.values()),{"default_project_clear","shyatinag_candidate"})
    def test_exact_owner_event(self):
        self.assertEqual(validate_event(self.payload,self.now,self.env),(10,"2027-01-01T16:15:00Z"))
    def test_reject_old_command_other_actor_rerun_and_branch(self):
        for key,value in (("GITHUB_ACTOR_ID","123"),("GITHUB_RUN_ATTEMPT","2"),("GITHUB_REF","refs/heads/test")):
            with self.assertRaises(ValueError):validate_event(self.payload,self.now,{**self.env,key:value})
        bad=copy.deepcopy(self.payload);bad["comment"]["body"]="reel"
        with self.assertRaises(ValueError):validate_event(bad,self.now,self.env)
        with self.assertRaises(ValueError):validate_event(self.payload,self.now+dt.timedelta(hours=1),self.env)
    def test_live_recheck_rejects_edited_or_unlocked(self):
        event=validate_event(self.payload,self.now,self.env)
        comment={**self.payload["comment"],"issue_url":f"https://api.github.com/repos/{REPOSITORY}/issues/{ISSUE}"}
        validate_live(event,comment,self.payload["issue"])
        with self.assertRaises(ValueError):validate_live(event,{**comment,"body":"reel"},self.payload["issue"])
        with self.assertRaises(ValueError):validate_live(event,comment,{**self.payload["issue"],"locked":False})

if __name__=="__main__":unittest.main()
