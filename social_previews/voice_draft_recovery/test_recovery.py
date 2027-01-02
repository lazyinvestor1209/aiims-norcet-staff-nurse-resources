import datetime as dt,json,sys,unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parent))
import recovery as r
class Tests(unittest.TestCase):
 def test_two_only_and_distinct_per_script_refs(self):
  self.assertEqual(set(r.PROOFS),{"nursing","youtube"})
  with self.assertRaisesRegex(r.base.Hold,"EXAMS_OUT_OF_SCOPE"):r.exact("exams")
  refs=set()
  for project in r.PROOFS:
   proof,row=r.exact(project)
   self.assertEqual(r.base.digest(" ".join(row["sections"])),proof["transcript"])
   self.assertNotEqual(r.old_ref(row),r.replacement_ref(row));refs.add(r.replacement_ref(row))
   self.assertEqual(json.loads(r.base.payload_for(proof["ident"],row))["generation_config"],{"speech_config":[{"voice":"Kore"}]})
  self.assertEqual(len(refs),2)
 def test_prior_evidence_accept_exact_and_reject_changed_artifact(self):
  project="nursing";proof,row=r.exact(project)
  sample={f"/actions/runs/{r.OLD_RUN}":{"id":r.OLD_RUN,"head_sha":r.OLD_HEAD,"event":"issue_comment","path":".github/workflows/voice-batch-review-once.yml","run_attempt":1,"status":"completed","conclusion":"failure","actor":{"id":r.base.OWNER},"triggering_actor":{"id":r.base.OWNER}},
    f"/actions/runs/{r.OLD_RUN}/jobs":{"jobs":[{"id":proof["job"],"status":"completed","conclusion":"success"}]},
    f"/actions/runs/{r.OLD_RUN}/artifacts":{"artifacts":[{"id":proof["artifact"],"name":"encrypted-voice-drafts-nursing-"+str(r.OLD_RUN),"digest":proof["digest"],"expired":False,"workflow_run":{"id":r.OLD_RUN,"head_sha":r.OLD_HEAD}}]}}
  with patch.object(r.base,"git",return_value=proof["prior_commit"]):
   self.assertTrue(r.verify_prior(project,proof,row,"test",lambda path,token:sample[path]))
   sample[f"/actions/runs/{r.OLD_RUN}/artifacts"]["artifacts"][0]["digest"]="changed"
   with self.assertRaisesRegex(r.base.Hold,"ARTIFACT_DRIFT"):r.verify_prior(project,proof,row,"test",lambda path,token:sample[path])
 def test_existing_replacement_ref_holds_before_effect(self):
  proof,row=r.exact("youtube");a={"head":"x"}
  with patch.object(r.base,"git",return_value="existing"):
   with self.assertRaisesRegex(r.base.Hold,"REPLACEMENT_ALREADY_RESERVED"):r.reserve_replacement("youtube",proof,row,a,"p","proof","sha",lambda:a)
 def test_owner_gate_new_command_not_old(self):
  now=dt.datetime(2027,1,2,16,30,tzinfo=dt.timezone.utc);head="a"*40
  b=r.base;env={"GITHUB_REPOSITORY":b.REPO,"GITHUB_REPOSITORY_ID":str(b.REPO_ID),"GITHUB_REPOSITORY_OWNER_ID":str(b.OWNER),"GITHUB_REF":"refs/heads/main","GITHUB_EVENT_NAME":"issue_comment","GITHUB_WORKFLOW_REF":r.FLOW,"GITHUB_ACTOR_ID":str(b.OWNER),"GITHUB_RUN_ATTEMPT":"1","GITHUB_RUN_ID":"1","GITHUB_SHA":head}
  c={"id":1,"user":{"id":b.OWNER},"author_association":"OWNER","body":r.COMMAND+" "+head,"issue_url":f"https://api.github.com/repos/{b.REPO}/issues/{b.ISSUE}","created_at":"2027-01-02T16:29:00Z","updated_at":"2027-01-02T16:29:00Z"}
  e={"action":"created","comment":c,"repository":{"id":b.REPO_ID,"owner":{"id":b.OWNER},"full_name":b.REPO},"sender":{"id":b.OWNER},"issue":{"number":b.ISSUE,"id":b.ISSUE_ID,"locked":True,"state":"open","user":{"id":b.OWNER}}}
  self.assertEqual(b.authorize(env,e,now,"nursing")["head"],head)
  with self.assertRaises(b.Hold):b.authorize(env,{**e,"comment":{**c,"body":"voice-batch-drafts-b3e24ae8-once "+head}},now,"nursing")
if __name__=="__main__":unittest.main()
