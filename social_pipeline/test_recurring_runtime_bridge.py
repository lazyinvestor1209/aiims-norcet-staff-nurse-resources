import unittest,json,datetime as dt
from dataclasses import asdict,replace
from unittest.mock import patch
from pathlib import Path
from social_pipeline import recurring_runtime_bridge as b,recurring_generation as r
from social_pipeline.remote_slot_journal import Journal,Held
from social_pipeline.test_remote_slot_journal import FakeGit
from social_pipeline.test_recurring_generation import Tests as ExistingFixture,FakePorts
class Bridge(unittest.TestCase):
    def setUp(self):
        fixture=ExistingFixture();fixture.setUp()
        self.intent,self.rel,self.now,self.c=fixture.intent,fixture.rel,fixture.now,fixture.c
        self.event={"repository":{"id":r.REPO_ID,"owner":{"id":r.OWNER_ID},"full_name":b.REPOSITORY},"sender":{"id":r.OWNER_ID},"ref":"main","inputs":{"intent":json.dumps(asdict(self.intent),default=str)}}
        self.env={"GITHUB_EVENT_NAME":"workflow_dispatch","GITHUB_REPOSITORY_ID":str(r.REPO_ID),"GITHUB_REPOSITORY_OWNER_ID":str(r.OWNER_ID),"GITHUB_REPOSITORY":b.REPOSITORY,"GITHUB_REF":"refs/heads/main","GITHUB_RUN_ATTEMPT":"1","GITHUB_RUN_ID":"12345","GITHUB_WORKFLOW_REF":b.REPOSITORY+"/"+b.WORKFLOW+"@refs/heads/main","GITHUB_SHA":self.intent.head}
        _,self.slot,self.run_id,_=b.authorize_event(self.env,self.event,self.rel,self.now)
        self.window=r.ProjectWindow("nursing","a"*64,True,self.now.astimezone(r.PT).date(),(),True,3,True)
        self.journal=Journal(FakeGit());self.vault=b.MemoryArtifacts()
    def test_dispatch_exact(self):
        for bad in ({**self.env,"GITHUB_REPOSITORY_ID":"1"},{**self.env,"GITHUB_REPOSITORY_OWNER_ID":"1"},{**self.env,"GITHUB_REPOSITORY":"lazyinvestor1209/aiims-norcet-staff-nurse-resources"},{**self.env,"GITHUB_RUN_ATTEMPT":"2"},{**self.env,"GITHUB_SHA":"f"*40},{**self.env,"GITHUB_EVENT_NAME":"issue_comment"}):
            with self.assertRaises(Held):b.authorize_event(bad,self.event,self.rel,self.now)
        with self.assertRaises(Held):b.authorize_event(self.env,{**self.event,"sender":{"id":123}},self.rel,self.now)
        with self.assertRaises(Held):b.authorize_event(self.env,{**self.event,"inputs":{"intent":self.event["inputs"]["intent"],"other":True}},self.rel,self.now)
    def execute(self,ports,run=None):
        return b.run_remote_fixture(self.journal,self.slot,run or self.run_id,self.intent,self.rel,self.now,self.c,ports,self.vault,self.window)
    def test_complete_remote_fixture_no_repeat(self):
        ports=FakePorts();x=self.execute(ports)
        self.assertEqual(x["status"],"complete");self.assertFalse(x["publication_authorized"])
        self.assertEqual(ports.voice_calls,1);self.assertEqual(ports.send_calls,1)
        self.assertEqual(self.execute(ports,"f"*32)["status"],"complete")
        self.assertEqual(ports.voice_calls,1);self.assertEqual(ports.send_calls,1)
    def test_remote_pure_asr_crash_resume_no_voice(self):
        ports=FakePorts(transient_align=True)
        with self.assertRaises(r.TransientRead):self.execute(ports)
        tip,row=self.journal.load(self.slot);claim=row["claim"]
        self.assertEqual(claim["stage"],"actual_asr")
        self.journal.resume_read(self.slot,tip,claim,{"run":claim["run"],"terminal":True,"effect":"none"})
        self.assertEqual(self.execute(ports,"f"*32)["status"],"complete");self.assertEqual(ports.voice_calls,1)
    def test_uncertain_meta_reconcile_no_send(self):
        ports=FakePorts(ambiguous=True)
        with self.assertRaises(r.EffectUnknown):self.execute(ports)
        self.assertEqual(self.execute(ports,"f"*32)["status"],"effect_reserved")
        b.reconcile_fixture_publish(self.journal,self.slot,ports,self.vault)
        self.assertEqual(self.execute(ports,"f"*32)["status"],"complete");self.assertEqual(ports.send_calls,1)
    def test_malformed_voice_reservation_blocks_spend(self):
        for change in ({"account":"exams"},{"slot":"wrong"},{"contract_sha256":"f"*64},{"transcript_sha256":"f"*64},{"status":"ready"},{"provider_day":"2027-01-01"},{"project_sha256":"f"*64},{"calls":2}):
            self.journal=Journal(FakeGit());self.vault=b.MemoryArtifacts();ports=FakePorts();old=ports.reserve_voice
            ports.reserve_voice=lambda i,m,w: old(i,m,w)|change
            with self.assertRaisesRegex(Held,"VOICE_RESERVE_SCOPE"):self.execute(ports)
            self.assertEqual(ports.voice_calls,0);self.assertEqual(ports.send_calls,0)
    def test_malformed_publish_reservation_blocks_send(self):
        for change in ({"plan_sha256":"f"*64},{"account_verified":False},{"quota_verified":False},{"status":"ready"}):
            self.journal=Journal(FakeGit());self.vault=b.MemoryArtifacts();ports=FakePorts();old=ports.reserve_publish
            ports.reserve_publish=lambda plan: old(plan)|change
            with self.assertRaisesRegex(Held,"PUBLISH_RESERVATION"):self.execute(ports)
            self.assertEqual(ports.voice_calls,1);self.assertEqual(ports.send_calls,0)
    def test_actual_provider_and_meta_static_hold(self):
        with self.assertRaisesRegex(Held,"LIVE_PROVIDER_NOT_ADMITTED"):b.generate_with_existing_client(None,None,None,None,None,None)
        with self.assertRaisesRegex(Held,"LIVE_META_NOT_ADMITTED"):b.send_with_existing_meta(None,None,None,None,None,None,None,None)
    def test_artifact_integrity(self):
        d=self.vault.write("one",{"x":1});self.vault.data[d["uri"]]=b"changed"
        with self.assertRaisesRegex(Held,"ARTIFACT_BYTES_DRIFT"):self.vault.read(d)
if __name__=="__main__":unittest.main()
