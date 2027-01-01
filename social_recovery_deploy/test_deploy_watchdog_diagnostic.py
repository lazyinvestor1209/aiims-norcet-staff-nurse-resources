import base64
import copy
import json
import os
from pathlib import Path
import unittest
from unittest import mock
import importlib.util
spec=importlib.util.spec_from_file_location("deploy_watchdog_diagnostic",Path(__file__).with_name("deploy_watchdog_diagnostic.py"))
d=importlib.util.module_from_spec(spec)
spec.loader.exec_module(d)

NEW="f143f86f-71cc-47a8-9b33-ab88e645ed43"
DID="8098b422-9139-4daa-b21a-939b8195ef3d"
MODS=[{"name":"worker.mjs","content_type":d.MIME,"content_base64":base64.b64encode(b"export default {};").decode()}]
class API:
    def __init__(self):
        self.calls=[]; self.latest=d.OLD_VERSION; self.active=d.OLD_VERSION; self.bad_config=False; self.bad_code=False; self.bad_migration=False; self.bad_reconcile=False; self.bad_tag=False; self.changed_worker=False; self.post_migration=False
        self.env={"GH_RECOVERY_TOKEN":{"type":"secret_text"},"RECOVERY_COORDINATOR":{"type":"durable_object_namespace","class_name":"RecoveryCoordinator","namespace_id":"ns"}}
        self.old={"id":d.OLD_VERSION,"env":self.env,"bindings":[dict(v,name=k) for k,v in self.env.items()],
            "exports":{"RecoveryCoordinator":{"type":"durable-object","storage":"sqlite","state":"created"}},
            "compatibility_date":"2026-01-01","migration_tag":"v1"}
        self.new=None; self.bad_exports=False; self.bad_binding_type=False; self.bad_settings=False; self.bad_initial_exact=False; self.bad_candidate_metadata=False; self.missing_secret=False; self.bad_post_settings=False
    def call(self,m,p,b=None):
        self.calls.append((m,p,copy.deepcopy(b)))
        if p==d.WORKER_PATH:return {"name":d.WORKER,"id":"0"*32,"subdomain":{"enabled":False,"previews_enabled":False},"references":{"domains":[]},"observability":{"enabled":not (self.changed_worker and self.active==NEW)},"updated_on":"later" if self.active==NEW else "earlier","deployed_on":"later" if self.active==NEW else "earlier"}
        if p==d.SCRIPT_PATH+"/settings":
            config=self.old if self.active==d.OLD_VERSION else self.new
            result={k:copy.deepcopy(config[k]) for k in ("bindings","exports","compatibility_date","compatibility_flags") if k in config}
            if self.bad_settings or (self.bad_post_settings and self.active==NEW):
                next(x for x in result["bindings"] if x["name"]=="RECOVERY_COORDINATOR")["namespace_id"]="wrong"
            return result
        if p==d.SCRIPT_PATH+"/secrets/GH_RECOVERY_TOKEN":
            return {"name":"GH_RECOVERY_TOKEN","type":"plain_text" if self.missing_secret else "secret_text"}
        if p==d.SCRIPT_PATH+"/schedules":return {"schedules":[{"cron":"*/5 * * * *"}]}
        if p==d.SCRIPT_PATH+"/deployments" and m=="GET":return {"deployments":[{"versions":[{"version_id":self.active,"percentage":100}]}]}
        if p==d.WORKER_PATH+"/versions/latest":return copy.deepcopy(self.old if self.latest==d.OLD_VERSION else self.new)
        if p.endswith("?deploy=false") and m=="PATCH":
            assert set(b)=={"main_module","modules"}
            self.new=copy.deepcopy(self.old)
            self.new.update(id=NEW,main_module=b["main_module"],modules=copy.deepcopy(b["modules"]))
            self.latest=NEW
            self.new.pop("migration_tag") # documented omission until deploy
            if self.bad_migration:self.new["migrations"]={"new_tag":"v2","deleted_classes":["RecoveryCoordinator"]}
            if self.bad_reconcile:self.new["exports_reconciliation"]={"deleted":["RecoveryCoordinator"]}
            if self.bad_tag:self.new["migration_tag"]="v2"
            if self.bad_config:self.new["env"]["RECOVERY_COORDINATOR"]["namespace_id"]="other"
            if self.bad_exports:self.new["exports"]={"Other":{"type":"durable-object","storage":"sqlite"}}
            if self.bad_binding_type:self.new["bindings"][0]["type"]="plain_text"
            if self.bad_candidate_metadata:
                self.new["env"]["RECOVERY_COORDINATOR"]["namespace_id"]="other"
                next(x for x in self.new["bindings"] if x["name"]=="RECOVERY_COORDINATOR")["namespace_id"]="other"
            if self.bad_code:self.new["modules"][0]["content_base64"]="bad"
            return {"id":NEW}
        if p.endswith(d.OLD_VERSION+"?include=modules"):
            value=copy.deepcopy(self.old)
            if self.bad_initial_exact:
                value["env"]["RECOVERY_COORDINATOR"]["namespace_id"]="different"
                next(x for x in value["bindings"] if x["name"]=="RECOVERY_COORDINATOR")["namespace_id"]="different"
            return value
        if p.endswith(NEW+"?include=modules"):return copy.deepcopy(self.new)
        if p==d.SCRIPT_PATH+"/deployments" and m=="POST":
            assert b=={"strategy":"percentage","versions":[{"version_id":NEW,"percentage":100}]}
            self.active=NEW; self.new["migration_tag"]="v1"
            if self.post_migration:self.new["exports_reconciliation"]={"updated":["RecoveryCoordinator"]}
            return {"id":DID,"strategy":"percentage","versions":[{"version_id":NEW,"percentage":100}]}
        raise AssertionError("unexpected request")
    def writes(self):
        return [m for m,_,_ in self.calls if m!="GET"]

class Tests(unittest.TestCase):
    def test_exact_deploy_with_config_and_content_readback(self):
        api=API();self.assertEqual(d.deploy(api,MODS),NEW)
        self.assertEqual(api.writes(),["PATCH","POST"])
        self.assertEqual(api.active,NEW)
    def test_observed_absent_exports_and_local_script_name(self):
        api=API();api.old.pop("exports")
        next(x for x in api.old["bindings"] if x["name"]=="RECOVERY_COORDINATOR")["script_name"]=d.WORKER
        self.assertEqual(d.deploy(api,MODS),NEW)
        self.assertEqual(api.writes(),["PATCH","POST"])
        self.assertNotIn("exports",api.new)
    def test_unexpected_or_null_exports_fail_before_write(self):
        for exports in (None,{},{"Other":{"type":"durable-object","storage":"sqlite"}},{"RecoveryCoordinator":{"type":"durable-object","storage":"kv"}}):
            api=API();api.old["exports"]=exports
            with self.assertRaises(d.Hold):d.deploy(api,MODS)
            self.assertEqual(api.writes(),[])
    def test_initial_binding_projections_and_settings_and_secret_held(self):
        for kind in ("bad_settings","bad_initial_exact","missing_secret"):
            api=API();api.old.pop("exports");setattr(api,kind,True)
            with self.assertRaises(d.Hold):d.deploy(api,MODS)
            self.assertEqual(api.writes(),[])
        for drift in ("namespace_id","type","unknown"):
            api=API();api.old.pop("exports")
            do=next(x for x in api.old["bindings"] if x["name"]=="RECOVERY_COORDINATOR")
            do[drift]="drift"
            with self.assertRaises(d.Hold):d.deploy(api,MODS)
            self.assertEqual(api.writes(),[])
    def test_candidate_drift_fails_before_deploy(self):
        for kind in ("bad_exports","bad_binding_type","bad_candidate_metadata"):
            api=API();api.old.pop("exports");setattr(api,kind,True)
            with self.assertRaises(d.Hold):d.deploy(api,MODS)
            self.assertEqual(api.writes(),["PATCH"])
            self.assertEqual(api.active,d.OLD_VERSION)
    def test_post_settings_must_stay_same(self):
        api=API();api.old.pop("exports");api.bad_post_settings=True
        with self.assertRaises(d.Hold):d.deploy(api,MODS)
        self.assertEqual(api.writes(),["PATCH","POST"])
    def test_wrong_active_or_latest_stops_before_write(self):
        for kind in ("active","latest"):
            api=API();setattr(api,kind,NEW)
            if kind=="latest":api.new={"id":NEW}
            with self.assertRaises(d.Hold):d.deploy(api,MODS)
            self.assertEqual(api.writes(),[])
    def test_bad_inherited_config_or_module_stops_before_deploy(self):
        for kind in ("bad_config","bad_code"):
            api=API();setattr(api,kind,True)
            with self.assertRaises(d.Hold):d.deploy(api,MODS)
            self.assertEqual(api.writes(),["PATCH"])
            self.assertEqual(api.active,d.OLD_VERSION)
    def test_candidate_migration_and_reconciliation_block_before_post(self):
        for kind in ("bad_migration","bad_reconcile","bad_tag"):
            api=API();setattr(api,kind,True)
            with self.assertRaises(d.Hold):d.deploy(api,MODS)
            self.assertEqual(api.writes(),["PATCH"])
            self.assertEqual(api.active,d.OLD_VERSION)
    def test_full_worker_config_must_stay_equal_after_deploy(self):
        api=API();api.changed_worker=True
        with self.assertRaises(d.Hold):d.deploy(api,MODS)
        self.assertEqual(api.writes(),["PATCH","POST"])
    def test_post_reconciliation_must_remain_empty(self):
        api=API();api.post_migration=True
        with self.assertRaises(d.Hold):d.deploy(api,MODS)
        self.assertEqual(api.writes(),["PATCH","POST"])
    def test_no_secret_and_armed_fail_before_write(self):
        for mode in ("plain","armed"):
            api=API()
            if mode=="plain":api.old["env"]["GH_RECOVERY_TOKEN"]={"type":"plain_text"}
            else:api.old["env"]["RECOVERY_ARMED"]={"type":"plain_text","text":"true"}
            with self.assertRaises(d.Hold):d.deploy(api,MODS)
            self.assertEqual(api.writes(),[])
    def test_untrusted_context_fails(self):
        good={"GITHUB_EVENT_NAME":"workflow_dispatch","GITHUB_REPOSITORY":d.REPO,
              "GITHUB_REPOSITORY_ID":d.REPO_ID,"GITHUB_REF":"refs/heads/main","GITHUB_ACTOR":d.OWNER,
              "GITHUB_ACTOR_ID":d.OWNER_ID,"GITHUB_TRIGGERING_ACTOR":d.OWNER,"GITHUB_RUN_ATTEMPT":"1",
              "GITHUB_WORKFLOW_REF":d.REPO+"/.github/workflows/deploy-watchdog-diagnostic-once.yml@refs/heads/main"}
        d.gate(good)
        for k in good:
            with self.assertRaises(d.Hold):d.gate({**good,k:"wrong"})
    def test_endpoint_allowlist_rejects_all_other_writes(self):
        api=d.Cloudflare("fixtureTokenValueOnly12345",opener=mock.Mock())
        for m,p in (("PUT",d.SCRIPT_PATH+"/secrets"),("PATCH",d.WORKER_PATH+"/versions/latest?deploy=true"),("POST",d.SCRIPT_PATH+"/schedules"),("GET","/workers/other")):
            with self.assertRaises(d.Hold):api.call(m,p)
        api.opener.open.assert_not_called()
    def test_no_retry_if_upload_or_deploy_uncertain(self):
        for fail in ("PATCH","POST"):
            api=API();original=api.call
            def call(m,p,b=None):
                r=original(m,p,b)
                if m==fail:raise d.Hold("uncertain")
                return r
            api.call=call
            with self.assertRaises(d.Hold):d.deploy(api,MODS)
            self.assertEqual(api.writes().count(fail),1)
    def test_source_exact_pin(self):
        root=os.environ.get("DIAGNOSTIC_SOURCE_DIR")
        self.assertIsNotNone(root)
        actual=d.source_modules(Path(root))
        self.assertEqual(len(actual),6)
        self.assertEqual({m["name"] for m in actual},set(d.PINS)-{"wrangler.toml"})

if __name__=="__main__":
    unittest.main()
