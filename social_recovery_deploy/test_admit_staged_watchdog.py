import base64,copy,datetime as dt,json,unittest
from unittest import mock
import importlib.util
from pathlib import Path
spec=importlib.util.spec_from_file_location("admit_staged_watchdog",Path(__file__).with_name("admit_staged_watchdog.py"))
w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w)

class Fake:
    def __init__(self,env,event):
        self.env=env;self.event=event;self.ref=None;self.head=env["GITHUB_SHA"];self.writes=[];self.calls=[];self.unknown=False
        self.tree="1"*40;self.commit="2"*40;self.raw=w.receipt_bytes(env,event);self.blob=w.blob_sha(self.raw)
        self.issue={"number":w.ISSUE,"id":w.ISSUE_ID,"locked":True,"state":"open","user":{"id":w.OWNER_ID,"login":w.OWNER}}
        self.comment={"id":event["comment_id"],"body":w.COMMAND,"created_at":event["comment_created_at"],"updated_at":event["comment_created_at"],"author_association":"OWNER","user":self.issue["user"],"issue_url":w.API+"/issues/"+str(w.ISSUE)}
    def call(self,m,p,b=None,**kw):
        self.calls.append((m,p))
        if m=="POST":self.writes.append(p)
        if p=="/git/ref/heads/main":return {"ref":"refs/heads/main","object":{"type":"commit","sha":self.head}}
        if p==w.claim_path():return self.ref
        if p=="/issues/"+str(w.ISSUE):return copy.deepcopy(self.issue)
        if p.startswith("/issues/comments/"):return copy.deepcopy(self.comment)
        if p=="/git/blobs":
            assert base64.b64decode(b["content"])==self.raw
            return {"sha":self.blob}
        if p=="/git/trees":return {"sha":self.tree}
        if p=="/git/commits":
            assert b["parents"]==[]
            return {"sha":self.commit}
        if p=="/git/refs":
            assert b=={"ref":w.CLAIM,"sha":self.commit}
            if self.ref is not None:raise w.Hold("already-claimed")
            self.ref={"ref":w.CLAIM,"object":{"type":"commit","sha":self.commit}}
            if self.unknown:raise w.Hold("uncertain")
            return self.ref
        if p=="/git/commits/"+self.commit:return {"sha":self.commit,"parents":[],"message":"Reserve ONE exact staged read-only candidate admission; no replay","tree":{"sha":self.tree}}
        if p=="/git/trees/"+self.tree:return {"sha":self.tree,"truncated":False,"tree":[{"path":"receipt.json","mode":"100644","type":"blob","sha":self.blob,"size":len(self.raw)}]}
        if p=="/git/blobs/"+self.blob:return {"sha":self.blob,"encoding":"base64","size":len(self.raw),"content":base64.b64encode(self.raw).decode()}
        raise AssertionError(p)
class Tests(unittest.TestCase):
    def setUp(self):
        self.patch=mock.patch.object(w,"ISSUE",1234);self.patch.start();self.addCleanup(self.patch.stop)
        self.now=dt.datetime(2027,1,2,2,0,tzinfo=dt.timezone.utc)
        self.env={"GITHUB_REPOSITORY":w.REPO,"GITHUB_REPOSITORY_ID":str(w.REPO_ID),"GITHUB_REF":"refs/heads/main","GITHUB_ACTOR":w.OWNER,"GITHUB_ACTOR_ID":str(w.OWNER_ID),"GITHUB_TRIGGERING_ACTOR":w.OWNER,"GITHUB_RUN_ATTEMPT":"1","GITHUB_WORKFLOW_REF":w.REPO+"/"+w.WORKFLOW+"@refs/heads/main","GITHUB_SHA":"a"*40,"GITHUB_RUN_ID":"42","GITHUB_EVENT_NAME":"issue_comment"}
        owner={"id":w.OWNER_ID,"login":w.OWNER};created="2027-01-02T01:55:00Z"
        self.payload={"action":"created","repository":{"id":w.REPO_ID,"full_name":w.REPO,"default_branch":"main","owner":owner},"sender":owner,"issue":{"number":w.ISSUE,"id":w.ISSUE_ID,"locked":True,"state":"open","user":owner},"comment":{"id":10,"user":owner,"author_association":"OWNER","body":w.COMMAND,"created_at":created,"updated_at":created}}
        self.ev=w.gate(self.env,self.payload,self.now)
        self.api=Fake(self.env,self.ev)
    def test_actual_exact_trigger(self):
        self.assertEqual(self.ev,{"event":"issue_comment","comment_id":10,"comment_created_at":"2027-01-02T01:55:00Z"})
        with self.assertRaises(w.Hold):w.gate({**self.env,"GITHUB_EVENT_NAME":"workflow_dispatch"},{},self.now)
    def test_invalid_context_and_events(self):
        for k in self.env:
            with self.assertRaises(w.Hold):w.gate({**self.env,k:"invalid"},self.payload,self.now)
        for obj,key,val in (("issue","locked",False),("issue","number",2),("issue","id",2),("issue","state","closed"),("issue","pull_request",{}),("comment","body","run"),("comment","updated_at","later"),("comment","author_association","MEMBER"),("repository","id",2),("sender","id",2)):
            p=copy.deepcopy(self.payload);p[obj][key]=val
            with self.assertRaises(w.Hold):w.gate(self.env,p,self.now)
        with self.assertRaises(w.Hold):w.gate(self.env,self.payload,self.now+dt.timedelta(minutes=16))
        with self.assertRaises(w.Hold):w.gate(self.env,self.payload,self.now-dt.timedelta(minutes=6))
    def test_exact_claim_once(self):
        self.assertEqual(w.reserve(self.api,self.env,self.ev),self.api.commit)
        self.assertEqual(self.api.writes,["/git/blobs","/git/trees","/git/commits","/git/refs"])
        n=len(self.api.writes)
        with self.assertRaises(w.Hold):w.reserve(self.api,self.env,self.ev)
        other={**self.env,"GITHUB_RUN_ID":"43"}
        ev=w.gate(other,self.payload,self.now)
        with self.assertRaises(w.Hold):w.reserve(self.api,other,ev)
        self.assertEqual(len(self.api.writes),n)
    def test_unknown_create_holds_and_blocks_next(self):
        self.api.unknown=True
        with self.assertRaises(w.Hold):w.reserve(self.api,self.env,self.ev)
        self.assertEqual(self.api.writes.count("/git/refs"),1)
        with self.assertRaises(w.Hold):w.reserve(self.api,self.env,self.ev)
        self.assertEqual(self.api.writes.count("/git/refs"),1)
    def test_live_comment_and_main_drift(self):
        for key,value in (("body","modified"),("updated_at","modified")):
            a=Fake(self.env,self.ev);a.comment[key]=value
            with self.assertRaises(w.Hold):w.reserve(a,self.env,self.ev)
            self.assertEqual(a.writes,[])
        a=Fake(self.env,self.ev);a.head="c"*40
        with self.assertRaises(w.Hold):w.reserve(a,self.env,self.ev)
        self.assertEqual(a.writes,[])
    def test_claim_receipt_ref_and_run_tampering(self):
        w.reserve(self.api,self.env,self.ev)
        for env in ({**self.env,"GITHUB_RUN_ID":"43"},{**self.env,"GITHUB_SHA":"b"*40}):
            with self.assertRaises(w.Hold):w.verify_claim(self.api,env,self.ev,self.api.commit)
        self.api.ref["object"]["sha"]="b"*40
        with self.assertRaises(w.Hold):w.verify_claim(self.api,self.env,self.ev,self.api.commit)
    def test_exact_audited_helper(self):
        self.assertEqual(w.load_audited().SOURCE,w.SOURCE)
    def test_accept_legacy_and_long_stateless_tokens_without_format_length_guess(self):
        legacy="fixtureToken"+"X"*29
        stateless="ghs_12345_"+("A"*200)+"."+("B"*1000)+"."+("C"*400)
        for token in (legacy,stateless):
            transport=mock.Mock()
            w.GitHub(token,opener=transport)
            transport.open.assert_not_called()
        for token in ("",None,"a b","a\nb","a\rb","a\x00b","न","a:b"):
            with self.assertRaises(w.Hold):w.GitHub(token,opener=mock.Mock())
        self.assertEqual(w.COMMAND,"activate-staged-readonly-watchdog-99100870-once")
        p=copy.deepcopy(self.payload);p["comment"]["body"]="deploy-reviewed-watchdog-diagnostic-2d35d1fe-authfix1-once"
        with self.assertRaises(w.Hold):w.gate(self.env,p,self.now)
    def test_no_non_allowlisted_api(self):
        api=w.GitHub("fixture-token-for-no-network",opener=mock.Mock())
        for m,p,b in (("POST","/issues",{}),("DELETE",w.claim_path(),{}),("PATCH","/git/refs",{}),("GET","/repos/other",None)):
            with self.assertRaises(w.Hold):api.call(m,p,b)
        api.opener.open.assert_not_called()
    def test_strict_duplicate_json(self):
        with self.assertRaises(w.Hold):w.strict(b'{"x":1,"x":2}')


class API:
    def __init__(self,d):
        self.d=d;self.calls=[];self.mod=[{"name":"worker.mjs","content_type":d.MIME,"content_base64":"fixture"}]
        self.env={"GH_RECOVERY_TOKEN":{"type":"secret_text"},"RECOVERY_COORDINATOR":{"type":"durable_object_namespace","class_name":"RecoveryCoordinator","namespace_id":"private-namespace-fixture"}}
        self.old={"id":w.OLD,"env":self.env,"bindings":[dict(v,name=k) for k,v in self.env.items()],"compatibility_date":"2026-01-01","migration_tag":"v1","annotations":{"workers/message":"private-old-annotation","workers/triggered_by":"upload"}}
        self.new=copy.deepcopy(self.old);self.new.update(id=w.CANDIDATE,main_module="worker.mjs",modules=self.mod,annotations={"workers/triggered_by":"private-server-trigger"});self.new.pop("migration_tag")
        self.settings={k:copy.deepcopy(self.new[k]) for k in ("bindings","compatibility_date","annotations")};self.settings["unknown-sensitive-key"]={"value":"private-setting-value"}
        self.active=w.OLD;self.latest=w.CANDIDATE;self.secret={"name":"GH_RECOVERY_TOKEN","type":"secret_text"};self.cron="*/5 * * * *";self.route=False
    def call(self,m,path,body=None):
        self.calls.append((m,path));assert m=="GET" and body is None
        if path==self.d.WORKER_PATH:return {"name":w.WORKER,"id":"a"*32,"subdomain":{"enabled":self.route,"previews_enabled":False},"references":{"domains":[]},"observability":{"enabled":True}}
        if path==self.d.SCRIPT_PATH+"/schedules":return {"schedules":[{"cron":self.cron}]}
        if path==self.d.SCRIPT_PATH+"/deployments":return {"deployments":[{"versions":[{"version_id":self.active,"percentage":100}]}]}
        if path==self.d.WORKER_PATH+"/versions/latest":return copy.deepcopy(self.new if self.latest==w.CANDIDATE else self.old)
        if path==self.d.WORKER_PATH+"/versions/"+w.OLD+"?include=modules":return copy.deepcopy(self.old)
        if path==self.d.WORKER_PATH+"/versions/"+w.CANDIDATE+"?include=modules":return copy.deepcopy(self.new)
        if path==self.d.SCRIPT_PATH+"/settings":return copy.deepcopy(self.settings)
        if path==self.d.SCRIPT_PATH+"/secrets/GH_RECOVERY_TOKEN":return copy.deepcopy(self.secret)
        raise AssertionError("unexpected GET")

REVIEWED_REPORT=json.loads("{\"active_is_expected_old\":true,\"candidate_is_not_active\":true,\"candidate_module_pins_match\":true,\"deployment_authorized\":false,\"existing_worker_no_public_routes_and_five_minute_cron\":true,\"known_two_bindings_secret_metadata_no_arming\":true,\"latest_is_exact_candidate\":true,\"legacy_settings_vs_candidate_known_fields\":{\"fields\":{\"annotations\":{\"equal\":true,\"left\":\"object\",\"right\":\"object\"},\"bindings\":{\"equal\":true,\"left\":\"object\",\"right\":\"object\"},\"compatibility_date\":{\"equal\":true,\"left\":\"string\",\"right\":\"string\"},\"compatibility_flags\":{\"equal\":false,\"left\":\"array\",\"right\":\"absent\"},\"created_on\":{\"equal\":false,\"left\":\"absent\",\"right\":\"string\"},\"logpush\":{\"equal\":false,\"left\":\"boolean\",\"right\":\"absent\"},\"migration_tag\":{\"equal\":false,\"left\":\"absent\",\"right\":\"string\"},\"observability\":{\"equal\":false,\"left\":\"object\",\"right\":\"absent\"},\"placement\":{\"equal\":false,\"left\":\"object\",\"right\":\"absent\"},\"tags\":{\"equal\":false,\"left\":\"array\",\"right\":\"absent\"},\"tail_consumers\":{\"equal\":false,\"left\":\"array\",\"right\":\"absent\"},\"usage_model\":{\"equal\":true,\"left\":\"string\",\"right\":\"string\"}},\"unknown_left_count\":0,\"unknown_right_count\":0,\"whole_equal\":false},\"legacy_settings_vs_old_known_fields\":{\"fields\":{\"annotations\":{\"equal\":false,\"left\":\"object\",\"right\":\"object\"},\"bindings\":{\"equal\":true,\"left\":\"object\",\"right\":\"object\"},\"compatibility_date\":{\"equal\":true,\"left\":\"string\",\"right\":\"string\"},\"compatibility_flags\":{\"equal\":false,\"left\":\"array\",\"right\":\"absent\"},\"created_on\":{\"equal\":false,\"left\":\"absent\",\"right\":\"string\"},\"logpush\":{\"equal\":false,\"left\":\"boolean\",\"right\":\"absent\"},\"migration_tag\":{\"equal\":false,\"left\":\"absent\",\"right\":\"string\"},\"observability\":{\"equal\":false,\"left\":\"object\",\"right\":\"absent\"},\"placement\":{\"equal\":false,\"left\":\"object\",\"right\":\"absent\"},\"tags\":{\"equal\":false,\"left\":\"array\",\"right\":\"absent\"},\"tail_consumers\":{\"equal\":false,\"left\":\"array\",\"right\":\"absent\"},\"usage_model\":{\"equal\":true,\"left\":\"string\",\"right\":\"string\"}},\"unknown_left_count\":0,\"unknown_right_count\":0,\"whole_equal\":false},\"no_migration_plan_or_reconciliation\":true,\"old_vs_candidate_annotations\":{\"fields\":{\"workers/message\":{\"equal\":false,\"left\":\"string\",\"right\":\"absent\"},\"workers/triggered_by\":{\"equal\":false,\"left\":\"string\",\"right\":\"string\"}},\"unknown_left_count\":0,\"unknown_right_count\":0,\"whole_equal\":false},\"original_claim_retained\":true,\"pre_patch_raw_settings_unavailable\":true,\"read_only\":true,\"repeat_current_settings_secret_and_worker_stable\":true,\"settings_vs_candidate_annotations\":{\"fields\":{\"workers/triggered_by\":{\"equal\":true,\"left\":\"string\",\"right\":\"string\"}},\"unknown_left_count\":0,\"unknown_right_count\":0,\"whole_equal\":true},\"settings_vs_old_annotations\":{\"fields\":{\"workers/message\":{\"equal\":false,\"left\":\"absent\",\"right\":\"string\"},\"workers/triggered_by\":{\"equal\":false,\"left\":\"string\",\"right\":\"string\"}},\"unknown_left_count\":0,\"unknown_right_count\":0,\"whole_equal\":false},\"stable_version_config_equal\":true}")
class CandidateTests(unittest.TestCase):
    def setUp(self):
        self.d=w.load_audited();self.p=w.load_probe();self.api=API(self.d)
    def post(self,api):
        post=mock.Mock()
        def perform():
            api.active=w.CANDIDATE;api.new["migration_tag"]="v1"
            return "fixture-deployment-receipt"
        post.deploy.side_effect=perform
        return post
    def test_exact_proof_and_single_post(self):
        self.assertEqual(w.projected_digest(REVIEWED_REPORT),w.PROBE_DIGEST)
        post=self.post(self.api);verify=mock.Mock()
        with mock.patch.object(self.p,"observe",return_value=REVIEWED_REPORT):
            self.assertEqual(w.activate(self.d,self.p,self.api,post,self.api.mod,verify),"fixture-deployment-receipt")
        post.deploy.assert_called_once_with();self.assertEqual(verify.call_count,3)
        self.assertTrue(all(m=="GET" for m,_ in self.api.calls))
    def test_preflight_hold_no_post(self):
        for mutate in (lambda a:setattr(a,"active",w.CANDIDATE),lambda a:setattr(a,"latest",w.OLD),lambda a:a.new.update(modules=[]),lambda a:a.new.update(migrations={"bad":True}),lambda a:a.new.update(env={}),lambda a:a.settings.update(annotations=a.old["annotations"]),lambda a:a.secret.update(value="never print"),lambda a:setattr(a,"route",True),lambda a:setattr(a,"cron","* * * * *")):
            a=API(self.d);mutate(a);post=self.post(a)
            with mock.patch.object(self.p,"observe",return_value=REVIEWED_REPORT):
                with self.assertRaises((w.Hold,self.d.Hold)):w.activate(self.d,self.p,a,post,a.mod,lambda:None)
            post.deploy.assert_not_called()
        post=self.post(self.api)
        with mock.patch.object(self.p,"observe",return_value={**REVIEWED_REPORT,"candidate_module_pins_match":False}):
            with self.assertRaises(w.Hold):w.activate(self.d,self.p,self.api,post,self.api.mod,lambda:None)
        post.deploy.assert_not_called()
    def test_full_setting_drift_before_and_after_post_holds(self):
        post=self.post(self.api);initial=self.api.call;reads=0
        def drift(m,path,b=None):
            nonlocal reads
            if path==self.d.SCRIPT_PATH+"/settings":
                reads+=1
                if reads>1:self.api.settings["unknown-sensitive-key"]={"new":True}
            return initial(m,path,b)
        self.api.call=drift
        with mock.patch.object(self.p,"observe",return_value=REVIEWED_REPORT):
            with self.assertRaises(w.Hold):w.activate(self.d,self.p,self.api,post,self.api.mod,lambda:None)
        post.deploy.assert_not_called()
        a=API(self.d);post=self.post(a)
        def badpost():
            a.active=w.CANDIDATE;a.new["migration_tag"]="v1";a.settings["unknown-sensitive-key"]={"drift":True}
            return "fixture-receipt"
        post.deploy.side_effect=badpost
        with mock.patch.object(self.p,"observe",return_value=REVIEWED_REPORT):
            with self.assertRaises(w.Hold):w.activate(self.d,self.p,a,post,a.mod,lambda:None)
        post.deploy.assert_called_once_with()
    def test_one_post_transport_exact_body_and_no_replay(self):
        url="https://api.cloudflare.com/client/v4/accounts/"+w.ACCOUNT+"/workers/scripts/"+w.WORKER+"/deployments"
        receipt={"strategy":"percentage","versions":[{"version_id":w.CANDIDATE,"percentage":100}],"id":"aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee"}
        class Reply:
            status=200
            def __enter__(s):return s
            def __exit__(s,*args):pass
            def geturl(s):return url
            def read(s,n):return json.dumps({"success":True,"result":receipt}).encode()
        o=mock.Mock();o.open.return_value=Reply();post=w.OnePost("fixture-only-token",o)
        self.assertEqual(post.deploy(),receipt["id"])
        req=o.open.call_args.args[0];self.assertEqual(req.method,"POST");self.assertEqual(req.full_url,url);self.assertEqual(json.loads(req.data),{"strategy":"percentage","versions":[{"version_id":w.CANDIDATE,"percentage":100}]})
        with self.assertRaises(w.Hold):post.deploy()
        o.open.assert_called_once()
    def test_ambiguous_post_never_replayed(self):
        o=mock.Mock();o.open.side_effect=OSError("fixture")
        post=w.OnePost("fixture-only-token",o)
        for _ in range(2):
            with self.assertRaises(w.Hold):post.deploy()
        o.open.assert_called_once()
    def test_original_claim_and_exact_prior_runs(self):
        raw="{\"account\":\"ecc9af7f38d772200122739c634457e0\",\"comment_created_at\":\"2027-01-02T02:13:43Z\",\"comment_id\":8296534695,\"event\":\"issue_comment\",\"head\":\"7812b8e9117b9d56262b1c47b92198cb5610f669\",\"issue\":1148,\"old_version\":\"b9382580-5ac6-4b76-b68b-95d50d9c4e1b\",\"repo\":\"lazyinvestor1209/aiims-norcet-staff-nurse-resources\",\"run_attempt\":1,\"run_id\":\"53234346384\",\"schema\":1,\"source\":\"2d35d1fe0d164ee6d0bf615fefc46342c7b43c0c\",\"status\":\"claimed-do-not-replay\",\"worker\":\"sarkaripe-recovery-watchdog\"}\n".encode()
        class GH:
            drift=False
            def call(s,m,path):
                assert m=="GET"
                if path=="/git/ref/"+w.ORIGINAL_CLAIM.removeprefix("refs/"):return {"ref":w.ORIGINAL_CLAIM,"object":{"type":"commit","sha":w.ORIGINAL_COMMIT}}
                if path=="/git/commits/"+w.ORIGINAL_COMMIT:return {"sha":w.ORIGINAL_COMMIT,"parents":[],"tree":{"sha":w.ORIGINAL_TREE}}
                if path=="/git/trees/"+w.ORIGINAL_TREE:return {"sha":w.ORIGINAL_TREE,"truncated":False,"tree":[{"path":"receipt.json","mode":"100644","type":"blob","sha":w.ORIGINAL_BLOB}]}
                if path=="/git/blobs/"+w.ORIGINAL_BLOB:return {"sha":w.ORIGINAL_BLOB,"encoding":"base64","size":len(raw),"content":base64.b64encode(raw).decode()}
                common={"run_attempt":1,"event":"issue_comment","status":"completed","actor":{"id":w.OWNER_ID},"triggering_actor":{"id":w.OWNER_ID}}
                if path=="/actions/runs/"+str(w.PRIOR_RUN):return {**common,"id":w.PRIOR_RUN,"head_sha":w.PRIOR_HEAD,"conclusion":"failure","path":".github/workflows/deploy-watchdog-diagnostic-once.yml"}
                if path=="/actions/runs/"+str(w.PROBE_RUN):return {**common,"id":w.PROBE_RUN,"head_sha":w.PROBE_HEAD,"conclusion":"failure" if s.drift else "success","path":".github/workflows/probe-staged-watchdog-99100870.yml"}
                if path.endswith("/jobs"):
                    rows=[(164854651689,"claim","success"),(164854783993,"deploy","failure"),(164854653450,"offline","skipped")] if str(w.PRIOR_RUN) in path else [(164856974149,"inspect","success"),(164856975428,"fixtures","skipped")]
                    return {"total_count":len(rows),"jobs":[{"id":n,"name":name,"conclusion":c,"status":"completed"} for n,name,c in rows]}
                raise AssertionError("path")
        gh=GH();w.verify_prior_evidence(gh);gh.drift=True
        with self.assertRaises(w.Hold):w.verify_prior_evidence(gh)
    def test_cannot_create_original_claim(self):
        o=mock.Mock();api=w.GitHub("fixture-token",opener=o)
        with self.assertRaises(w.Hold):api.call("POST","/git/refs",{"ref":w.ORIGINAL_CLAIM,"sha":"a"*40})
        o.open.assert_not_called()
if __name__=="__main__":unittest.main()
