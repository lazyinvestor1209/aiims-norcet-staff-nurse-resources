import datetime as dt
from hashlib import sha256
import unittest
from unittest.mock import patch
from preview import authorize,DAY,TZ,proof_for,PreviewError,MODEL,WORKFLOW,REPO,REPO_ID,OWNER_ID,exact_manifest,frame_counts,RATE

class MorningPreviewTests(unittest.TestCase):
    def test_exact_source_fixtures(self):
        for account in ("nursing","exams"):self.assertTrue(exact_manifest(account)["transcript"])
    def test_release_is_held(self):
        with self.assertRaisesRegex(PreviewError,"MORNING_PREVIEW_RELEASE_HELD"):proof_for("nursing",{})
    def test_two_distinct_project_mapping(self):
        keys={"nursing":"synthetic-key-not-real-N001","exams":"synthetic-key-not-real-E002"}
        proofs={a:{"project":f"gen-lang-client-{i+10}","hint_hash":sha256(keys[a][-4:].encode()).hexdigest(),
                   "day":DAY.isoformat(),"free":True,"model":MODEL,"remaining":2,"owner_evidence":"synthetic-review"} for i,a in enumerate(keys)}
        with patch("preview.N_KEY_HINT_PIN",proofs["nursing"]["hint_hash"]):
            self.assertEqual(proof_for("nursing",keys,proofs,True),proofs["nursing"]["project"])
            self.assertEqual(proof_for("exams",keys,proofs,True),proofs["exams"]["project"])
            proofs["exams"]["project"]=proofs["nursing"]["project"]
            with self.assertRaises(PreviewError):proof_for("exams",keys,proofs,True)
            proofs["exams"]["project"]="gen-lang-client-11";proofs["exams"]["remaining"]=0
            with self.assertRaises(PreviewError):proof_for("exams",keys,proofs,True)
    def test_exact_date_and_trigger(self):
        env={"GITHUB_REPOSITORY":REPO,"GITHUB_REPOSITORY_ID":REPO_ID,"GITHUB_REF":"refs/heads/main","GITHUB_WORKFLOW_REF":WORKFLOW,
             "GITHUB_RUN_ATTEMPT":"1","GITHUB_ACTOR_ID":OWNER_ID,"GITHUB_RUN_ID":"123","GITHUB_EVENT_NAME":"schedule"}
        now=dt.datetime.combine(DAY,dt.time(6,5),tzinfo=TZ)
        self.assertEqual(authorize(now,env,{"schedule":"30 0 * * *"}),"123")
        for bad in (now-dt.timedelta(days=1),now-dt.timedelta(minutes=6)):
            with self.assertRaises(PreviewError):authorize(bad,env,{"schedule":"30 0 * * *"})
        with self.assertRaises(PreviewError):authorize(now,env,{"schedule":"0 0 * * *"})
        env["GITHUB_RUN_ATTEMPT"]="2"
        with self.assertRaises(PreviewError):authorize(now,env,{"schedule":"30 0 * * *"})
    def test_scene_counts_and_no_fake_duration(self):
        for w in ((19,29,26,25,15),(11,26,18,25,11)):
            c=frame_counts(RATE*30,w);self.assertEqual(sum(c),900);self.assertGreaterEqual(min(c),60)
        with self.assertRaises(PreviewError):frame_counts(RATE*10,(19,29,26,25,15))
if __name__=="__main__":unittest.main()
