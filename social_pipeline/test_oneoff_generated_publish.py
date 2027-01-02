"""Synthetic fixtures test hold boundaries only; no network/post/provider."""
import datetime as dt,json,os,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from . import oneoff_generated_publish as p
NOW=dt.datetime(2027,1,2,4,30,tzinfo=p.UTC)
def fixture(account="nursing"):
 issue=p.ACCOUNTS[account][0];stamp="2027-01-02T04:29:00Z"
 env={"GITHUB_EVENT_NAME":"issue_comment","GITHUB_REF":"refs/heads/main","GITHUB_REPOSITORY":p.REPO,"GITHUB_REPOSITORY_ID":str(p.REPO_ID),
 "GITHUB_RUN_ATTEMPT":"1","GITHUB_ACTOR_ID":str(p.OWNER_ID),"GITHUB_WORKFLOW_REF":f"{p.REPO}/.github/workflows/{p.WORKFLOW}@refs/heads/main","GITHUB_RUN_ID":"42","GITHUB_SHA":"a"*40}
 who={"id":p.OWNER_ID,"login":p.OWNER};event={"action":"created","repository":{"id":p.REPO_ID,"owner":who,"full_name":p.REPO,"default_branch":"main"},
 "issue":{"number":issue,"locked":True,"state":"open"},"sender":who,"comment":{"body":p.COMMANDS[account],"created_at":stamp,"updated_at":stamp,"author_association":"OWNER","user":who,"id":7}}
 return env,event
def pins():
 return {"enabled":True,"run_id":"123","artifact_id":"321","generation_head":"a"*40,"generation_comment_id":8,"video_size":3,
 "files_sha256":{x:"b"*64 for x in p.FILES},"source_identity":"test-fixture","source_id":"test.fixture","transcript_sha256":"c"*64,
 "manifest_sha256":"d"*64,"contract_sha256":"e"*64,"reservation_commit":"f"*40,"reviewed_source_verified":True}
class Tests(unittest.TestCase):
 def test_held_empty_pins_prevent_network(self):
  with patch.object(p,"gh",side_effect=AssertionError("No network")):
   for account in p.ACCOUNTS:
    with self.assertRaisesRegex(p.Held,"PINS_HELD"):p.spec(account,{"nursing":None,"exams":None})
 def test_owner_scope(self):
  for account in p.ACCOUNTS:
   env,event=fixture(account)
   self.assertEqual(p.auth_event(account,event,env,NOW)[0],7)
   for changed in ({**env,"GITHUB_RUN_ATTEMPT":"2"},{**env,"GITHUB_REF":"refs/heads/not-main"},{**env,"GITHUB_ACTOR_ID":"1"}):
    with self.assertRaises(p.Held):p.auth_event(account,event,changed,NOW)
   bad={**event,"comment":{**event["comment"],"body":"publish"}}
   with self.assertRaises(p.Held):p.auth_event(account,bad,env,NOW)
   with self.assertRaises(p.Held):p.auth_event(account,event,env,NOW+dt.timedelta(days=1))
 def test_nursing_prior_command_retired_and_exact_download_merge(self):
  env,event=fixture("nursing")
  old={**event,"comment":{**event["comment"],"body":p.OLD_COMMAND}}
  with self.assertRaises(p.Held):p.auth_event("nursing",old,env,NOW)
  self.assertEqual(p.auth_event("nursing",event,env,NOW)[0],7)
  workflow=(p.ROOT/".github/workflows"/p.WORKFLOW).read_text()
  self.assertIn("artifact-ids: ${{ needs.owner-gate.outputs.artifact_id }}",workflow)
  self.assertIn("merge-multiple: true",workflow)
 def test_exact_prior_pre_effect_job(self):
  run={"id":int(p.PRIOR_NURSING_RUN),"head_sha":p.PRIOR_NURSING_HEAD,"status":"completed","conclusion":"failure","run_attempt":1,"event":"issue_comment","path":".github/workflows/"+p.WORKFLOW}
  comment={"id":p.PRIOR_NURSING_COMMENT,"body":p.OLD_COMMAND,"created_at":"stamp","updated_at":"stamp","user":{"id":p.OWNER_ID},"issue_url":f"https://api.github.com/repos/{p.REPO}/issues/800"}
  job={"id":int(p.PRIOR_NURSING_JOB),"run_id":int(p.PRIOR_NURSING_RUN),"status":"completed","conclusion":"failure","steps":[{"name":"Download only the exact pinned completed generation artifact","conclusion":"success"},{"name":"Nursing exact generated audio/video and one non-replay send","conclusion":"failure"}]}
  with patch.object(p,"gh",side_effect=[run,comment,job]):p.prior_pre_effect_proof("nursing","fixture")
  with patch.object(p,"gh",return_value={**run,"conclusion":"success"}):
   with self.assertRaisesRegex(p.Held,"PRIOR_UPLOAD_ATTEMPT"):p.prior_pre_effect_proof("nursing","fixture")
 def test_spec_and_duplicate(self):
  x=pins();m={"canonical_topic":"clinical concept","topic_aliases":["prior alias"]}
  self.assertEqual(p.spec("nursing",{"nursing":x,"exams":None}),x)
  for field,bad in [("video_size",0),("reviewed_source_verified",False),("run_id","../else"),("generation_head","bad")]:
   with self.assertRaises(p.Held):p.spec("nursing",{"nursing":{**x,field:bad},"exams":None})
  for account in p.ACCOUNTS:
   key=p.ACCOUNTS[account][3];ledger={"version":1,"used_ids":[],"slots":{}}
   self.assertFalse(p.duplicate(account,ledger,x,m))
   ledger["slots"]={"old":{"source_identity":"test-fixture"}};self.assertTrue(p.duplicate(account,ledger,x,m))
   ledger["slots"]={key:{"status":"publishing"}};self.assertTrue(p.duplicate(account,ledger,x,m))
   ledger["slots"]={};ledger["used_ids"]=["PRIOR ALIAS"];self.assertTrue(p.duplicate(account,ledger,x,m))
 def test_explicit_account_quota_and_used_identity(self):
  class Fake:
   def __init__(self):self.calls=[]
   def verify(self):self.calls.append("identity");return "123"
   def verify_quota(self,uid):self.calls.append(("quota",uid))
  api=Fake();p.verify_account_and_quota(api,"123",lambda:"exact","exact")
  self.assertEqual(api.calls,["identity",("quota","123")])
  api=Fake()
  with self.assertRaises(p.Held):p.verify_account_and_quota(api,"123",lambda:"wrong","exact")
  self.assertEqual(api.calls,["identity"])
  x=pins();ledger={"used_ids":["previous",x["source_id"]]}
  p.add_used_source(ledger,x);p.add_used_source(ledger,x)
  self.assertEqual(ledger["used_ids"],["previous",x["source_id"],x["source_identity"]])
 def test_ephemeral_git_auth_restored(self):
  names=("GIT_CONFIG_COUNT","GIT_CONFIG_KEY_0","GIT_CONFIG_VALUE_0")
  original={k:os.environ.get(k) for k in names}
  with patch.object(p,"git",return_value="https://github.com/"+p.REPO):
   with self.assertRaises(RuntimeError):
    with p.ephemeral_git_auth("synthetic-token"):
     self.assertEqual(os.environ["GIT_CONFIG_COUNT"],"1")
     self.assertEqual(os.environ["GIT_CONFIG_KEY_0"],"http.https://github.com/.extraheader")
     self.assertNotIn("synthetic-token",os.environ["GIT_CONFIG_VALUE_0"])
     raise RuntimeError("fixture")
  self.assertEqual({k:os.environ.get(k) for k in names},original)
 def test_mismatched_bundle_never_probes(self):
  with tempfile.TemporaryDirectory() as d,patch.object(p,"probe_video",side_effect=AssertionError("Bad files")):
   with self.assertRaisesRegex(p.Held,"ARTIFACT_FILE_MISMATCH"):p.verify_bundle("nursing",pins(),Path(d))
 def test_exact_run_artifact_metadata_and_ref(self):
  x=pins();run={"id":123,"status":"completed","conclusion":"success","path":p.GEN_PATH,"head_branch":"main","head_sha":"a"*40,
   "event":"issue_comment","run_attempt":1,"actor":{"id":p.OWNER_ID},"repository":{"id":p.REPO_ID}}
  artifact={"id":321,"name":"actual-kore-generation-REVIEW-123","expired":False,"workflow_run":{"id":123,"head_sha":"a"*40}}
  comment={"id":8,"body":p.GEN_COMMAND,"author_association":"OWNER","created_at":"stamp","updated_at":"stamp","user":{"id":p.OWNER_ID},"issue_url":f"https://api.github.com/repos/{p.REPO}/issues/800"}
  ref={"ref":"refs/heads/preview-voice-reservations/2027-01-02-0920/nursing","object":{"sha":"f"*40}}
  with patch.object(p,"gh",side_effect=[run,artifact,comment,ref]):p.provenance("nursing",x,"fixture")
  with patch.object(p,"gh",return_value={**run,"conclusion":"failure"}):
   with self.assertRaisesRegex(p.Held,"RUN_NOT_COMPLETED"):p.provenance("nursing",x,"fixture")
  with patch.object(p,"gh",side_effect=[run,{**artifact,"workflow_run":{"id":456,"head_sha":"a"*40}}]):
   with self.assertRaisesRegex(p.Held,"ARTIFACT_NOT_EXACT"):p.provenance("nursing",x,"fixture")
if __name__=="__main__":unittest.main()
