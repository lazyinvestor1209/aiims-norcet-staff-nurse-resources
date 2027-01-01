import datetime as dt
from hashlib import sha256
import unittest
import os
from pathlib import Path
from unittest.mock import patch
from preview import authorize,DAY,TZ,PROVIDER_DAY,proof_for,PreviewError,MODEL,WORKFLOW,REPO,REPO_ID,OWNER_ID,exact_manifest,frame_counts,RATE,env_keys,LIVE_ENABLED,FREE_PROOFS

class MorningPreviewTests(unittest.TestCase):
    def test_exact_source_fixtures(self):
        for account in ("nursing","exams"):self.assertTrue(exact_manifest(account)["transcript"])
    def test_release_is_held(self):
        self.assertIs(LIVE_ENABLED,False);self.assertEqual(FREE_PROOFS,{})
        with self.assertRaisesRegex(PreviewError,"MORNING_PREVIEW_RELEASE_HELD"):proof_for("nursing",{})
    def test_two_distinct_project_mapping(self):
        keys={"nursing":"synthetic-key-not-real-N001","exams":"synthetic-key-not-real-E002"}
        now=dt.datetime.combine(DAY,dt.time(6,5),tzinfo=TZ)
        self.assertEqual(PROVIDER_DAY,dt.date(2027,1,1))
        proofs={a:{"project_sha256":sha256(f"synthetic-project-{i}".encode()).hexdigest(),"hint_hash":sha256(keys[a][-4:].encode()).hexdigest(),
                   "nominal_day":DAY.isoformat(),"provider_day":PROVIDER_DAY.isoformat(),"free":True,"model":MODEL,"remaining":2,"owner_evidence":"synthetic-review"} for i,a in enumerate(keys)}
        with patch("preview.N_KEY_HINT_PIN",proofs["nursing"]["hint_hash"]):
            self.assertEqual(proof_for("nursing",{"nursing":keys["nursing"]},proofs,True,now),proofs["nursing"]["project_sha256"])
            self.assertEqual(proof_for("exams",{"exams":keys["exams"]},proofs,True,now),proofs["exams"]["project_sha256"])
            with self.assertRaisesRegex(PreviewError,"MORNING_ACCOUNT_SECRET_ISOLATION_REQUIRED"):
                proof_for("nursing",keys,proofs,True,now)
            with self.assertRaisesRegex(PreviewError,"MORNING_FREE_PROJECT_BINDING_UNVERIFIED"):
                proof_for("exams",{"exams":keys["nursing"]},proofs,True,now)
            proofs["exams"]["hint_hash"]=proofs["nursing"]["hint_hash"]
            with self.assertRaisesRegex(PreviewError,"MORNING_DISTINCT_FREE_PROJECTS_REQUIRED"):
                proof_for("nursing",{"nursing":keys["nursing"]},proofs,True,now)
            proofs["exams"]["hint_hash"]=sha256(keys["exams"][-4:].encode()).hexdigest()
            proofs["exams"]["project_sha256"]=proofs["nursing"]["project_sha256"]
            with self.assertRaises(PreviewError):proof_for("exams",{"exams":keys["exams"]},proofs,True,now)
            proofs["exams"]["project_sha256"]=sha256(b"synthetic-project-1").hexdigest()
            boundary=dt.datetime.combine(DAY,dt.time(13,29),tzinfo=TZ)
            with self.assertRaisesRegex(PreviewError,"MORNING_PROVIDER_RESET_BOUNDARY_HELD"):
                proof_for("exams",{"exams":keys["exams"]},proofs,True,boundary)
            wrong_day=dt.datetime.combine(DAY,dt.time(13,31),tzinfo=TZ)
            with self.assertRaisesRegex(PreviewError,"MORNING_PROVIDER_QUOTA_DAY_CHANGED_NO_RETRY"):
                proof_for("exams",{"exams":keys["exams"]},proofs,True,wrong_day)
            proofs["exams"]["provider_day"]=DAY.isoformat()
            with self.assertRaises(PreviewError):proof_for("exams",{"exams":keys["exams"]},proofs,True,now)
            proofs["exams"]["provider_day"]=PROVIDER_DAY.isoformat();proofs["exams"]["remaining"]=0
            with self.assertRaises(PreviewError):proof_for("exams",{"exams":keys["exams"]},proofs,True,now)
    def test_runtime_and_workflow_secret_isolation(self):
        with patch.dict(os.environ,{"MORNING_NURSING_KEY":"fake-nursing-key"},clear=True):
            self.assertEqual(env_keys("nursing"),{"nursing":"fake-nursing-key"})
            with self.assertRaisesRegex(PreviewError,"MORNING_ACCOUNT_SECRET_ISOLATION_REQUIRED"):env_keys("exams")
        with patch.dict(os.environ,{"MORNING_EXAMS_KEY":"fake-exams-key"},clear=True):
            self.assertEqual(env_keys("exams"),{"exams":"fake-exams-key"})
        with patch.dict(os.environ,{"MORNING_EXAMS_KEY":"fake-exams-key","MORNING_NURSING_KEY":"fake-nursing-key"},clear=True):
            for a in ("nursing","exams"):
                with self.assertRaisesRegex(PreviewError,"MORNING_ACCOUNT_SECRET_ISOLATION_REQUIRED"):env_keys(a)
        source=(Path(__file__).resolve().parents[2]/".github/workflows/morning-reel-preview.yml").read_text()
        for a,key in (("nursing","MORNING_NURSING_KEY"),("exams","MORNING_EXAMS_KEY")):
            step=next(block for block in source.split("      - name: ") if f"preview.py render {a}" in block)
            self.assertIn(f"if: matrix.account == '{a}'",step)
            self.assertIn(key+":",step)
            self.assertNotIn(("MORNING_EXAMS_KEY" if a=="nursing" else "MORNING_NURSING_KEY")+":",step)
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
