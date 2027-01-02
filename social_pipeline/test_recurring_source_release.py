import datetime as dt,json,tempfile,unittest
from pathlib import Path
from social_pipeline import recurring_source_release as x,recurring_source_runner as n
from social_pipeline.remote_slot_journal import Journal,Slot,Held,digest,encode,STAGES
from social_pipeline.test_remote_slot_journal import FakeGit
from social_pipeline.test_recurring_generation import Tests as Fixture
class Test(unittest.TestCase):
    def setUp(self):
        f=Fixture();f.setUp();self.c=f.c
        self.now=dt.datetime(2027,1,3,13,45,tzinfo=x.UTC)
        self.env={"GITHUB_EVENT_NAME":"workflow_dispatch","GITHUB_REPOSITORY_ID":str(x.REPO_ID),"GITHUB_REPOSITORY_OWNER_ID":str(x.OWNER_ID),"GITHUB_REPOSITORY":x.REPO,"GITHUB_REF":"refs/heads/main","GITHUB_WORKFLOW_REF":x.REPO+"/.github/workflows/recurring-reel.yml@refs/heads/main","GITHUB_RUN_ATTEMPT":"1","GITHUB_RUN_ID":"100","GITHUB_SHA":"a"*40}
        self.event={"repository":{"id":x.REPO_ID,"owner":{"id":x.OWNER_ID},"full_name":x.REPO},"sender":{"id":x.OWNER_ID},"ref":"main","inputs":{}}
    def config(self,root):
        files={}
        for p in x.REQUIRED_FILES|{"social_previews/nursing_fixture/candidate.py"}:
            v=root/p;v.parent.mkdir(parents=True,exist_ok=True);v.write_text("fixture")
            files[p]=x.hash_file(v)
        a={"account":"nursing","release_at":"2027-01-03T12:00:00+00:00","contract_sha256":digest(files),"route_map_sha256":"b"*64,"schedule_sha256":"c"*64,"issue_id":123,"owner_approval_sha256":"d"*64,"files":files,"candidate_modules":["social_previews.nursing_fixture.candidate"]}
        i={"account":"nursing","day":"2027-01-03","hour":19,"repo_id":x.REPO_ID,"owner_id":x.OWNER_ID,"route_id":"nursing-reel","issue_number":820,"issue_id":123,"head":"a"*40,
           "contract_sha256":a["contract_sha256"],"route_map_sha256":a["route_map_sha256"],"schedule_sha256":a["schedule_sha256"],"request_id":"e"*32,
           "idempotency_key":"|".join(("nursing",f"{x.REPO_ID}:nursing-reel:reel-2027-01-03-19",a["contract_sha256"],a["route_map_sha256"]))}
        self.event["inputs"]={"intent":json.dumps(i)}
        return {"schema":1,"mode":"source-only","admission":a}
    def test_compile_empty_release_and_exact_owner_gate(self):
        with self.assertRaisesRegex(Held,"SOURCE_RELEASE_DISABLED"):x.gate({}, {}, {"schema":1,"mode":"source-only","admission":None},self.now)
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);cfg=self.config(root)
            i,a,s=x.gate(self.env,self.event,cfg,self.now,root,"a"*40);self.assertEqual(s.hour,19)
            for bad in ({**self.env,"GITHUB_RUN_ATTEMPT":"2"},{**self.env,"GITHUB_SHA":"f"*40}):
                with self.assertRaises(Held):x.gate(bad,self.event,cfg,self.now,root,"a"*40)
            with self.assertRaises(Held):x.gate(self.env,self.event,cfg,self.now-dt.timedelta(minutes=10),root,"a"*40)
            (root/"social_previews/nursing_fixture/network.py").write_text("new")
            with self.assertRaisesRegex(Held,"CANDIDATE_TRANSITIVE_PIN"):x.gate(self.env,self.event,cfg,self.now,root,"a"*40)
    def test_unapproved_fallback_cannot_run(self):
        from unittest.mock import Mock,patch
        reader=Mock(return_value=("candidate","receipt"))
        with patch.dict(n.g.ADAPTERS,{"nursing":"social_previews.approved.candidate"}),patch.dict(n.g.FALLBACKS,{"nursing":"social_previews.unapproved.candidate"}):
            with self.assertRaisesRegex(Held,"SOURCE_SELECTOR_TARGET_NOT_ADMITTED"):
                n.source_read_admitted("nursing",self.now,"fixture-only",{"candidate_modules":["social_previews.approved.candidate"]},reader)
            reader.assert_not_called()
            self.assertEqual(n.source_read_admitted("nursing",self.now,"fixture-only",{"candidate_modules":["social_previews.approved.candidate","social_previews.unapproved.candidate"]},reader),("candidate","receipt"))
            reader.assert_called_once()
    def test_real_native_fixture_and_verified_bundle_prefix(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);cfg=self.config(root)
            i,a,slot=x.gate(self.env,self.event,cfg,self.now,root,"a"*40)
            out=root/"output";out.mkdir();m=self.c.manifest
            def put(name,obj):(out/name).write_bytes(encode(obj))
            put("source.json",{"manifest":m,"source":self.c.receipt});put("manifest.json",m)
            put("visual.json",{"fixture":True});put("stage-summary.json",{"stage":"voice_reserve","publish_authorized":False,"contract_sha256":slot.contract})
            self.c.frame(0,.5).save(out/"scene-1.png")
            n.native_motion(self.c,out)
            b=x.bundle(out,i,slot,"100","f"*40,self.c.receipt)
            h=x.hash_file(out/"bundle.json");self.assertEqual(x.verify_bundle(out,h,slot,i,"100"),b)
            descriptor={"uri":"artifact:100:200:bundle.json","sha256":h,"size":len(encode(b))}
            j=Journal(FakeGit());_,state=x.commit_source_prefix(j,slot,b,descriptor,"a"*32)
            self.assertEqual(STAGES[state["next"]],"voice_reserve");self.assertEqual(len(state["history"]),6)
            self.assertEqual(x.commit_source_prefix(j,slot,b,descriptor,"b"*32)[1],state)
            (out/"scene-1.png").write_bytes(b"tampered")
            with self.assertRaisesRegex(Held,"ARTIFACT_MEMBER_DRIFT"):x.verify_bundle(out,h,slot,i,"100")
    def test_exact_metadata(self):
        m={"id":200,"expired":False,"digest":"sha256:"+"a"*64,"name":"nominal-source-100","workflow_run":{"id":100,"head_sha":"b"*40,"repository_id":x.REPO_ID}}
        self.assertTrue(x.verify_metadata(m,"200","a"*64,"100","b"*40))
        for bad in ({**m,"expired":True},{**m,"digest":"sha256:"+"f"*64},{**m,"workflow_run":{**m["workflow_run"],"id":101}}):
            with self.assertRaises(Held):x.verify_metadata(bad,"200","a"*64,"100","b"*40)
if __name__=="__main__":unittest.main()
