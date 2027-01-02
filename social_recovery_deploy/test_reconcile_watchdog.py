import copy,datetime as dt,importlib.util,json,unittest
from pathlib import Path
from unittest import mock
spec=importlib.util.spec_from_file_location("reconcile_watchdog",Path(__file__).with_name("reconcile_watchdog.py"))
p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p)
class API:
    def __init__(self,d):
        self.d=d;self.calls=[];self.mod=[{"name":"worker.mjs","content_type":d.MIME,"content_base64":"fixture"}]
        self.env={"GH_RECOVERY_TOKEN":{"type":"secret_text"},"RECOVERY_COORDINATOR":{"type":"durable_object_namespace","class_name":"RecoveryCoordinator","namespace_id":"private-namespace-fixture"}}
        self.old={"id":p.OLD,"env":self.env,"bindings":[dict(v,name=k) for k,v in self.env.items()],"compatibility_date":"2026-01-01","migration_tag":"v1","annotations":{"workers/message":"private-old-annotation","workers/triggered_by":"upload"}}
        self.new=copy.deepcopy(self.old);self.new.update(id=p.CANDIDATE,main_module="worker.mjs",modules=self.mod,annotations={"workers/triggered_by":"private-server-trigger"});self.new.pop("migration_tag")
        self.settings={k:copy.deepcopy(self.new[k]) for k in ("bindings","compatibility_date","annotations")};self.settings["unknown-sensitive-key"]={"value":"private-setting-value"}
        self.active=p.OLD;self.latest=p.CANDIDATE;self.secret={"name":"GH_RECOVERY_TOKEN","type":"secret_text"};self.cron="*/5 * * * *";self.route=False
    def call(self,m,path,body=None):
        self.calls.append((m,path));assert m=="GET" and body is None
        if path==p.W:return {"name":p.WORKER,"id":"a"*32,"subdomain":{"enabled":self.route,"previews_enabled":False},"references":{"domains":[]},"observability":{"enabled":True}}
        if path==p.S+"/schedules":return {"schedules":[{"cron":self.cron}]}
        if path==p.S+"/deployments":return {"deployments":[{"id":"aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee","versions":[{"version_id":self.active,"percentage":100}]}]}
        if path==p.W+"/versions/latest":return copy.deepcopy(self.new if self.latest==p.CANDIDATE else self.old)
        if path==p.W+"/versions/"+p.OLD+"?include=modules":return copy.deepcopy(self.old)
        if path==p.W+"/versions/"+p.CANDIDATE+"?include=modules":return copy.deepcopy(self.new)
        if path==p.S+"/settings":return copy.deepcopy(self.settings)
        if path==p.S+"/secrets/GH_RECOVERY_TOKEN":return copy.deepcopy(self.secret)
        raise AssertionError("unexpected GET")
class Tests(unittest.TestCase):
    def setUp(self):
        self.d=p.load_audited();self.api=API(self.d)
        self.env={"GITHUB_EVENT_NAME":"issue_comment","GITHUB_REPOSITORY":p.REPO,"GITHUB_REPOSITORY_ID":str(p.REPO_ID),"GITHUB_REF":"refs/heads/main","GITHUB_ACTOR":p.OWNER,"GITHUB_ACTOR_ID":str(p.OWNER_ID),"GITHUB_TRIGGERING_ACTOR":p.OWNER,"GITHUB_RUN_ATTEMPT":"1","GITHUB_WORKFLOW_REF":p.REPO+"/"+p.WORKFLOW+"@refs/heads/main","GITHUB_SHA":"a"*40}
        owner={"id":p.OWNER_ID,"login":p.OWNER};stamp="2027-01-02T02:00:00Z"
        self.ev={"action":"created","repository":{"id":p.REPO_ID,"full_name":p.REPO,"default_branch":"main","owner":owner},"sender":owner,"issue":{"number":p.ISSUE,"id":p.ISSUE_ID,"locked":True,"state":"open","user":owner},"comment":{"id":1,"user":owner,"author_association":"OWNER","body":p.COMMAND,"created_at":stamp,"updated_at":stamp}}
        self.now=dt.datetime(2027,1,2,2,5,tzinfo=dt.timezone.utc)
    def fixture_digest(self,a):
        settings=a.settings
        projection={"legacy_settings_vs_old_known_fields":p.projection(self.d,settings,a.old),
          "legacy_settings_vs_candidate_known_fields":p.projection(self.d,settings,a.new),
          "old_vs_candidate_annotations":p.compare(a.old.get("annotations"),a.new.get("annotations"),p.ANNOTATIONS),
          "settings_vs_old_annotations":p.compare(settings.get("annotations"),a.old.get("annotations"),p.ANNOTATIONS),
          "settings_vs_candidate_annotations":p.compare(settings.get("annotations"),a.new.get("annotations"),p.ANNOTATIONS)}
        import hashlib
        return hashlib.sha256(json.dumps(projection,sort_keys=True,separators=(",",":")).encode()).hexdigest()
    def test_both_states_and_get_only_no_values(self):
        for active in (p.OLD,p.CANDIDATE):
            a=API(self.d);a.active=active
            if active==p.CANDIDATE:a.new["migration_tag"]="v1"
            with mock.patch.object(p,"KNOWN_PROJECTION_SHA",self.fixture_digest(a)):
                r=p.observe(self.d,a,a.mod)
            self.assertIs(r["deployment_authorized"],False);self.assertIs(r["historical_pre_post_full_raw_settings_equivalence_not_proven"],True)
            self.assertEqual(r["active_version"],active);self.assertEqual(r["candidate_is_active"],active==p.CANDIDATE)
            self.assertEqual(r["deployment_id"],"aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee")
            self.assertTrue(r["stable_version_config_equal"])
            for string in ("private-namespace-fixture","private-old-annotation","private-server-trigger","private-setting-value","unknown-sensitive-key","fixture"):self.assertNotIn(string,json.dumps(r))
            self.assertTrue(all(m=="GET" for m,_ in a.calls))
    def test_drift_holds_without_write_and_reports_initial_active(self):
        for mutate in (lambda a:setattr(a,"active","unexpected"),lambda a:setattr(a,"latest",p.OLD),lambda a:a.new.update(migrations={"write":True}),lambda a:a.new.update(env={}),lambda a:a.new.update(modules=[]),lambda a:setattr(a,"route",True),lambda a:setattr(a,"cron","* * * * *"),lambda a:a.secret.update(value="never print"),lambda a:a.settings["bindings"].append({"name":"RECOVERY_ARMED","type":"plain_text","text":"true"})):
            a=API(self.d);mutate(a);initial=mock.Mock()
            with self.assertRaises((p.Hold,self.d.Hold)):p.observe(self.d,a,a.mod,initial)
            if a.active in (p.OLD,p.CANDIDATE):initial.assert_called_once()
            self.assertTrue(all(m=="GET" for m,_ in a.calls))
    def test_actual_projection_pin(self):
        import hashlib
        raw="{\"legacy_settings_vs_candidate_known_fields\":{\"fields\":{\"annotations\":{\"equal\":true,\"left\":\"object\",\"right\":\"object\"},\"bindings\":{\"equal\":true,\"left\":\"object\",\"right\":\"object\"},\"compatibility_date\":{\"equal\":true,\"left\":\"string\",\"right\":\"string\"},\"compatibility_flags\":{\"equal\":false,\"left\":\"array\",\"right\":\"absent\"},\"created_on\":{\"equal\":false,\"left\":\"absent\",\"right\":\"string\"},\"logpush\":{\"equal\":false,\"left\":\"boolean\",\"right\":\"absent\"},\"migration_tag\":{\"equal\":false,\"left\":\"absent\",\"right\":\"string\"},\"observability\":{\"equal\":false,\"left\":\"object\",\"right\":\"absent\"},\"placement\":{\"equal\":false,\"left\":\"object\",\"right\":\"absent\"},\"tags\":{\"equal\":false,\"left\":\"array\",\"right\":\"absent\"},\"tail_consumers\":{\"equal\":false,\"left\":\"array\",\"right\":\"absent\"},\"usage_model\":{\"equal\":true,\"left\":\"string\",\"right\":\"string\"}},\"unknown_left_count\":0,\"unknown_right_count\":0,\"whole_equal\":false},\"legacy_settings_vs_old_known_fields\":{\"fields\":{\"annotations\":{\"equal\":false,\"left\":\"object\",\"right\":\"object\"},\"bindings\":{\"equal\":true,\"left\":\"object\",\"right\":\"object\"},\"compatibility_date\":{\"equal\":true,\"left\":\"string\",\"right\":\"string\"},\"compatibility_flags\":{\"equal\":false,\"left\":\"array\",\"right\":\"absent\"},\"created_on\":{\"equal\":false,\"left\":\"absent\",\"right\":\"string\"},\"logpush\":{\"equal\":false,\"left\":\"boolean\",\"right\":\"absent\"},\"migration_tag\":{\"equal\":false,\"left\":\"absent\",\"right\":\"string\"},\"observability\":{\"equal\":false,\"left\":\"object\",\"right\":\"absent\"},\"placement\":{\"equal\":false,\"left\":\"object\",\"right\":\"absent\"},\"tags\":{\"equal\":false,\"left\":\"array\",\"right\":\"absent\"},\"tail_consumers\":{\"equal\":false,\"left\":\"array\",\"right\":\"absent\"},\"usage_model\":{\"equal\":true,\"left\":\"string\",\"right\":\"string\"}},\"unknown_left_count\":0,\"unknown_right_count\":0,\"whole_equal\":false},\"old_vs_candidate_annotations\":{\"fields\":{\"workers/message\":{\"equal\":false,\"left\":\"string\",\"right\":\"absent\"},\"workers/triggered_by\":{\"equal\":false,\"left\":\"string\",\"right\":\"string\"}},\"unknown_left_count\":0,\"unknown_right_count\":0,\"whole_equal\":false},\"settings_vs_candidate_annotations\":{\"fields\":{\"workers/triggered_by\":{\"equal\":true,\"left\":\"string\",\"right\":\"string\"}},\"unknown_left_count\":0,\"unknown_right_count\":0,\"whole_equal\":true},\"settings_vs_old_annotations\":{\"fields\":{\"workers/message\":{\"equal\":false,\"left\":\"absent\",\"right\":\"string\"},\"workers/triggered_by\":{\"equal\":false,\"left\":\"string\",\"right\":\"string\"}},\"unknown_left_count\":0,\"unknown_right_count\":0,\"whole_equal\":false}}".encode()
        self.assertEqual(hashlib.sha256(raw).hexdigest(),p.KNOWN_PROJECTION_SHA)
    def test_transport_rejects_write_and_unapproved_read(self):
        for kind in ("github","cloudflare"):
            o=mock.Mock();api=p.Reader("fixture-only-token",kind,o)
            for m,path,b in (("PATCH",p.W+"/versions/latest?deploy=false",{}),("POST",p.S+"/deployments",{}),("GET","/unknown",None),("GET",p.W,{}),("DELETE",p.CLAIM_PATH,None)):
                with self.assertRaises(p.Hold):api.call(m,path,b)
            o.open.assert_not_called()
    def test_owner_only_exact_event(self):
        self.assertEqual(p.gate(self.env,self.ev,self.now),(1,"2027-01-02T02:00:00Z"))
        for k in self.env:
            with self.assertRaises(p.Hold):p.gate({**self.env,k:"wrong"},self.ev,self.now)
        for o,k,v in (("issue","locked",False),("issue","id",2),("issue","state","closed"),("comment","body","deploy-reviewed-watchdog-diagnostic-2d35d1fe-authfix1-once"),("comment","updated_at","changed"),("sender","id",2)):
            e=copy.deepcopy(self.ev);e[o][k]=v
            with self.assertRaises(p.Hold):p.gate(self.env,e,self.now)
    def test_exact_existing_claim_and_ref_drift(self):
        import base64
        raw="{\"account\":\"ecc9af7f38d772200122739c634457e0\",\"comment_created_at\":\"2027-01-02T02:13:43Z\",\"comment_id\":8296534695,\"event\":\"issue_comment\",\"head\":\"7812b8e9117b9d56262b1c47b92198cb5610f669\",\"issue\":1148,\"old_version\":\"b9382580-5ac6-4b76-b68b-95d50d9c4e1b\",\"repo\":\"lazyinvestor1209/aiims-norcet-staff-nurse-resources\",\"run_attempt\":1,\"run_id\":\"53234346384\",\"schema\":1,\"source\":\"2d35d1fe0d164ee6d0bf615fefc46342c7b43c0c\",\"status\":\"claimed-do-not-replay\",\"worker\":\"sarkaripe-recovery-watchdog\"}\n".encode()
        class GH:
            drift=False
            def call(s,m,path):
                assert m=="GET"
                if path=="/git/ref/heads/main":return {"ref":"refs/heads/main","object":{"type":"commit","sha":self.env["GITHUB_SHA"]}}
                if path=="/issues/"+str(p.ISSUE):return self.ev["issue"]
                if path=="/issues/comments/1":return {**self.ev["comment"],"issue_url":p.GH_BASE+"/issues/"+str(p.ISSUE)}
                if path==p.CLAIM_PATH:return {"ref":p.CLAIM_REF,"object":{"type":"commit","sha":"b"*40 if s.drift else p.CLAIM_COMMIT}}
                if path=="/git/commits/"+p.CLAIM_COMMIT:return {"sha":p.CLAIM_COMMIT,"parents":[],"tree":{"sha":p.CLAIM_TREE}}
                if path=="/git/trees/"+p.CLAIM_TREE:return {"sha":p.CLAIM_TREE,"truncated":False,"tree":[{"path":"receipt.json","mode":"100644","type":"blob","sha":p.CLAIM_BLOB}]}
                if path=="/git/blobs/"+p.CLAIM_BLOB:return {"sha":p.CLAIM_BLOB,"encoding":"base64","size":len(raw),"content":base64.b64encode(raw).decode()}
                raise AssertionError("unexpected path")
        gh=GH();event=p.gate(self.env,self.ev,self.now)
        p.verify_owner_and_claim(gh,self.env,event)
        gh.drift=True
        with self.assertRaises(p.Hold):p.verify_owner_and_claim(gh,self.env,event)
    def test_annotation_only_comparison_and_unknown_key_secrecy(self):
        a={"workers/message":"secret-like-value","unknown-private-field":"opaque"};b={"workers/message":"another-value"}
        report=p.compare(a,b,p.ANNOTATIONS)
        self.assertFalse(report["whole_equal"]);self.assertFalse(report["fields"]["workers/message"]["equal"]);self.assertEqual(report["unknown_left_count"],1)
        self.assertNotIn("secret-like-value",json.dumps(report));self.assertNotIn("unknown-private-field",json.dumps(report))
    def test_exact_candidate_claim_and_activation_failure_run(self):
        import base64
        raw="{\"account\":\"ecc9af7f38d772200122739c634457e0\",\"candidate\":\"99100870-7de0-44a6-b240-e68177a5bdff\",\"comment_created_at\":\"2027-01-02T02:26:49Z\",\"comment_id\":8296792477,\"event\":\"issue_comment\",\"head\":\"1c8b31304e3b43f21c77bf2d8df464912095c74d\",\"issue\":1148,\"old_version\":\"b9382580-5ac6-4b76-b68b-95d50d9c4e1b\",\"original_claim_commit\":\"6487cc38a7610a27c859786105168a8bd41e4157\",\"prior_run\":53234346384,\"probe_report_sha256\":\"21c47fd3f78a7cf7afa98d205c3f38d815d7fb78a9e10fd800a712f7d28ca088\",\"probe_run\":53235067978,\"repo\":\"lazyinvestor1209/aiims-norcet-staff-nurse-resources\",\"run_attempt\":1,\"run_id\":\"53235735230\",\"schema\":1,\"source\":\"2d35d1fe0d164ee6d0bf615fefc46342c7b43c0c\",\"status\":\"candidate-admission-claimed-do-not-replay\",\"worker\":\"sarkaripe-recovery-watchdog\"}\n".encode()
        class GH:
            drift=False
            def call(s,m,path):
                assert m=="GET"
                if path=="/git/ref/"+p.CANDIDATE_CLAIM_REF.removeprefix("refs/"):return {"ref":p.CANDIDATE_CLAIM_REF,"object":{"type":"commit","sha":"b"*40 if s.drift else p.CANDIDATE_CLAIM_COMMIT}}
                if path=="/git/commits/"+p.CANDIDATE_CLAIM_COMMIT:return {"sha":p.CANDIDATE_CLAIM_COMMIT,"parents":[],"tree":{"sha":p.CANDIDATE_CLAIM_TREE}}
                if path=="/git/trees/"+p.CANDIDATE_CLAIM_TREE:return {"sha":p.CANDIDATE_CLAIM_TREE,"truncated":False,"tree":[{"path":"receipt.json","mode":"100644","type":"blob","sha":p.CANDIDATE_CLAIM_BLOB}]}
                if path=="/git/blobs/"+p.CANDIDATE_CLAIM_BLOB:return {"sha":p.CANDIDATE_CLAIM_BLOB,"encoding":"base64","size":len(raw),"content":base64.b64encode(raw).decode()}
                if path=="/actions/runs/"+str(p.ACTIVATION_RUN):return {"id":p.ACTIVATION_RUN,"head_sha":p.ACTIVATION_HEAD,"event":"issue_comment","path":".github/workflows/admit-staged-watchdog-99100870-once.yml","run_attempt":1,"status":"completed","conclusion":"failure","actor":{"id":p.OWNER_ID},"triggering_actor":{"id":p.OWNER_ID}}
                if path.endswith("/jobs"):return {"total_count":3,"jobs":[{"id":i,"name":n,"conclusion":c,"status":"completed"} for i,n,c in ((164859184513,"claim","success"),(164859186349,"offline","skipped"),(164859328717,"activate","failure"))]}
                raise AssertionError("path")
        gh=GH();p.verify_candidate_claim(gh);gh.drift=True
        with self.assertRaises(p.Hold):p.verify_candidate_claim(gh)
    def test_duplicate_json_rejected(self):
        with self.assertRaises(p.Hold):p.strict(b'{"x":1,"x":2}')
if __name__=="__main__":unittest.main()
