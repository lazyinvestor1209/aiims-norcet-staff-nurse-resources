"""Fixed read-only Cloudflare response-shape probe; never outputs values."""
import json
import os
import re
import sys
from urllib import request,error

ACCOUNT="ecc9af7f38d772200122739c634457e0"
WORKER="sarkaripe-recovery-watchdog"
VERSION="b9382580-5ac6-4b76-b68b-95d50d9c4e1b"
REPO="lazyinvestor1209/aiims-norcet-staff-nurse-resources"
BASE="https://api.cloudflare.com/client/v4/accounts/"+ACCOUNT+"/workers"
W="/workers/"+WORKER
S="/scripts/"+WORKER
PATHS={"active":S+"/deployments","latest":W+"/versions/latest","exact":W+"/versions/"+VERSION,
       "settings":S+"/settings","known-secret":S+"/secrets/GH_RECOVERY_TOKEN"}
NAMES=("GH_RECOVERY_TOKEN","RECOVERY_COORDINATOR","RECOVERY_ARMED")
TYPES=frozenset(("secret_text","durable_object_namespace","plain_text","json","inherit"))
class Hold(Exception): pass
def gate(env):
    wanted={"GITHUB_EVENT_NAME":"workflow_dispatch","GITHUB_REPOSITORY":REPO,"GITHUB_REPOSITORY_ID":"1471139370",
            "GITHUB_REF":"refs/heads/main","GITHUB_ACTOR":"lazyinvestor1209","GITHUB_ACTOR_ID":"360935507",
            "GITHUB_TRIGGERING_ACTOR":"lazyinvestor1209","GITHUB_RUN_ATTEMPT":"1",
            "GITHUB_WORKFLOW_REF":REPO+"/.github/workflows/probe-watchdog-config-once.yml@refs/heads/main"}
    if not all(env.get(k)==v for k,v in wanted.items()):raise Hold("unauthorized-context")
class NoRedirect(request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs): return None
class Reader:
    def __init__(self,token,opener=None):
        if not isinstance(token,str) or not 20<=len(token)<=300 or not re.fullmatch(r"[A-Za-z0-9_-]+",token):raise Hold("missing-token")
        self.token=token
        self.opener=opener or request.build_opener(request.ProxyHandler({}),NoRedirect())
    def get(self,label):
        if label not in PATHS:raise Hold("endpoint-not-approved")
        req=request.Request(BASE+PATHS[label],method="GET",headers={"Authorization":"Bearer "+self.token,
            "Accept":"application/json","User-Agent":"reviewed-worker-readonly-metadata-probe"})
        try:
            with self.opener.open(req,timeout=35) as res:
                if res.status!=200:raise Hold("unexpected-http-status")
                raw=res.read(8_000_001)
                if len(raw)>8_000_000:raise Hold("response-too-large")
                body=json.loads(raw)
        except error.HTTPError as exc: raise Hold("http-"+str(exc.code)) from None
        except (OSError,ValueError,TypeError):raise Hold("response-unconfirmed") from None
        if not isinstance(body,dict) or body.get("success") is not True or "result" not in body:raise Hold("api-response-unconfirmed")
        return body["result"]

MISSING=object()
def shape(value):
    if value is MISSING:return "absent"
    if value is None:return "null"
    if isinstance(value,dict):return "object"
    if isinstance(value,list):return "array"
    if isinstance(value,str):return "string"
    if isinstance(value,bool):return "boolean"
    if isinstance(value,(int,float)):return "number"
    return "other"
def get(obj,key):
    return obj.get(key,MISSING) if isinstance(obj,dict) else MISSING
def bind_type(obj):
    t=get(obj,"type")
    return t if isinstance(t,str) and t in TYPES else "unknown" if obj is not MISSING else "absent"
def binding_summary(source,is_array=False):
    if is_array and isinstance(source,list):
        found={}
        duplicates=False
        for b in source:
            n=get(b,"name")
            if isinstance(n,str) and n in NAMES:
                if n in found:duplicates=True
                found[n]=b
        items=found
    else:
        items=source if isinstance(source,dict) else {}
        duplicates=False
    obj={n:bind_type(items.get(n,MISSING)) for n in NAMES}
    do=items.get("RECOVERY_COORDINATOR",MISSING)
    obj["do_class_match"]=get(do,"class_name")=="RecoveryCoordinator"
    obj["do_namespace_id_present"]=isinstance(get(do,"namespace_id"),str) and bool(get(do,"namespace_id"))
    obj["do_target_current_or_omitted"]=get(do,"script_name") in (MISSING,None,WORKER)
    obj["duplicates_known_names"]=duplicates
    obj["entries"]=len(source) if isinstance(source,(list,dict)) else None
    obj["shape"]=shape(source)
    return obj

def summary(obj):
    # Fixed keys, known binding names/types only, booleans and counts.
    # Never enumerate arbitrary keys, return any values or raw object.
    env=get(obj,"env"); bindings=get(obj,"bindings"); exports=get(obj,"exports")
    coordinator=get(exports,"RecoveryCoordinator")
    return {"shape":shape(obj),"id_matches_observed":get(obj,"id")==VERSION,
            "env":binding_summary(env),"bindings":binding_summary(bindings,True),
            "exports_shape":shape(exports),"do_export_type_match":get(coordinator,"type")=="durable-object",
            "do_export_storage_sqlite":get(coordinator,"storage")=="sqlite",
            "migration_tag_shape":shape(get(obj,"migration_tag")),"migration_tag_matches_v1":get(obj,"migration_tag")=="v1",
            "migrations_shape":shape(get(obj,"migrations")),"migrations_nonempty":bool(get(obj,"migrations")) if isinstance(get(obj,"migrations"),dict) else False,
            "exports_reconciliation_shape":shape(get(obj,"exports_reconciliation")),
            "compatibility_date_matches":get(obj,"compatibility_date")=="2026-01-01",
            "main_module_present":isinstance(get(obj,"main_module"),str),
            "metadata_wrapper_shape":shape(get(obj,"metadata")),"resources_wrapper_shape":shape(get(obj,"resources")),
            "settings_wrapper_shape":shape(get(obj,"settings"))}
def observe(reader):
    deployment=reader.get("active")
    rows=get(deployment,"deployments")
    versions=get(rows[0],"versions") if isinstance(rows,list) and rows else MISSING
    if not isinstance(versions,list) or len(versions)!=1 or get(versions[0],"version_id")!=VERSION or get(versions[0],"percentage")!=100:
        raise Hold("active-version-changed")
    latest=reader.get("latest")
    if get(latest,"id")!=VERSION:raise Hold("latest-version-changed")
    out={"active_version_matches":True,"latest":summary(latest)}
    for label in ("exact","settings","known-secret"):
        try:
            item=reader.get(label)
            if label=="exact" and get(item,"id")!=VERSION:raise Hold("exact-version-mismatch")
            out[label]=({"name_matches":get(item,"name")=="GH_RECOVERY_TOKEN","type":bind_type(item),"shape":shape(item)}
                        if label=="known-secret" else summary(item))
        except Hold as exc:out[label]={"status":str(exc)}
    return out
def main():
    try:
        gate(os.environ)
        token=os.environ.pop("CF_WATCHDOG_DEPLOY_TOKEN","")
        print(json.dumps(observe(Reader(token)),sort_keys=True))
        return 0
    except Hold as exc:print("HELD:",exc,file=sys.stderr);return 1
    except Exception:print("HELD: unexpected-response-shape",file=sys.stderr);return 1
if __name__=="__main__":raise SystemExit(main())
