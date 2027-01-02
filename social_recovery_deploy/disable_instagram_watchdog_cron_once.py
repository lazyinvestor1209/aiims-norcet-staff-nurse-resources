"""One owner-approved, schedule-only retirement. Never change Worker code or bindings."""
import base64,datetime as dt,hashlib,json,os,re,sys
from pathlib import Path
from urllib import request,error

REPO="lazyinvestor1209/test-ai-platform";OWNER=360935507;REPO_ID=1471139370;ISSUE=1148;ISSUE_ID=7441028952
COMMAND="disable-instagram-watchdog-cron-once-20270102";WORKFLOW=".github/workflows/disable-instagram-watchdog-cron-once.yml"
ACCOUNT="ecc9af7f38d772200122739c634457e0";WORKER="sarkaripe-recovery-watchdog"
VERSION="f71da6bf-b2c4-4e0b-9832-9d15a5a517ae";DEPLOYMENT="4c913b7d-1336-4d37-9ce2-f9c036fcbd27"
PINS={"worker.mjs":"1f3c0cddf6cc978b66a08b75101de5710ceeed1d","prospective-worker.mjs":"f3c581564a8fcac27b67b03a476c8231910083f1","audit.mjs":"c5a6788bd401e17e1b0a5a8112893f55c5a6b376","contract.mjs":"b59cb1663b1c664adf3c2bbe353a9f1f72320c96","github.mjs":"8119f763da812a88557b4e43d0914d9e379292e5","ledger.mjs":"a14739662969c096f9c41e66fffc671b98d14592","registry.mjs":"de7f8d922434e5bd3910c362e8adf333e8cf2e4a"}
GH="https://api.github.com/repos/"+REPO;CF="https://api.cloudflare.com/client/v4/accounts/"+ACCOUNT+"/workers"
SCRIPT="/scripts/"+WORKER;WORKER_PATH="/workers/"+WORKER;SCHEDULES=SCRIPT+"/schedules";CRON="*/5 * * * *"
SHA=re.compile("[a-f0-9]{40}")
class Held(Exception):pass
def need(x,reason):
    if not x:raise Held(reason)
def obj(x):return x if isinstance(x,dict) else {}
def owner(x):return obj(x).get("id")==OWNER and obj(x).get("login")=="lazyinvestor1209"
def issue_ok(x):return obj(x).get("number")==ISSUE and x.get("id")==ISSUE_ID and x.get("locked") is True and x.get("state")=="open" and "pull_request" not in x and owner(x.get("user"))
def comment_ok(x):return type(obj(x).get("id")) is int and x["id"]>0 and owner(x.get("user")) and x.get("author_association")=="OWNER" and x.get("body")==COMMAND and x.get("created_at")==x.get("updated_at")
def gate(env,event,now):
    expected={"GITHUB_EVENT_NAME":"issue_comment","GITHUB_REPOSITORY":REPO,"GITHUB_REPOSITORY_ID":str(REPO_ID),"GITHUB_REPOSITORY_OWNER_ID":str(OWNER),"GITHUB_ACTOR":"lazyinvestor1209","GITHUB_ACTOR_ID":str(OWNER),"GITHUB_TRIGGERING_ACTOR":"lazyinvestor1209","GITHUB_REF":"refs/heads/main","GITHUB_RUN_ATTEMPT":"1","GITHUB_WORKFLOW_REF":REPO+"/"+WORKFLOW+"@refs/heads/main"}
    need(all(env.get(k)==v for k,v in expected.items()) and SHA.fullmatch(env.get("GITHUB_SHA","")) is not None,"unauthorized-context")
    r=obj(event.get("repository"));i=obj(event.get("issue"));c=obj(event.get("comment"))
    need(event.get("action")=="created" and r.get("full_name")==REPO and r.get("id")==REPO_ID and owner(r.get("owner")) and r.get("default_branch")=="main" and owner(event.get("sender")) and issue_ok(i) and comment_ok(c),"unauthorized-owner-event")
    try:t=dt.datetime.fromisoformat(c["created_at"].replace("Z","+00:00"));age=(now-t).total_seconds()
    except (ValueError,TypeError,KeyError):raise Held("stale-owner-event")
    need(0<=age<=1800,"stale-owner-event")
    return {"id":c["id"],"stamp":c["created_at"],"head":env["GITHUB_SHA"]}
class NoRedirect(request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None
class Client:
    def __init__(self,kind,token,opener=None):
        need(kind in ("github","cloudflare") and isinstance(token,str) and re.fullmatch(r"[A-Za-z0-9._~+/-]+=*",token),"credential-unavailable")
        self.kind=kind;self.token=token;self.opener=opener or request.build_opener(NoRedirect())
    def call(self,method,path,body=None):
        if self.kind=="github":
            ok=path in ("/git/ref/heads/main","/issues/"+str(ISSUE)) or re.fullmatch(r"/issues/comments/[1-9][0-9]*",path)
            need(method=="GET" and ok and body is None,"github-endpoint-not-approved")
            base=GH
        else:
            allowed=(SCHEDULES,SCRIPT+"/deployments",SCRIPT+"/settings",SCRIPT+"/secrets/GH_RECOVERY_TOKEN",WORKER_PATH,WORKER_PATH+"/versions/"+VERSION+"?include=modules")
            need((method=="GET" and path in allowed and body is None) or (method=="PUT" and path==SCHEDULES and body==[]),"cloudflare-endpoint-not-approved")
            base=CF
        data=None if body is None else json.dumps(body,separators=(",",":")).encode()
        req=request.Request(base+path,data=data,method=method,headers={"Authorization":"Bearer "+self.token,"Accept":"application/json","Content-Type":"application/json","User-Agent":"justmockai-disable-instagram-clock","X-GitHub-Api-Version":"2022-11-28"})
        try:
            with self.opener.open(req,timeout=25) as response:
                need(response.status==200 and response.geturl()==base+path,"response-unconfirmed")
                raw=response.read(8_000_001);need(len(raw)<=8_000_000,"response-limit")
                v=json.loads(raw);need(isinstance(v,dict),"response-shape")
                if self.kind=="cloudflare":
                    need(v.get("success") is True and "result" in v,"cloudflare-response-unconfirmed")
                    return v["result"]
                return v
        except error.HTTPError as e:raise Held("http-"+str(e.code)) from None
        except (OSError,ValueError,TypeError):raise Held("transport-unconfirmed") from None
def verify_owner(gh,e):
    main=gh.call("GET","/git/ref/heads/main");i=gh.call("GET","/issues/"+str(ISSUE));c=gh.call("GET","/issues/comments/"+str(e["id"]))
    need(main.get("ref")=="refs/heads/main" and obj(main.get("object")).get("sha")==e["head"] and obj(main.get("object")).get("type")=="commit","main-drift")
    need(issue_ok(i) and comment_ok(c) and c["id"]==e["id"] and c["created_at"]==e["stamp"] and c.get("issue_url")==GH+"/issues/"+str(ISSUE),"live-owner-event-drift")
def blob(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def verify_modules(v):
    mods=obj(v).get("modules")
    need(v.get("main_module")=="worker.mjs" and isinstance(mods,list) and len(mods)==len(PINS),"module-count-drift")
    seen=set()
    for m in mods:
        name=obj(m).get("name")
        need(name in PINS and name not in seen and m.get("content_type")=="application/javascript+module","module-identity-drift")
        try:raw=base64.b64decode(m["content_base64"],validate=True)
        except (ValueError,TypeError,KeyError):raise Held("module-encoding-drift")
        need(blob(raw)==PINS[name],"module-byte-drift");seen.add(name)
def snapshot(cf):
    d=cf.call("GET",SCRIPT+"/deployments");w=cf.call("GET",WORKER_PATH);v=cf.call("GET",WORKER_PATH+"/versions/"+VERSION+"?include=modules")
    settings=cf.call("GET",SCRIPT+"/settings");secret=cf.call("GET",SCRIPT+"/secrets/GH_RECOVERY_TOKEN")
    ds=obj(d).get("deployments")
    need(isinstance(ds,list) and ds and obj(ds[0]).get("id")==DEPLOYMENT and isinstance(ds[0].get("versions"),list) and len(ds[0]["versions"])==1 and obj(ds[0]["versions"][0]).get("version_id")==VERSION and obj(ds[0]["versions"][0]).get("percentage")==100,"active-deployment-drift")
    # Preserve runtime and private host metadata, never mutate or reveal secret values.
    need(w.get("name")==WORKER and obj(w.get("subdomain")).get("enabled") is False and obj(w.get("subdomain")).get("previews_enabled") is False and obj(w.get("references")).get("domains",[])==[],"worker-route-drift")
    need(v.get("id")==VERSION and v.get("migration_tag")=="v1" and v.get("compatibility_date")=="2026-01-01" and v.get("compatibility_flags",[])==[],"version-config-drift")
    env=obj(v.get("env"));s=obj(env.get("GH_RECOVERY_TOKEN"));b=obj(env.get("RECOVERY_COORDINATOR"))
    need(set(env)=={"GH_RECOVERY_TOKEN","RECOVERY_COORDINATOR"} and s.get("type")=="secret_text" and "text" not in s and "value" not in s and b.get("type")=="durable_object_namespace" and b.get("class_name")=="RecoveryCoordinator" and isinstance(b.get("namespace_id"),str) and bool(b["namespace_id"]),"binding-or-arm-drift")
    need(secret.get("name")=="GH_RECOVERY_TOKEN" and secret.get("type")=="secret_text" and "text" not in secret and "value" not in secret,"secret-metadata-drift")
    verify_modules(v)
    return {"active":ds[0],"worker":{k:x for k,x in w.items() if k not in ("updated_on","deployed_on")},"version":v,"settings":settings,"secret":secret}
def get_crons(cf):
    v=cf.call("GET",SCHEDULES);rows=obj(v).get("schedules")
    need(isinstance(rows,list) and all(isinstance(x,dict) and isinstance(x.get("cron"),str) for x in rows),"schedule-read-drift")
    crons=[x["cron"] for x in rows];need(crons in ([],[CRON]),"unexpected-schedule-inventory")
    return crons
def retire(cf,verify):
    verify();before=snapshot(cf);crons=get_crons(cf)
    need(snapshot(cf)==before and get_crons(cf)==crons,"preflight-drift")
    wrote=False;ack=False
    if crons:
        verify();need(snapshot(cf)==before and get_crons(cf)==[CRON],"immediate-prewrite-drift")
        wrote=True
        try:
            cf.call("PUT",SCHEDULES,[]);ack=True
        except Held:
            # One idempotent request only; transport uncertainty reconciled via GET.
            pass
    need(get_crons(cf)==[] and snapshot(cf)==before,"disable-unconfirmed-no-retry")
    verify();need(get_crons(cf)==[] and snapshot(cf)==before,"post-readback-drift-no-retry")
    return {"worker":WORKER,"workerVersion":VERSION,"deployment":DEPLOYMENT,"scheduleCount":0,"cronDisabled":True,"putAttempted":wrote,"putAcknowledged":ack,"workerCodeBindingsAndSettingsUnchanged":True,"dnsRoutesUntouched":True,"historyStateUntouched":True,"propagationMayTakeMinutes":True}
def main():
    try:
        env=os.environ;payload=json.loads(Path(env["GITHUB_EVENT_PATH"]).read_bytes());e=gate(env,payload,dt.datetime.now(dt.timezone.utc))
        gh=Client("github",env.pop("WATCHDOG_GH_READ_TOKEN",""));cf=Client("cloudflare",env.pop("CF_WATCHDOG_DEPLOY_TOKEN",""))
        def verify():
            need(gate(env,payload,dt.datetime.now(dt.timezone.utc))==e,"owner-event-drift");verify_owner(gh,e)
        print(json.dumps(retire(cf,verify),separators=(",",":")),flush=True);return 0
    except Held as e:print("HELD:",str(e),"; no retry; reconcile with GET only",file=sys.stderr)
    except Exception:print("HELD: unexpected preflight or schedule outcome; no retry",file=sys.stderr)
    return 1
if __name__=="__main__":raise SystemExit(main())
