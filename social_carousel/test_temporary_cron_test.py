import copy
import datetime as dt
import unittest
from temporary_cron_test import *

class TemporaryCronTest(unittest.TestCase):
    def setUp(self):
        self.now=NATIVE_START+dt.timedelta(minutes=1)
        self.arm=ARM_CREATED
        self.own={"login":OWNER_LOGIN,"id":OWNER_ID}
        self.issue={"number":ISSUE,"state":"open","locked":True,"user":self.own,"comments":1}
        self.comments=[{"id":ARM_ID,"body":COMMAND,"created_at":self.arm,"updated_at":self.arm,"user":self.own,"author_association":"OWNER"}]
        self.payload={"schedule":CRON}
        self.env={"GITHUB_EVENT_NAME":"schedule","GITHUB_REF":"refs/heads/main","GITHUB_REPOSITORY":REPO,
                  "GITHUB_REPOSITORY_ID":REPO_ID,"GITHUB_REPOSITORY_OWNER_ID":str(OWNER_ID),"GITHUB_RUN_ATTEMPT":"1",
                  "GITHUB_RUN_ID":"123","GITHUB_SHA":"a"*40}
        self.run={"id":123,"event":"schedule","run_attempt":1,"head_sha":"a"*40,"head_branch":"main",
                  "repository":{"id":int(REPO_ID)},"head_repository":{"id":int(REPO_ID)},"created_at":"2026-12-29T03:30:00Z"}
    def check(self,account="nursing"):
        self.env["GITHUB_WORKFLOW_REF"]=REPO+"/"+PATHS[account]+"@refs/heads/main"
        self.run["path"]=PATHS[account]
        return validate(account,self.now,self.env,self.payload,self.issue,self.comments,self.run)
    def test_two_accounts_native_schedule_only(self):
        for account in SLOTS:self.assertTrue(self.check(account))
        self.assertNotEqual(SLOTS["nursing"][0],SLOTS["exams"][0])
        for key,value in [("GITHUB_EVENT_NAME","workflow_dispatch"),("GITHUB_EVENT_NAME","pull_request"),
                  ("GITHUB_EVENT_NAME","push"),("GITHUB_EVENT_NAME","issue_comment"),("GITHUB_RUN_ATTEMPT","2"),
                  ("GITHUB_REPOSITORY_ID","1"),("GITHUB_REF","refs/heads/other")]:
            before=self.env[key];self.env[key]=value
            with self.assertRaises(ValueError):self.check()
            self.env[key]=before
        self.payload["schedule"]="30 0 * * *"
        with self.assertRaises(ValueError):self.check()
    def test_early_run_even_if_delayed(self):
        self.run["created_at"]="2026-12-29T03:29:59Z"
        self.assertFalse(self.check())
    def test_end_and_year(self):
        for now in (END,END+dt.timedelta(days=365),START-dt.timedelta(seconds=1)):
            self.now=now;self.assertFalse(self.check())
    def test_no_arm_repeated_arm_edited_wrong_owner(self):
        original=copy.deepcopy(self.comments)
        self.comments=[];self.issue["comments"]=0;self.assertFalse(self.check())
        self.comments=original+original;self.issue["comments"]=2
        with self.assertRaises(ValueError):self.check()
        self.comments=copy.deepcopy(original);self.issue["comments"]=1
        for key,value in (("updated_at","changed"),("user",{"id":1}),("author_association","MEMBER"),("id",True)):
            before=self.comments[0][key];self.comments[0][key]=value
            with self.assertRaises(ValueError):self.check()
            self.comments[0][key]=before
    def test_actual_run_metadata(self):
        for key,value in (("event","workflow_dispatch"),("run_attempt",2),("head_sha","b"*40),("head_branch","other"),("id",999)):
            before=self.run[key];self.run[key]=value
            with self.assertRaises(ValueError):self.check()
            self.run[key]=before
    def backup(self,account):
        stamp="2026-12-29T03:40:00Z"
        self.now=BACKUP_START+dt.timedelta(minutes=1)
        self.env["GITHUB_EVENT_NAME"]="issue_comment";self.run.update(event="issue_comment",created_at=stamp)
        comment={"id":23456,"body":BACKUP_COMMANDS[account],"created_at":stamp,"updated_at":stamp,
                 "user":self.own,"author_association":"OWNER"}
        self.comments.append(comment);self.issue["comments"]=len(self.comments)
        self.payload={"action":"created","sender":self.own,"comment":copy.deepcopy(comment),
          "issue":copy.deepcopy(self.issue),"repository":{"full_name":REPO,"id":int(REPO_ID),"default_branch":"main","fork":False,"owner":self.own}}
    def test_backup_same_exact_keys_and_separate_accounts(self):
        for account in SLOTS:
            with self.subTest(account=account):
                self.setUp();self.backup(account);self.assertTrue(self.check(account))
                self.assertEqual(SLOTS[account][0],f"2026-12-29-cron-test-{account}")
                other=next(x for x in SLOTS if x!=account)
                with self.assertRaises(ValueError):self.check(other)
    def test_backup_early_expired_replay_owner(self):
        self.backup("nursing")
        stamp="2026-12-29T03:39:59Z"
        for c in (self.comments[-1],self.payload["comment"]):c.update(created_at=stamp,updated_at=stamp)
        self.assertFalse(self.check());self.setUp();self.backup("nursing")
        self.now=BACKUP_START+dt.timedelta(seconds=601);self.assertFalse(self.check())
        self.setUp();self.backup("nursing")
        self.comments.append(copy.deepcopy(self.comments[-1]));self.issue["comments"]=len(self.comments)
        with self.assertRaises(ValueError):self.check()
        self.setUp();self.backup("nursing");self.payload["sender"]={"id":9}
        with self.assertRaises(ValueError):self.check()
        self.setUp();self.backup("nursing");self.payload["action"]="edited"
        with self.assertRaises(ValueError):self.check()
        self.setUp();self.backup("nursing");self.env["GITHUB_RUN_ATTEMPT"]="2"
        with self.assertRaises(ValueError):self.check()
    def test_owner_issue_locked_and_nonpr(self):
        self.issue["locked"]=False
        with self.assertRaises(ValueError):self.check()
        self.issue["locked"]=True;self.issue["pull_request"]={}
        with self.assertRaises(ValueError):self.check()

if __name__=="__main__":unittest.main()
