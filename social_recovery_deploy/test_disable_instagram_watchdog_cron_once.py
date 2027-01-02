import datetime as dt,importlib.util,unittest
from pathlib import Path
from unittest import mock
spec=importlib.util.spec_from_file_location("stop",Path(__file__).with_name("disable_instagram_watchdog_cron_once.py"));s=importlib.util.module_from_spec(spec);spec.loader.exec_module(s)
class Fake:
    def __init__(self,crons=None):self.crons=[s.CRON] if crons is None else crons;self.calls=[];self.mode="ok";self.drift=False
    def call(self,m,p,b=None):
        self.calls.append((m,p,b));assert p==s.SCHEDULES
        if m=="PUT":
            assert b==[]
            if self.mode!="not-applied":self.crons=[]
            if self.mode!="ok":raise s.Held("unknown")
            return {"schedules":[]}
        assert m=="GET";return {"schedules":[{"cron":x} for x in self.crons]}
    def puts(self):return [(m,p,b) for m,p,b in self.calls if m=="PUT"]
class Tests(unittest.TestCase):
    def retire(self,fake):
        with mock.patch.object(s,"snapshot",side_effect=lambda cf:{"same":not (cf.drift and not cf.crons)}):return s.retire(fake,lambda:None)
    def test_only_schedule_delete_one_put_and_readback(self):
        f=Fake();r=self.retire(f);self.assertEqual(f.puts(),[("PUT",s.SCHEDULES,[])]);self.assertTrue(r["cronDisabled"]);self.assertEqual(r["scheduleCount"],0);self.assertTrue(r["workerCodeBindingsAndSettingsUnchanged"])
    def test_already_empty_no_write(self):
        f=Fake([]);r=self.retire(f);self.assertTrue(r["cronDisabled"]);self.assertFalse(r["putAttempted"]);self.assertEqual(f.puts(),[])
    def test_unexpected_other_schedule_never_delete(self):
        f=Fake([s.CRON,"0 1 * * *"])
        with self.assertRaisesRegex(s.Held,"unexpected-schedule-inventory"):self.retire(f)
        self.assertEqual(f.puts(),[])
    def test_uncertain_applied_reconciles_only_get(self):
        f=Fake();f.mode="applied";r=self.retire(f);self.assertTrue(r["cronDisabled"]);self.assertFalse(r["putAcknowledged"]);self.assertEqual(len(f.puts()),1)
    def test_uncertain_not_applied_holds_no_retry(self):
        f=Fake();f.mode="not-applied"
        with self.assertRaisesRegex(s.Held,"disable-unconfirmed-no-retry"):self.retire(f)
        self.assertEqual(len(f.puts()),1)
    def test_unrelated_drift_holds_no_retry(self):
        f=Fake();f.drift=True
        with self.assertRaisesRegex(s.Held,"disable-unconfirmed-no-retry"):self.retire(f)
        self.assertEqual(len(f.puts()),1)
    def test_no_other_mutating_endpoint(self):
        c=s.Client("cloudflare","fixture-token",mock.Mock());g=s.Client("github","fixture-token",mock.Mock())
        for m,p,b in (("DELETE",s.WORKER_PATH,None),("PUT",s.SCHEDULES,[{"cron":"evil"}]),("PATCH",s.WORKER_PATH,{}),("POST",s.SCRIPT+"/deployments",{}),("GET","/zones",None)):
            with self.assertRaises(s.Held):c.call(m,p,b)
        with self.assertRaises(s.Held):g.call("POST","/issues/1148/comments",{})
        c.opener.open.assert_not_called();g.opener.open.assert_not_called()
    def test_exact_locked_owner_first_attempt(self):
        who={"id":s.OWNER,"login":"lazyinvestor1209"};now=dt.datetime(2027,1,2,17,0,tzinfo=dt.timezone.utc)
        env={"GITHUB_EVENT_NAME":"issue_comment","GITHUB_REPOSITORY":s.REPO,"GITHUB_REPOSITORY_ID":str(s.REPO_ID),"GITHUB_REPOSITORY_OWNER_ID":str(s.OWNER),"GITHUB_ACTOR":who["login"],"GITHUB_ACTOR_ID":str(s.OWNER),"GITHUB_TRIGGERING_ACTOR":who["login"],"GITHUB_REF":"refs/heads/main","GITHUB_RUN_ATTEMPT":"1","GITHUB_WORKFLOW_REF":s.REPO+"/"+s.WORKFLOW+"@refs/heads/main","GITHUB_SHA":"a"*40}
        event={"action":"created","repository":{"id":s.REPO_ID,"full_name":s.REPO,"owner":who,"default_branch":"main"},"sender":who,"issue":{"number":s.ISSUE,"id":s.ISSUE_ID,"locked":True,"state":"open","user":who},"comment":{"id":7,"user":who,"author_association":"OWNER","body":s.COMMAND,"created_at":"2027-01-02T16:59:59Z","updated_at":"2027-01-02T16:59:59Z"}}
        self.assertEqual(s.gate(env,event,now)["id"],7)
        for k in env:
            with self.assertRaises(s.Held):s.gate({**env,k:"wrong"},event,now)
        with self.assertRaises(s.Held):s.gate(env,{**event,"comment":{**event["comment"],"body":"other"}},now)
if __name__=="__main__":unittest.main()
