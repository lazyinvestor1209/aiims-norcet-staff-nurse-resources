import datetime as dt,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from social_pipeline import actual_generation_preview as r
class Tests(unittest.TestCase):
 def setUp(self):
    self.env={"GITHUB_REPOSITORY":r.REPO,"GITHUB_REF":"refs/heads/main","GITHUB_WORKFLOW_REF":r.FLOW,"GITHUB_RUN_ATTEMPT":"1","GITHUB_ACTOR_ID":r.OWNER,"GITHUB_EVENT_NAME":"issue_comment","GITHUB_RUN_ID":"123","GITHUB_SHA":"f"*40}
    self.event={"issue":{"number":886,"locked":True,"state":"open"},"comment":{"id":99,"created_at":"2027-01-02T03:55:00Z","updated_at":"2027-01-02T03:55:00Z","body":r.COMMAND,"author_association":"OWNER","user":{"id":int(r.OWNER)}},"sender":{"id":int(r.OWNER)}}
    self.now=dt.datetime(2027,1,2,4,tzinfo=r.g.UTC)
 def test_empty_proof_stops_before_dependency_or_provider(self):
    with patch.object(r.g,"source_preview") as source,patch.object(r,"VoiceClient") as voice,patch.object(r.gate,"_git") as git:
        with self.assertRaisesRegex(r.g.Held,"CURRENT_FREE_PROJECT_PROOFS_REQUIRED"):r.auth("exams",self.env,self.event,self.now)
        source.assert_not_called();voice.assert_not_called();git.assert_not_called()
 def test_owner_retry_and_scope_rejected(self):
    for e,account in [({**self.env,"GITHUB_RUN_ATTEMPT":"2"},"exams"),(self.env,"nursing"),({**self.env,"GITHUB_EVENT_NAME":"schedule"},"exams")]:
        with patch.object(r.gate,"_git") as git:
            with self.assertRaisesRegex(r.g.Held,"REAL_PREVIEW_OWNER_GATE"):r.auth(account,e,self.event,self.now)
            git.assert_not_called()
    self.event["comment"]["updated_at"]="2027-01-02T03:56:00Z"
    with self.assertRaisesRegex(r.g.Held,"REAL_PREVIEW_OWNER_GATE"):r.auth("exams",self.env,self.event,self.now)
 def test_existing_reservation_never_replayed(self):
    admission={"source_identity":"known"}
    with patch.object(r.gate,"authorize",return_value=admission),patch.object(r.gate,"validate_prep"),patch.object(r.gate,"live_owner"),patch.object(r.gate,"ledger_tip",return_value="a"*40),patch.object(r.gate,"_git",return_value="existing") as git:
        with self.assertRaisesRegex(r.gate.Hold,"VOICE_RESERVED_NO_RETRY"):r.gate.reserve("exams",self.env,self.event,{"ledger_commit":"a"*40},"synthetic",self.now)
        self.assertEqual(git.call_count,1)
 def test_full_key_collision_holds_before_provider(self):
    with patch.object(r.g,"validate_voice_proof") as fallback:
        with self.assertRaisesRegex(r.g.Held,"ACCOUNT_FULL_KEY_HASH_MISMATCH"):
            r.validate_key(None,"other-with-same-tail",{"key_sha256":r.g.sha_bytes(b"original-with-same-tail")},{},self.now)
        fallback.assert_not_called()
    m={"transcript":"synthetic"};now=self.now
    key="synthetic-long-original-tail";other="synthetic-long-different-tail"
    proof=r.g.VoiceProof("exams","a"*64,r.g.sha_bytes(key.encode()),True,1,now.astimezone(r.g.ZoneInfo("America/Los_Angeles")).date().isoformat(),now,"b"*64,"c"*64,r.g.sha_bytes(b"synthetic"),"exams:2027-01-02:0920:test","d"*64)
    self.assertTrue(r.g.validate_voice_proof(proof,"exams",key,m,now))
    with self.assertRaisesRegex(r.g.Held,"VOICE_PROJECT_OR_QUOTA_PROOF_REQUIRED"):
        r.g.validate_voice_proof(proof,"exams",other,m,now)
if __name__=="__main__":unittest.main()
