"""GET-only reconciliation of the uncertain candidate POST; never changes any state."""
import base64,datetime as dt,hashlib,importlib.util,json,os,re,sys
from pathlib import Path
from urllib import error,request

REPO="lazyinvestor1209/aiims-norcet-staff-nurse-resources"
OWNER="lazyinvestor1209";OWNER_ID=360935507;REPO_ID=1471139370
ISSUE=1148;ISSUE_ID=7441028952
COMMAND="reconcile-watchdog-99100870-readonly-once"
WORKFLOW=".github/workflows/reconcile-watchdog-99100870.yml"
ACCOUNT="ecc9af7f38d772200122739c634457e0";WORKER="sarkaripe-recovery-watchdog"
SOURCE="2d35d1fe0d164ee6d0bf615fefc46342c7b43c0c"
OLD="b9382580-5ac6-4b76-b68b-95d50d9c4e1b";CANDIDATE="99100870-7de0-44a6-b240-e68177a5bdff"
CLAIM_REF="refs/heads/watchdog-diagnostic-claims/"+SOURCE
CLAIM_COMMIT="6487cc38a7610a27c859786105168a8bd41e4157"
CLAIM_TREE="915dcedb75f3ad94960b22bb45adeea8bdb46b18"
CLAIM_BLOB="51c05c9e17b81160acf01089b7281d0f9cb844a3"
PRIOR_HEAD="7812b8e9117b9d56262b1c47b92198cb5610f669";PRIOR_RUN="53234346384";PRIOR_COMMENT=8296534695
CF_BASE="https://api.cloudflare.com/client/v4/accounts/"+ACCOUNT+"/workers"
GH_BASE="https://api.github.com/repos/"+REPO
W="/workers/"+WORKER;S="/scripts/"+WORKER
CF_PATHS=frozenset((W,S+"/schedules",S+"/deployments",W+"/versions/latest",W+"/versions/"+OLD+"?include=modules",W+"/versions/"+CANDIDATE+"?include=modules",S+"/settings",S+"/secrets/GH_RECOVERY_TOKEN"))
CLAIM_PATH="/git/ref/"+CLAIM_REF.removeprefix("refs/")
CANDIDATE_CLAIM_REF="refs/heads/watchdog-candidate-admission-claims/"+CANDIDATE
CANDIDATE_CLAIM_COMMIT="cfb7dddbc24c27cf707bcb3b4f2b95e618ef5a51"
CANDIDATE_CLAIM_TREE="85f9c7cb9676ec2e33eebb3458a3abf83e5e6838"
CANDIDATE_CLAIM_BLOB="44c7a7ebb579f11eef7a51e170cd75e1530219c1"
ACTIVATION_RUN=53235735230;ACTIVATION_HEAD="1c8b31304e3b43f21c77bf2d8df464912095c74d";ACTIVATION_COMMENT=8296792477
KNOWN_PROJECTION_SHA="c2cf97858d903828dc201078ebe33ad7745ecb7475f8c7ed91318eb993b8321c"
GH_PATHS=frozenset(("/git/ref/"+CANDIDATE_CLAIM_REF.removeprefix("refs/"),"/git/commits/"+CANDIDATE_CLAIM_COMMIT,"/git/trees/"+CANDIDATE_CLAIM_TREE,"/git/blobs/"+CANDIDATE_CLAIM_BLOB,"/actions/runs/"+str(ACTIVATION_RUN),"/actions/runs/"+str(ACTIVATION_RUN)+"/jobs","/git/ref/heads/main","/issues/"+str(ISSUE),CLAIM_PATH,"/git/commits/"+CLAIM_COMMIT,"/git/trees/"+CLAIM_TREE,"/git/blobs/"+CLAIM_BLOB))
SHA=re.compile(r"[a-f0-9]{40}")
class Hold(Exception):pass
def require(ok,reason):
    if not ok:raise Hold(reason)
def obj(x):return x if isinstance(x,dict) else {}
def owner(x):return obj(x).get("id")==OWNER_ID and obj(x).get("login")==OWNER
def issue_ok(i):return obj(i).get("number")==ISSUE and i.get("id")==ISSUE_ID and i.get("locked") is True and i.get("state")=="open" and "pull_request" not in i and owner(i.get("user"))
def comment_ok(c):return type(obj(c).get("id")) is int and c["id"]>0 and owner(c.get("user")) and c.get("author_association")=="OWNER" and c.get("body")==COMMAND and c.get("created_at")==c.get("updated_at")
def strict(raw):
    def pairs(items):
        out={}
        for k,v in items:
            require(k not in out,"duplicate-json-key")
            out[k]=v
        return out
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=lambda _:(_ for _ in ()).throw(Hold("nonfinite-json")))
def gate(env,p,now):
    expected={"GITHUB_EVENT_NAME":"issue_comment","GITHUB_REPOSITORY":REPO,"GITHUB_REPOSITORY_ID":str(REPO_ID),"GITHUB_REF":"refs/heads/main","GITHUB_ACTOR":OWNER,"GITHUB_ACTOR_ID":str(OWNER_ID),"GITHUB_TRIGGERING_ACTOR":OWNER,"GITHUB_RUN_ATTEMPT":"1","GITHUB_WORKFLOW_REF":REPO+"/"+WORKFLOW+"@refs/heads/main"}
    require(all(env.get(k)==v for k,v in expected.items()) and SHA.fullmatch(env.get("GITHUB_SHA","")),"unauthorized-context")
    r=obj(p.get("repository"));i=obj(p.get("issue"));c=obj(p.get("comment"))
    require(p.get("action")=="created" and r.get("id")==REPO_ID and r.get("full_name")==REPO and r.get("default_branch")=="main" and owner(r.get("owner")) and owner(p.get("sender")) and issue_ok(i) and comment_ok(c),"unauthorized-owner-event")
    date=c.get("created_at")
    require(isinstance(date,str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z",date),"invalid-comment-time")
    require(dt.timedelta(0)<=now-dt.datetime.fromisoformat(date[:-1]+"+00:00")<=dt.timedelta(minutes=30),"stale-comment")
    return c["id"],date
class NoRedirect(request.HTTPRedirectHandler):
    def redirect_request(self,*a,**kw):return None
class Reader:
    def __init__(self,token,kind,opener=None):
        require(kind in ("github","cloudflare"),"transport-kind-rejected")
        require(isinstance(token,str) and re.fullmatch(r"[A-Za-z0-9._~+/-]+=*",token),"missing-or-invalid-read-token")
        self.token=token;self.kind=kind
        self.base=GH_BASE if kind=="github" else CF_BASE
        self.opener=opener or request.build_opener(request.ProxyHandler({}),NoRedirect())
    def call(self,method,path,body=None):
        allowed=path in (GH_PATHS if self.kind=="github" else CF_PATHS)
        if self.kind=="github" and re.fullmatch(r"/issues/comments/[1-9][0-9]*",path):allowed=True
        require(method=="GET" and body is None and allowed,"get-only-endpoint-rejected")
        h={"Authorization":"Bearer "+self.token,"Accept":"application/json","User-Agent":"watchdog-staged-get-only"}
        if self.kind=="github":h.update(Accept="application/vnd.github+json",**{"X-GitHub-Api-Version":"2022-11-28"})
        try:
            with self.opener.open(request.Request(self.base+path,method="GET",headers=h),timeout=30) as r:
                require(r.status==200 and r.geturl()==self.base+path,"get-response-status")
                raw=r.read(8_000_001);require(len(raw)<=8_000_000,"get-response-too-large")
                out=strict(raw);require(isinstance(out,dict),"get-response-shape")
        except error.HTTPError as exc:raise Hold("get-http-"+str(exc.code)) from None
        except (ValueError,OSError,TypeError):raise Hold("get-response-unconfirmed") from None
        if self.kind=="cloudflare":
            require(out.get("success") is True and "result" in out,"cf-response-unconfirmed");return out["result"]
        return out
def verify_owner_and_claim(gh,env,event):
    ref=gh.call("GET","/git/ref/heads/main")
    require(ref.get("ref")=="refs/heads/main" and obj(ref.get("object")).get("sha")==env["GITHUB_SHA"] and obj(ref.get("object")).get("type")=="commit","main-drift")
    i=gh.call("GET","/issues/"+str(ISSUE));c=gh.call("GET","/issues/comments/"+str(event[0]))
    require(issue_ok(i) and comment_ok(c) and c["id"]==event[0] and c["created_at"]==event[1] and c.get("issue_url")==GH_BASE+"/issues/"+str(ISSUE),"owner-event-drift")
    ref=gh.call("GET",CLAIM_PATH)
    require(ref.get("ref")==CLAIM_REF and obj(ref.get("object")).get("type")=="commit" and obj(ref.get("object")).get("sha")==CLAIM_COMMIT,"original-claim-ref-drift")
    c=gh.call("GET","/git/commits/"+CLAIM_COMMIT)
    require(c.get("sha")==CLAIM_COMMIT and c.get("parents")==[] and obj(c.get("tree")).get("sha")==CLAIM_TREE,"original-claim-commit-drift")
    t=gh.call("GET","/git/trees/"+CLAIM_TREE);rows=t.get("tree")
    require(t.get("sha")==CLAIM_TREE and t.get("truncated") is False and isinstance(rows,list) and len(rows)==1 and all(rows[0].get(k)==v for k,v in {"path":"receipt.json","mode":"100644","type":"blob","sha":CLAIM_BLOB}.items()),"original-claim-tree-drift")
    b=gh.call("GET","/git/blobs/"+CLAIM_BLOB)
    require(b.get("sha")==CLAIM_BLOB and b.get("encoding")=="base64","original-claim-blob-drift")
    raw=base64.b64decode("".join(b["content"].split()),validate=True)
    require(hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==CLAIM_BLOB and b.get("size")==len(raw),"original-claim-raw-drift")
    p=strict(raw);expected={"schema":1,"status":"claimed-do-not-replay","repo":REPO,"worker":WORKER,"account":ACCOUNT,"old_version":OLD,"source":SOURCE,"head":PRIOR_HEAD,"run_id":PRIOR_RUN,"run_attempt":1,"event":"issue_comment","issue":ISSUE,"comment_id":PRIOR_COMMENT}
    require(isinstance(p,dict) and all(p.get(k)==v for k,v in expected.items()),"original-claim-receipt-drift")
def verify_candidate_claim(gh):
    ref=gh.call("GET","/git/ref/"+CANDIDATE_CLAIM_REF.removeprefix("refs/"))
    require(ref.get("ref")==CANDIDATE_CLAIM_REF and obj(ref.get("object")).get("type")=="commit" and obj(ref.get("object")).get("sha")==CANDIDATE_CLAIM_COMMIT,"candidate-claim-ref-drift")
    c=gh.call("GET","/git/commits/"+CANDIDATE_CLAIM_COMMIT)
    require(c.get("sha")==CANDIDATE_CLAIM_COMMIT and c.get("parents")==[] and obj(c.get("tree")).get("sha")==CANDIDATE_CLAIM_TREE,"candidate-claim-commit-drift")
    t=gh.call("GET","/git/trees/"+CANDIDATE_CLAIM_TREE);rows=t.get("tree")
    require(t.get("sha")==CANDIDATE_CLAIM_TREE and t.get("truncated") is False and isinstance(rows,list) and len(rows)==1 and all(rows[0].get(k)==v for k,v in {"path":"receipt.json","mode":"100644","type":"blob","sha":CANDIDATE_CLAIM_BLOB}.items()),"candidate-claim-tree-drift")
    b=gh.call("GET","/git/blobs/"+CANDIDATE_CLAIM_BLOB)
    require(b.get("sha")==CANDIDATE_CLAIM_BLOB and b.get("encoding")=="base64","candidate-claim-blob-drift")
    raw=base64.b64decode("".join(b["content"].split()),validate=True)
    require(hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==CANDIDATE_CLAIM_BLOB and b.get("size")==len(raw),"candidate-claim-raw-drift")
    p=strict(raw);expected={"schema":1,"status":"candidate-admission-claimed-do-not-replay","repo":REPO,"worker":WORKER,"account":ACCOUNT,"old_version":OLD,"source":SOURCE,"candidate":CANDIDATE,"original_claim_commit":CLAIM_COMMIT,"head":ACTIVATION_HEAD,"run_id":str(ACTIVATION_RUN),"run_attempt":1,"event":"issue_comment","issue":ISSUE,"comment_id":ACTIVATION_COMMENT,"prior_run":53234346384,"probe_run":53235067978,"probe_report_sha256":"21c47fd3f78a7cf7afa98d205c3f38d815d7fb78a9e10fd800a712f7d28ca088"}
    require(isinstance(p,dict) and all(p.get(k)==v for k,v in expected.items()),"candidate-claim-receipt-drift")
    r=gh.call("GET","/actions/runs/"+str(ACTIVATION_RUN))
    require(all(r.get(k)==v for k,v in {"id":ACTIVATION_RUN,"head_sha":ACTIVATION_HEAD,"event":"issue_comment","path":".github/workflows/admit-staged-watchdog-99100870-once.yml","run_attempt":1,"status":"completed","conclusion":"failure"}.items()) and obj(r.get("actor")).get("id")==OWNER_ID and obj(r.get("triggering_actor")).get("id")==OWNER_ID,"activation-run-evidence-drift")
    jobs=gh.call("GET","/actions/runs/"+str(ACTIVATION_RUN)+"/jobs");rows=jobs.get("jobs")
    expected={164859184513:("claim","success"),164859186349:("offline","skipped"),164859328717:("activate","failure")}
    require(jobs.get("total_count")==3 and isinstance(rows,list) and len(rows)==3 and {x.get("id"):(x.get("name"),x.get("conclusion")) for x in rows}==expected and all(x.get("status")=="completed" for x in rows),"activation-job-evidence-drift")

def load_audited():
    p=Path(__file__).with_name("deploy_watchdog_diagnostic.py")
    raw=p.read_bytes();require(not p.is_symlink() and hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()=="68ef6ddf8968cc2963fb4fe298c7a24e193b2530","audited-helper-drift")
    spec=importlib.util.spec_from_file_location("reviewed_watchdog",p);d=importlib.util.module_from_spec(spec);spec.loader.exec_module(d)
    require((d.SOURCE,d.OLD_VERSION,d.WORKER,d.ACCOUNT)==(SOURCE,OLD,WORKER,ACCOUNT),"audited-pins-drift");return d
MISSING=object()
FIELDS=("annotations","bindings","cache_options","compatibility_date","compatibility_flags","exports","exports_reconciliation","limits","logpush","observability","placement","tags","tail_consumers","usage_model","metadata","created_on","modified_on","updated_on","deployed_on","last_deployed_from","migration_tag","migrations","assets","containers","package_dependencies")
ANNOTATIONS=("workers/message","workers/tag","workers/triggered_by")
def shape(v):
    if v is MISSING:return "absent"
    if v is None:return "null"
    if isinstance(v,bool):return "boolean"
    if isinstance(v,dict):return "object"
    if isinstance(v,list):return "array"
    if isinstance(v,str):return "string"
    if isinstance(v,(int,float)):return "number"
    return "other"
def compare(a,b,keys=FIELDS):
    a=obj(a);b=obj(b);rows={}
    for k in keys:
        x=a.get(k,MISSING);y=b.get(k,MISSING)
        if x is not MISSING or y is not MISSING:
            rows[k]={"left":shape(x),"right":shape(y),"equal":x==y}
    return {"fields":rows,"unknown_left_count":len(set(a)-set(keys)),"unknown_right_count":len(set(b)-set(keys)),"whole_equal":a==b}
def projection(d,settings,version):
    # Show only known fields/equality: normalize binding local script name as audited.
    a=dict(settings);b={k:version[k] for k in FIELDS if k in version}
    if "bindings" in a and "bindings" in b:
        a["bindings"]=d.normalized_binding_metadata(d.binding_map(a["bindings"]))
        b["bindings"]=d.normalized_binding_metadata(d.binding_map(b["bindings"]))
    return compare(a,b)

def active_observation(api):
    raw=api.call("GET",S+"/deployments");rows=obj(raw).get("deployments")
    require(isinstance(rows,list) and bool(rows),"deployment-list-unconfirmed")
    current=obj(rows[0]);versions=current.get("versions")
    require(isinstance(versions,list) and len(versions)==1 and obj(versions[0]).get("percentage")==100,"active-not-single-100-percent")
    v=versions[0].get("version_id");require(v in (OLD,CANDIDATE),"active-neither-pinned-version")
    # Report only approved UUID class and optionally actual receipt UUID, not arbitrary response.
    did=current.get("id")
    return {"active_version":v,"active_percentage":100,"deployment_id":did if isinstance(did,str) and re.fullmatch(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}",did) else None,
            "candidate_is_active":v==CANDIDATE}
def observe(d,api,mods,report_active=lambda _:None):
    active=active_observation(api);report_active(active)
    worker=d.get_worker(api);schedules=d.get_schedules(api)
    latest=api.call("GET",W+"/versions/latest")
    require(latest.get("id")==CANDIDATE,"latest-not-exact-candidate")
    old=api.call("GET",W+"/versions/"+OLD+"?include=modules")
    candidate=api.call("GET",W+"/versions/"+CANDIDATE+"?include=modules")
    require(old.get("id")==OLD and candidate.get("id")==CANDIDATE,"exact-version-id-drift")
    d.verify_no_migration(old,deployed=True);d.verify_no_migration(candidate,deployed=active["candidate_is_active"]);d.verify_no_migration(latest,deployed=active["candidate_is_active"])
    d.verify_modules(candidate,mods)
    config=d.stable_config(old)
    require(d.stable_config(candidate)==config==d.stable_config(latest),"stable-version-config-drift-held")
    settings,secret=d.get_settings(api,candidate)
    require(isinstance(settings.get("annotations"),dict) and settings["annotations"]==candidate.get("annotations")==latest.get("annotations") and settings["annotations"]!=old.get("annotations"),"candidate-annotation-drift")
    projected={"legacy_settings_vs_old_known_fields":projection(d,settings,old),
      "legacy_settings_vs_candidate_known_fields":projection(d,settings,candidate),
      "old_vs_candidate_annotations":compare(old.get("annotations"),candidate.get("annotations"),ANNOTATIONS),
      "settings_vs_old_annotations":compare(settings.get("annotations"),old.get("annotations"),ANNOTATIONS),
      "settings_vs_candidate_annotations":compare(settings.get("annotations"),candidate.get("annotations"),ANNOTATIONS)}
    digest=hashlib.sha256(json.dumps(projected,sort_keys=True,separators=(",",":")).encode()).hexdigest()
    require(digest==KNOWN_PROJECTION_SHA,"reviewed-known-field-projection-drift")
    settings2,secret2=d.get_settings(api,candidate)
    require(active_observation(api)==active and api.call("GET",W+"/versions/latest").get("id")==CANDIDATE,"active-or-latest-drift")
    require(settings==settings2 and secret==secret2 and d.worker_config(d.get_worker(api))==d.worker_config(worker) and d.get_schedules(api)==schedules,"repeat-current-config-secret-worker-cron-drift")
    return {**active,"read_only":True,"deployment_authorized":False,"original_and_candidate_claims_retained":True,
      "latest_is_exact_candidate":True,"candidate_module_pins_match":True,"stable_version_config_equal":True,
      "no_migration_plan_or_reconciliation":True,"candidate_installed_migration_v1":active["candidate_is_active"],
      "existing_worker_no_public_routes_and_five_minute_cron":True,"known_two_bindings_secret_metadata_no_arming":True,
      "repeat_current_settings_secret_and_worker_stable":True,"reviewed_known_field_projection_match":True,
      "historical_pre_post_full_raw_settings_equivalence_not_proven":True,
      "result":"exact-read-only-candidate-confirmed-active" if active["candidate_is_active"] else "old-still-active-candidate-held-no-retry"}
def main():
    try:
        require(len(sys.argv)==2,"invalid-invocation")
        env=os.environ;payload=strict(Path(env["GITHUB_EVENT_PATH"]).read_bytes())
        event=gate(env,payload,dt.datetime.now(dt.timezone.utc))
        d=load_audited();mods=d.source_modules(Path(sys.argv[1]))
        gh=Reader(env.pop("WATCHDOG_GH_READ_TOKEN",""),"github");verify_owner_and_claim(gh,env,event);verify_candidate_claim(gh)
        api=Reader(env.pop("CF_WATCHDOG_DEPLOY_TOKEN",""),"cloudflare")
        report=observe(d,api,mods,lambda v:print("Initial safe active observation:",json.dumps(v,sort_keys=True),flush=True))
        verify_owner_and_claim(gh,env,event);verify_candidate_claim(gh)
        print(json.dumps(report,sort_keys=True));return 0
    except Hold as exc:
        print("HELD GET-only reconciliation:",str(exc),file=sys.stderr)
    except Exception:
        print("HELD GET-only reconciliation: read or audited config check failed; no new deployment.",file=sys.stderr)
    return 1
if __name__=="__main__":raise SystemExit(main())
