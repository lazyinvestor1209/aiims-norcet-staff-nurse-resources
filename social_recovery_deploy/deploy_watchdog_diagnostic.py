"""One-time reviewed Worker code-only deployment. No SDK or third-party dependencies."""
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import sys
from urllib import error, request

ACCOUNT = "ecc9af7f38d772200122739c634457e0"
WORKER = "sarkaripe-recovery-watchdog"
SOURCE = "2d35d1fe0d164ee6d0bf615fefc46342c7b43c0c"
OLD_VERSION = "b9382580-5ac6-4b76-b68b-95d50d9c4e1b"
REPO = "lazyinvestor1209/aiims-norcet-staff-nurse-resources"
OWNER = "lazyinvestor1209"
OWNER_ID = "360935507"
REPO_ID = "1471139370"
BASE = "https://api.cloudflare.com/client/v4/accounts/" + ACCOUNT + "/workers"
WORKER_PATH = "/workers/" + WORKER
SCRIPT_PATH = "/scripts/" + WORKER
MIME = "application/javascript+module"
PINS = {
    "worker.mjs": "68f536f0e811c53221d61d117aa455551b8ea99f",
    "audit.mjs": "c5a6788bd401e17e1b0a5a8112893f55c5a6b376",
    "github.mjs": "7c479c04d8dc39342296c88f4e3a836e74159603",
    "registry.mjs": "9e0b0e0cc3bdea2cd49c2d5701de04a057167bb1",
    "contract.mjs": "fe24280720cca2f72dac2858733a2d4d1977c19d",
    "ledger.mjs": "a14739662969c096f9c41e66fffc671b98d14592",
    "wrangler.toml": "6778f8cf11dfd3f2c33d0e8c04425b61cb137c0d",
}
CONFIG_KEYS = ("env", "bindings", "exports", "compatibility_date", "compatibility_flags",
               "limits", "assets", "usage_model", "placement", "cache_options", "package_dependencies", "containers")
UUID = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")

class Hold(Exception):
    pass

def require(ok, reason):
    if not ok:
        raise Hold(reason)

def gate(env):
    expected={"GITHUB_EVENT_NAME":"workflow_dispatch","GITHUB_REPOSITORY":REPO,
              "GITHUB_REPOSITORY_ID":REPO_ID,"GITHUB_REF":"refs/heads/main",
              "GITHUB_ACTOR":OWNER,"GITHUB_ACTOR_ID":OWNER_ID,
              "GITHUB_TRIGGERING_ACTOR":OWNER,"GITHUB_RUN_ATTEMPT":"1",
              "GITHUB_WORKFLOW_REF":REPO+"/.github/workflows/deploy-watchdog-diagnostic-once.yml@refs/heads/main"}
    require(all(env.get(k)==v for k,v in expected.items()),"unauthorized-workflow-context")

def sha_blob(data):
    return hashlib.sha1(("blob "+str(len(data))+"\0").encode()+data).hexdigest()

def source_modules(root):
    root=Path(root)
    mods=[]
    for name,pin in PINS.items():
        p=root/name
        require(p.is_file() and not p.is_symlink(),"source-file-missing")
        data=p.read_bytes()
        require(0<len(data)<250_000 and sha_blob(data)==pin,"source-blob-mismatch")
        if name.endswith(".mjs"):
            mods.append({"name":name,"content_type":MIME,"content_base64":base64.b64encode(data).decode("ascii")})
    return mods

class NoRedirect(request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        return None

class Cloudflare:
    def __init__(self,token,opener=None):
        require(isinstance(token,str) and 20<=len(token)<=300 and re.fullmatch(r"[A-Za-z0-9_-]+",token),"missing-or-invalid-deploy-token")
        self.token=token
        self.opener=opener or request.build_opener(request.ProxyHandler({}),NoRedirect())
    def call(self,method,path,body=None):
        # This isn't a generic Cloudflare client. Only the specific existing
        # Worker endpoints used by this reviewed deployment are reachable.
        allowed_get={WORKER_PATH,WORKER_PATH+"/versions/latest",
                     SCRIPT_PATH+"/schedules",SCRIPT_PATH+"/deployments",
                     SCRIPT_PATH+"/settings",SCRIPT_PATH+"/secrets/GH_RECOVERY_TOKEN"}
        version_get=method=="GET" and re.fullmatch(re.escape(WORKER_PATH)+r"/versions/"+UUID.pattern+r"\?include=modules",path)
        allowed_write=(method,path) in {("PATCH",WORKER_PATH+"/versions/latest?deploy=false"),
                                         ("POST",SCRIPT_PATH+"/deployments")}
        require((method=="GET" and (path in allowed_get or version_get)) or allowed_write,"endpoint-not-approved")
        data=None if body is None else json.dumps(body,separators=(",",":")).encode()
        req=request.Request(BASE+path,data=data,method=method,headers={"Authorization":"Bearer "+self.token,
            "Accept":"application/json","Content-Type":"application/json","User-Agent":"reviewed-watchdog-diagnostic-deploy"})
        try:
            with self.opener.open(req,timeout=45) as res:
                require(res.status==200,"unexpected-http-status")
                raw=res.read(8_000_001)
                require(len(raw)<=8_000_000,"response-too-large")
                payload=json.loads(raw)
        except error.HTTPError as exc:
            # Never show token, URL, raw body, response headers, or reason text.
            raise Hold("cloudflare-http-"+str(exc.code)) from None
        except (OSError,ValueError,TypeError):
            raise Hold("cloudflare-outcome-unconfirmed") from None
        require(isinstance(payload,dict) and payload.get("success") is True and "result" in payload,"cloudflare-response-unconfirmed")
        return payload["result"]

def get_worker(api):
    w=api.call("GET",WORKER_PATH)
    require(isinstance(w,dict) and w.get("name")==WORKER and re.fullmatch(r"[0-9a-f]{32}",str(w.get("id",""))),"existing-worker-not-confirmed")
    sub=w.get("subdomain")
    require(isinstance(sub,dict) and sub.get("enabled") is False and sub.get("previews_enabled") is False,"unexpected-public-worker-route")
    refs=w.get("references",{})
    require(isinstance(refs,dict) and not refs.get("domains"),"unexpected-custom-domain")
    return w

def worker_config(w):
    # Only documented mutable deployment/update timestamps can differ.
    return {k:v for k,v in w.items() if k not in ("updated_on","deployed_on")}

def get_schedules(api):
    rows=api.call("GET",SCRIPT_PATH+"/schedules")
    require(isinstance(rows,dict) and isinstance(rows.get("schedules"),list),"cron-read-unconfirmed")
    crons=rows["schedules"]
    require(len(crons)==1 and crons[0].get("cron")=="*/5 * * * *","unexpected-cron-config")
    return [r["cron"] for r in crons]

def active_version(api):
    out=api.call("GET",SCRIPT_PATH+"/deployments")
    require(isinstance(out,dict) and isinstance(out.get("deployments"),list) and out["deployments"],"deployment-read-unconfirmed")
    versions=out["deployments"][0].get("versions")
    require(isinstance(versions,list) and len(versions)==1 and versions[0].get("percentage")==100 and UUID.fullmatch(str(versions[0].get("version_id",""))),"unexpected-gradual-or-invalid-deployment")
    return versions[0]["version_id"]

def binding_map(rows):
    require(isinstance(rows,list),"binding-array-unconfirmed")
    out={}
    for row in rows:
        require(isinstance(row,dict) and isinstance(row.get("name"),str),"binding-entry-unconfirmed")
        name=row["name"]
        require(name not in out,"duplicate-binding")
        out[name]={k:v for k,v in row.items() if k!="name"}
    return out

def binding_identity(bindings):
    # Live owner-authorized probe confirmed exactly these two bindings.
    # Unknown additions, including any RECOVERY_ARMED override, are held.
    require(isinstance(bindings,dict) and set(bindings)=={"GH_RECOVERY_TOKEN","RECOVERY_COORDINATOR"},"unexpected-binding-inventory")
    secret=bindings["GH_RECOVERY_TOKEN"]; do=bindings["RECOVERY_COORDINATOR"]
    require(isinstance(secret,dict) and secret.get("type")=="secret_text" and not any(k in secret for k in ("text","value")),"recovery-token-not-secret")
    require(isinstance(do,dict) and do.get("type")=="durable_object_namespace" and do.get("class_name")=="RecoveryCoordinator" and do.get("script_name") in (None,WORKER),"unexpected-do-binding")
    namespace=do.get("namespace_id")
    require(isinstance(namespace,str) and bool(namespace) and len(namespace)<=256,"do-namespace-unconfirmed")
    # Different endpoint schemas may omit the local script name; compare the
    # same normalized identity while preserving all original fields per endpoint.
    return ("secret_text","durable_object_namespace","RecoveryCoordinator",WORKER,namespace)

def normalized_binding_metadata(bindings):
    binding_identity(bindings)
    return {
        "GH_RECOVERY_TOKEN": dict(bindings["GH_RECOVERY_TOKEN"]),
        "RECOVERY_COORDINATOR": {**bindings["RECOVERY_COORDINATOR"],"script_name":WORKER},
    }

def verify_exports(obj):
    # The GA read schema documents optional exports. Owner probe confirms the
    # field absent on all three live read surfaces. Explicit null/empty/unknown
    # exports are NOT equivalent to absence. A present export must be exact.
    if "exports" not in obj:
        return
    exports=obj["exports"]
    require(isinstance(exports,dict) and set(exports)=={"RecoveryCoordinator"},"unexpected-exports-inventory")
    export=exports["RecoveryCoordinator"]
    require(isinstance(export,dict) and export.get("type")=="durable-object" and export.get("storage")=="sqlite" and export.get("state","created")=="created" and set(export)<={"type","storage","state"},"unexpected-do-export")

def stable_config(version):
    require(isinstance(version,dict),"version-metadata-unconfirmed")
    env=version.get("env"); rows=version.get("bindings")
    require(isinstance(env,dict),"binding-metadata-unconfirmed")
    mapped=binding_map(rows)
    require(normalized_binding_metadata(env)==normalized_binding_metadata(mapped),"binding-projections-disagree")
    verify_exports(version)
    require(version.get("compatibility_date")=="2026-01-01","unexpected-compatibility-date")
    # Preserve key presence separately and compare entire returned env/array,
    # including namespace IDs and all other metadata, in memory only.
    config={k:version[k] for k in CONFIG_KEYS if k in version}
    config["bindings"]=sorted(rows,key=lambda b:b["name"])
    return config

def get_settings(api,version):
    settings=api.call("GET",SCRIPT_PATH+"/settings")
    require(isinstance(settings,dict),"script-settings-unconfirmed")
    mapped=binding_map(settings.get("bindings"))
    require(normalized_binding_metadata(mapped)==normalized_binding_metadata(version.get("env")),"settings-bindings-disagree")
    require(settings.get("compatibility_date")==version.get("compatibility_date") and settings.get("compatibility_flags",[])==version.get("compatibility_flags",[]),"settings-compatibility-disagrees")
    verify_exports(settings)
    require(("exports" in settings)==("exports" in version) and settings.get("exports")==version.get("exports"),"settings-exports-disagree")
    secret=api.call("GET",SCRIPT_PATH+"/secrets/GH_RECOVERY_TOKEN")
    require(isinstance(secret,dict) and secret.get("name")=="GH_RECOVERY_TOKEN" and secret.get("type")=="secret_text" and not any(k in secret for k in ("text","value")),"secret-metadata-unconfirmed")
    # Do not print settings, bindings, secret metadata, or namespace.
    return {**settings,"bindings":sorted(settings["bindings"],key=lambda b:b["name"])},secret

def verify_no_migration(version, *, deployed=False):
    # Cloudflare documents that migration_tag is omitted on an undeployed
    # version. Before POST, reject any conflicting tag or planned migration,
    # and any nonempty reconciliation operation/warning. Once deployed, v1
    # must be present. Never infer absence of destructive migration from tag alone.
    tag=version.get("migration_tag")
    require(tag=="v1" if deployed else tag in (None,"v1"),"migration-tag-mismatch")
    require(version.get("migrations") in (None,{}),"unexpected-migration-plan")
    rec=version.get("exports_reconciliation")
    require(rec is None or (isinstance(rec,dict) and all(isinstance(v,list) and not v for v in rec.values())),"unexpected-exports-reconciliation")

def verify_modules(version,mods):
    require(version.get("main_module")=="worker.mjs" and isinstance(version.get("modules"),list),"new-module-read-unconfirmed")
    actual=version["modules"]
    require(len(actual)==len(mods),"unexpected-module-count")
    expected={m["name"]:m for m in mods}
    seen=set()
    for m in actual:
        name=m.get("name")
        require(name in expected and name not in seen and m.get("content_type")==MIME and m.get("content_base64")==expected[name]["content_base64"],"new-module-bytes-mismatch")
        seen.add(name)

def deploy(api,mods):
    existing=get_worker(api); schedules=get_schedules(api)
    require(active_version(api)==OLD_VERSION,"active-version-changed-no-write")
    old=api.call("GET",WORKER_PATH+"/versions/latest")
    require(old.get("id")==OLD_VERSION,"latest-version-changed-no-write")
    config=stable_config(old)
    verify_no_migration(old,deployed=True)
    old_exact=api.call("GET",WORKER_PATH+"/versions/"+OLD_VERSION+"?include=modules")
    require(old_exact.get("id")==OLD_VERSION and stable_config(old_exact)==config,"initial-version-projections-disagree")
    verify_no_migration(old_exact,deployed=True)
    settings,secret=get_settings(api,old)
    require(active_version(api)==OLD_VERSION and api.call("GET",WORKER_PATH+"/versions/latest").get("id")==OLD_VERSION,"preupload-version-changed")
    # No request containing bindings, vars, secrets, migrations, limits,
    # cron, routes or settings. GA JSON Merge Patch inherits omitted fields.
    # This creates a new version only, NOT a deployment.
    receipt=api.call("PATCH",WORKER_PATH+"/versions/latest?deploy=false",{"main_module":"worker.mjs","modules":mods})
    new=receipt.get("id") if isinstance(receipt,dict) else None
    require(isinstance(new,str) and UUID.fullmatch(new) and new!=OLD_VERSION,"upload-outcome-unconfirmed")
    print("Read-only candidate version created; not deployed:",new,flush=True)
    candidate=api.call("GET",WORKER_PATH+"/versions/"+new+"?include=modules")
    require(candidate.get("id")==new,"version-id-mismatch")
    verify_modules(candidate,mods)
    verify_no_migration(candidate)
    require(stable_config(candidate)==config,"inherited-configuration-mismatch-no-deploy")
    # No second writer; check current active version and latest draft again.
    require(active_version(api)==OLD_VERSION,"active-version-changed-no-deploy")
    old_again=api.call("GET",WORKER_PATH+"/versions/"+OLD_VERSION+"?include=modules")
    require(old_again.get("id")==OLD_VERSION and old_again.get("migration_tag")=="v1" and stable_config(old_again)==config,"active-migration-or-config-changed-no-deploy")
    verify_no_migration(old_again,deployed=True)
    latest=api.call("GET",WORKER_PATH+"/versions/latest")
    require(latest.get("id")==new and stable_config(latest)==config,"latest-version-changed-no-deploy")
    verify_no_migration(latest)
    require(get_settings(api,old_again)==(settings,secret),"active-settings-changed-no-deploy")
    require(worker_config(get_worker(api))==worker_config(existing) and get_schedules(api)==schedules,"worker-config-changed-no-deploy")
    # Deploy exact verified immutable version once. Never force or retry.
    deployed=api.call("POST",SCRIPT_PATH+"/deployments",{"strategy":"percentage","versions":[{"version_id":new,"percentage":100}]})
    require(isinstance(deployed,dict) and UUID.fullmatch(str(deployed.get("id",""))) and deployed.get("strategy")=="percentage" and deployed.get("versions")==[{"version_id":new,"percentage":100}],"deployment-receipt-unconfirmed")
    require(active_version(api)==new,"deployment-readback-unconfirmed")
    post=api.call("GET",WORKER_PATH+"/versions/"+new+"?include=modules")
    require(post.get("id")==new and post.get("migration_tag")=="v1" and stable_config(post)==config,"post-deployment-config-unconfirmed")
    verify_modules(post,mods)
    verify_no_migration(post,deployed=True)
    require(worker_config(get_worker(api))==worker_config(existing) and get_schedules(api)==schedules,"post-deployment-worker-config-unconfirmed")
    require(get_settings(api,post)==(settings,secret),"post-deployment-settings-unconfirmed")
    return new

def main():
    try:
        require(len(sys.argv)==2,"invalid-invocation")
        gate(os.environ)
        mods=source_modules(Path(sys.argv[1]))
        token=os.environ.pop("CF_WATCHDOG_DEPLOY_TOKEN","")
        version=deploy(Cloudflare(token),mods)
        print("Verified exact read-only Worker version active:",version)
        print("Wait for ordinary Cron audit logs. No manual test or publishing.")
    except Hold as exc:
        print("HELD:",str(exc),"; inspect deployment state before retry.",file=sys.stderr)
        return 1
    except Exception:
        print("HELD: unexpected or uncertain outcome; inspect before retry.",file=sys.stderr)
        return 1
    return 0

if __name__=="__main__":
    raise SystemExit(main())
