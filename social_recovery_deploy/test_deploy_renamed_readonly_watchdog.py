import base64, copy, datetime as dt, os, unittest, tempfile, subprocess
from pathlib import Path
from unittest import mock
import importlib.util
spec=importlib.util.spec_from_file_location('deploy_renamed_readonly_watchdog',Path(__file__).with_name('deploy_renamed_readonly_watchdog.py'))
c=importlib.util.module_from_spec(spec);spec.loader.exec_module(c)
d=c.load_audited()
NEW="f143f86f-71cc-47a8-9b33-ab88e645ed43"
NEW_DEPLOY="8098b422-9139-4daa-b21a-939b8195ef3d"
def mods(raw):
    return [{"name":"worker.mjs","content_type":d.MIME,"content_base64":base64.b64encode(raw).decode("ascii")}]
OLDMODS=mods(b"original fixture");NEWMODS=mods(b"corrected fixture")
class FakeCF:
    def __init__(self):
        self.calls=[];self.active=c.OLD;self.latest=c.OLD;self.did=c.OLD_DEPLOYMENT;self.new=None;self.flags=set()
        env={"GH_RECOVERY_TOKEN":{"type":"secret_text"},"RECOVERY_COORDINATOR":{"type":"durable_object_namespace","class_name":"RecoveryCoordinator","namespace_id":"fixture-ns"}}
        self.old={"id":c.OLD,"env":env,"bindings":[dict(v,name=k) for k,v in env.items()],"compatibility_date":"2026-01-01","compatibility_flags":[],"migration_tag":"v1","main_module":"worker.mjs","modules":OLDMODS,"annotations":{"workers/message":"prior","workers/triggered_by":"upload","workers/tag":"unchanged"}}
    def call(self,m,p,b=None):
        self.calls.append((m,p,copy.deepcopy(b)))
        if p==d.WORKER_PATH:return {"name":d.WORKER,"id":"0"*32,"subdomain":{"enabled":False,"previews_enabled":False},"references":{"domains":[]},"observability":{"enabled":True}}
        if p==d.SCRIPT_PATH+"/schedules":return {"schedules":[{"cron":"* * * * *" if "cron" in self.flags else "*/5 * * * *"}]}
        if p==d.SCRIPT_PATH+"/secrets/GH_RECOVERY_TOKEN":return {"name":"GH_RECOVERY_TOKEN","type":"plain_text" if "secret" in self.flags else "secret_text"}
        if p==d.SCRIPT_PATH+"/deployments" and m=="GET":return {"deployments":[{"id":self.did,"versions":[{"version_id":self.active,"percentage":100}]}]}
        if p==d.SCRIPT_PATH+"/settings":
            v=self.old if self.latest==c.OLD else self.new
            result={k:copy.deepcopy(v[k]) for k in ("bindings","compatibility_date","compatibility_flags","annotations")}
            if self.latest==NEW and "settings" in self.flags:result["unknown_field"]="changed"
            if self.active==NEW and "postsettings" in self.flags:result["unknown_field"]="post-change"
            if self.latest==NEW and "annotation" in self.flags:result["annotations"]["unknown"]=True
            return result
        if p==d.WORKER_PATH+"/versions/latest":return copy.deepcopy(self.old if self.latest==c.OLD else self.new)
        if p.endswith(c.OLD+"?include=modules"):return copy.deepcopy(self.old)
        if p.endswith(NEW+"?include=modules"):return copy.deepcopy(self.new)
        if p==d.WORKER_PATH+"/versions/latest?deploy=false" and m=="PATCH":
            assert b=={"main_module":"worker.mjs","modules":NEWMODS}
            self.new=copy.deepcopy(self.old);self.new.update(id=NEW,modules=NEWMODS,annotations={"workers/triggered_by":"api","workers/tag":"unchanged"})
            self.new.pop("migration_tag");self.latest=NEW
            if "badcode" in self.flags:self.new["modules"]=OLDMODS
            if "migration" in self.flags:self.new["migrations"]={"deleted_classes":["RecoveryCoordinator"]}
            if "binding" in self.flags:self.new["env"]["RECOVERY_COORDINATOR"]["namespace_id"]="different";self.new["bindings"][1]["namespace_id"]="different"
            if "patchunknown" in self.flags:raise d.Hold("ambiguous-patch")
            return {"id":NEW}
        if p==d.SCRIPT_PATH+"/deployments" and m=="POST":
            assert b=={"strategy":"percentage","versions":[{"version_id":NEW,"percentage":100}]}
            if "postnone" in self.flags:raise d.Hold("ambiguous-post-not-active")
            self.active=NEW;self.did=NEW_DEPLOY;self.new["migration_tag"]="v1"
            if "postunknown" in self.flags:raise d.Hold("ambiguous-post-active")
            return {"nonstandard_receipt_shape":True}
        raise AssertionError("unexpected fixture route")
    def writes(self):return [m for m,_,_ in self.calls if m!="GET"]

class TestCorrected(unittest.TestCase):
    def run_once(self,api,fail_stage=False,fail_admit=False,fail_verify=False):
        claims=[]
        def verify(stage=None,candidate=None,admit=None):
            if stage: self.assertIn("stage",claims)
            if admit: self.assertIn("admit",claims);self.assertEqual(candidate,NEW)
            if fail_verify and admit:raise c.Hold("owner-drift")
        def stage():
            if fail_stage:raise c.Hold("stage-exists")
            claims.append("stage");return "a"*40
        def admit(candidate,sha):
            self.assertEqual((candidate,sha),(NEW,"a"*40))
            if fail_admit:raise c.Hold("admission-exists")
            claims.append("admit");return "b"*40
        return c.operate(d,api,OLDMODS,NEWMODS,verify,stage,admit)
    def test_real_source_pins(self):
        old,new=c.corrected_modules(d,Path(os.environ["DIAGNOSTIC_SOURCE_DIR"]),Path(os.environ["RENAME_SOURCE_DIR"]))
        self.assertEqual(len(old),6);self.assertEqual(len(new),6)
        diff={y["name"]:c.blob_sha(base64.b64decode(y["content_base64"])) for x,y in zip(old,new) if x!=y}
        self.assertEqual(diff,c.FIXED_PINS)
        self.assertEqual(c.blob_sha(base64.b64decode(next(x for x in new if x["name"]=="github.mjs")["content_base64"])),c.OLD_CORRECTED_GITHUB)
    def test_real_candidate_natural_cron_entry_no_writes(self):
        _,new=c.corrected_modules(d,Path(os.environ["DIAGNOSTIC_SOURCE_DIR"]),Path(os.environ["RENAME_SOURCE_DIR"]))
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp)
            for module in new:(folder/module["name"]).write_bytes(base64.b64decode(module["content_base64"],validate=True))
            subprocess.run(["node",str(Path(__file__).with_name("test_renamed_audit_entry.mjs")),str(folder),str(Path(os.environ["RENAME_SOURCE_DIR"]).parent)],check=True,timeout=20)
    def test_exact_one_patch_one_post(self):
        api=FakeCF();result=self.run_once(api)
        self.assertTrue(result["deploymentConfirmed"]);self.assertEqual(result["candidate"],NEW);self.assertEqual(api.writes(),["PATCH","POST"])
    def test_nonstandard_or_ambiguous_post_result_readback_only(self):
        api=FakeCF();api.flags.add("postunknown");result=self.run_once(api)
        self.assertTrue(result["deploymentConfirmed"]);self.assertFalse(result["postTransportAcknowledged"]);self.assertEqual(api.writes(),["PATCH","POST"])
    def test_ambiguous_post_not_active_never_replay(self):
        api=FakeCF();api.flags.add("postnone")
        with self.assertRaises((c.Hold,d.Hold)):self.run_once(api)
        self.assertEqual(api.writes(),["PATCH","POST"]);self.assertEqual(api.active,c.OLD)
    def test_ambiguous_patch_never_replay(self):
        api=FakeCF();api.flags.add("patchunknown")
        with self.assertRaises((c.Hold,d.Hold)):self.run_once(api)
        self.assertEqual(api.writes(),["PATCH"])
    def test_preflight_wrong_active_id(self):
        for k in ("active","did","latest"):
            api=FakeCF();setattr(api,k,NEW)
            with self.assertRaises((c.Hold,d.Hold,AttributeError)):self.run_once(api)
            self.assertEqual(api.writes(),[])
    def test_config_secret_cron_arming_before_write(self):
        for flag in ("cron","secret"):
            api=FakeCF();api.flags.add(flag)
            with self.assertRaises((c.Hold,d.Hold)):self.run_once(api)
            self.assertEqual(api.writes(),[])
        api=FakeCF();api.old["env"]["RECOVERY_ARMED"]={"type":"plain_text","text":"true"}
        with self.assertRaises((c.Hold,d.Hold)):self.run_once(api)
        self.assertEqual(api.writes(),[])
    def test_candidate_drift_no_deploy(self):
        for flag in ("badcode","migration","binding","settings","annotation"):
            api=FakeCF();api.flags.add(flag)
            with self.assertRaises((c.Hold,d.Hold)):self.run_once(api)
            self.assertEqual(api.writes(),["PATCH"])
    def test_post_config_drift_held_no_replay(self):
        api=FakeCF();api.flags.add("postsettings")
        with self.assertRaises((c.Hold,d.Hold)):self.run_once(api)
        self.assertEqual(api.writes(),["PATCH","POST"])
    def test_claim_failures_no_corresponding_write(self):
        for kw,writes in (({"fail_stage":True},[]),({"fail_admit":True},["PATCH"]),({"fail_verify":True},["PATCH"])):
            api=FakeCF()
            with self.assertRaises(c.Hold):self.run_once(api,**kw)
            self.assertEqual(api.writes(),writes)
    def test_fixed_claim_paths_and_distinct_receipts(self):
        env={"GITHUB_SHA":"a"*40,"GITHUB_RUN_ID":"12345"};e={"event":"issue_comment","comment_id":1,"comment_created_at":"2027-01-02T01:00:00Z"}
        s=c.claim_data(env,e,c.STAGE);a=c.claim_data(env,e,c.ADMIT,NEW,"b"*40)
        self.assertNotEqual(s,a);self.assertEqual(a["candidate"],NEW)
        self.assertNotIn(c.STAGE,[p[0] for p in c.PRIOR_CLAIMS]);self.assertNotIn(c.ADMIT,[p[0] for p in c.PRIOR_CLAIMS])
        with self.assertRaises(c.Hold):c.claim_data(env,e,c.ADMIT,c.OLD,"b"*40)
    def test_transport_rejects_old_claim_write_and_other_endpoints(self):
        gh=c.GitHub("fixture-only-token",opener=mock.Mock())
        for m,p,b in (("DELETE",c.refpath(c.PRIOR_CLAIMS[0][0]),None),("POST","/git/refs",{"ref":c.PRIOR_CLAIMS[0][0],"sha":"a"*40}),("PATCH",c.refpath(c.STAGE),{}),("POST","/issues/1148/comments",{"body":"x"})):
            with self.assertRaises(c.Hold):gh.call(m,p,b)
        gh.opener.open.assert_not_called()
    def test_exact_owner_context_unauthorized_manual_or_replay(self):
        now=dt.datetime(2027,1,2,1,0,10,tzinfo=dt.timezone.utc)
        who={"id":c.OWNER_ID,"login":c.OWNER}
        env={"GITHUB_REPOSITORY":c.REPO,"GITHUB_REPOSITORY_ID":str(c.REPO_ID),"GITHUB_REPOSITORY_OWNER_ID":str(c.OWNER_ID),"GITHUB_REF":"refs/heads/main","GITHUB_ACTOR":c.OWNER,"GITHUB_ACTOR_ID":str(c.OWNER_ID),"GITHUB_TRIGGERING_ACTOR":c.OWNER,"GITHUB_RUN_ATTEMPT":"1","GITHUB_WORKFLOW_REF":c.REPO+"/"+c.WORKFLOW+"@refs/heads/main","GITHUB_SHA":"a"*40,"GITHUB_RUN_ID":"12345","GITHUB_EVENT_NAME":"issue_comment"}
        payload={"action":"created","repository":{"id":c.REPO_ID,"full_name":c.REPO,"default_branch":"main","owner":who},"sender":who,"issue":{"number":c.ISSUE,"id":c.ISSUE_ID,"locked":True,"state":"open","user":who},"comment":{"id":1,"user":who,"author_association":"OWNER","body":c.COMMAND,"created_at":"2027-01-02T01:00:00Z","updated_at":"2027-01-02T01:00:00Z"}}
        self.assertEqual(c.gate(env,payload,now)["comment_id"],1)
        for k in ("GITHUB_EVENT_NAME","GITHUB_RUN_ATTEMPT","GITHUB_ACTOR","GITHUB_REF","GITHUB_WORKFLOW_REF"):
            with self.assertRaises(c.Hold):c.gate({**env,k:"wrong"},payload,now)
        with self.assertRaises(c.Hold):c.gate(env,{**payload,"issue":{**payload["issue"],"locked":False}},now)
        with self.assertRaises(c.Hold):c.gate(env,{**payload,"comment":{**payload["comment"],"body":"other"}},now)
        with self.assertRaises(c.Hold):c.gate(env,payload,now+dt.timedelta(minutes=16))
    def test_claim_reserve_readback_collision_and_wrong_raw(self):
        class FakeGH:
            def __init__(self):
                self.ref={};self.blobs={};self.trees={};self.commits={};self.posts=[]
            def call(self,m,p,b=None,absent_ok=False):
                if m=="POST":
                    self.posts.append(p)
                    if p=="/git/blobs":
                        raw=base64.b64decode(b["content"]);sha=c.blob_sha(raw);self.blobs[sha]=raw;return {"sha":sha}
                    if p=="/git/trees":
                        sha="c"*40;self.trees[sha]=b["tree"];return {"sha":sha}
                    if p=="/git/commits":
                        sha="d"*40;self.commits[sha]=b;return {"sha":sha}
                    if p=="/git/refs":
                        if b["ref"] in self.ref:raise c.Hold("ref-collision")
                        self.ref[b["ref"]]=b["sha"];return {"ref":b["ref"],"object":{"sha":b["sha"],"type":"commit"}}
                if p.startswith("/git/ref/"):
                    ref="refs/"+p.removeprefix("/git/ref/")
                    if ref not in self.ref and absent_ok:return None
                    return {"ref":ref,"object":{"type":"commit","sha":self.ref[ref]}}
                if p.startswith("/git/commits/"):
                    sha=p.rsplit("/",1)[1];v=self.commits[sha];return {"sha":sha,"parents":[],"tree":{"sha":v["tree"]}}
                if p.startswith("/git/trees/"):
                    sha=p.rsplit("/",1)[1];return {"sha":sha,"truncated":False,"tree":[{**r,"size":len(self.blobs[r["sha"]])} for r in self.trees[sha]]}
                if p.startswith("/git/blobs/"):
                    sha=p.rsplit("/",1)[1];raw=self.blobs[sha];return {"sha":sha,"size":len(raw),"encoding":"base64","content":base64.b64encode(raw).decode()}
                raise AssertionError("unknown fixture route")
        api=FakeGH();env={"GITHUB_SHA":"a"*40,"GITHUB_RUN_ID":"12345"};event={"event":"issue_comment","comment_id":1,"comment_created_at":"2027-01-02T01:00:00Z"}
        sha=c.reserve(api,env,event,c.STAGE,lambda:None)
        raw=c.receipt(c.claim_data(env,event,c.STAGE))
        self.assertEqual(c.read_orphan(api,c.STAGE,sha,expected_raw=raw),raw)
        self.assertEqual(api.posts,["/git/blobs","/git/trees","/git/commits","/git/refs"])
        with self.assertRaises(c.Hold):c.reserve(api,env,event,c.STAGE,lambda:None)
        self.assertEqual(len(api.posts),4)
        with self.assertRaises(c.Hold):c.read_orphan(api,c.STAGE,sha,expected_raw=b"changed")
if __name__=="__main__":unittest.main()
