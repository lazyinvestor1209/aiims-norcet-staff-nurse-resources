import datetime as dt,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from social_pipeline import actual_generation_preview as r
class Tests(unittest.TestCase):
 def setUp(self):
    self.env={"GITHUB_REPOSITORY":r.REPO,"GITHUB_REF":"refs/heads/main","GITHUB_WORKFLOW_REF":r.FLOW,"GITHUB_RUN_ATTEMPT":"1","GITHUB_ACTOR_ID":r.OWNER,"GITHUB_EVENT_NAME":"issue_comment","GITHUB_RUN_ID":"123","GITHUB_SHA":"f"*40}
    self.event={"issue":{"number":886,"locked":True,"state":"open"},"comment":{"body":r.COMMAND,"author_association":"OWNER","user":{"id":int(r.OWNER)}},"sender":{"id":int(r.OWNER)}}
    self.now=dt.datetime(2027,1,2,4,tzinfo=r.g.UTC)
 def test_empty_current_proof_stops_before_provider_or_output(self):
    with patch.object(r.g,"git",return_value="f"*40),patch.object(r.g,"source_preview") as src,patch.object(r,"VoiceClient") as voice,patch.object(r,"remote_reserve") as reserve,tempfile.TemporaryDirectory() as d:
        with patch.object(r.g,"require_test_due"):
            with self.assertRaisesRegex(r.g.Held,"CURRENT_FREE_PROJECT_PROOFS_REQUIRED"):
                r.run("exams",Path(d),Path(d)/"model","synthetic","synthetic",self.env,self.event)
        src.assert_not_called();voice.assert_not_called();reserve.assert_not_called()
        self.assertFalse(list(Path(d).iterdir()))
 def test_owner_retry_and_scope_rejected(self):
    for e,account in [({**self.env,"GITHUB_RUN_ATTEMPT":"2"},"exams"),(self.env,"nursing"),({**self.env,"GITHUB_EVENT_NAME":"schedule"},"exams")]:
        with patch.object(r.g,"git") as git:
            with self.assertRaisesRegex(r.g.Held,"REAL_PREVIEW_OWNER_GATE"):r.auth(account,e,self.event,self.now)
            git.assert_not_called()
 def test_existing_reservation_never_replayed(self):
    with patch.object(r.g,"git",return_value="existing") as git,patch.object(r.subprocess,"check_output") as subprocess:
        with self.assertRaisesRegex(r.g.Held,"VOICE_RESERVED_NO_RETRY"):r.remote_reserve("exams",None,None,"123")
        self.assertEqual(git.call_count,1);subprocess.assert_not_called()
if __name__=="__main__":unittest.main()
