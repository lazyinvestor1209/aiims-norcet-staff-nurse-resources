"""Held one-shot owner route for corrected read-only audit only. Never replay."""
import base64, datetime as dt, hashlib, importlib.util, json, os, re, sys
from pathlib import Path
from urllib import error, request

REPO = "lazyinvestor1209/test-ai-platform"
OWNER, OWNER_ID, REPO_ID = "lazyinvestor1209", 360935507, 1471139370
WORKFLOW = ".github/workflows/deploy-harmless-dispatch-smoke-once.yml"
ISSUE, ISSUE_ID = 1148, 7441028952  # dedicated locked owner issue
COMMAND = "deploy-harmless-dispatch-smoke-d0bc93d9-once"
SOURCE = "2d35d1fe0d164ee6d0bf615fefc46342c7b43c0c"
OLD = "f36f28d0-6f26-4746-af5c-7181bd143b33"
OLD_DEPLOYMENT = "3544def1-e4d4-4cf9-a3e3-4604edb7133a"
FIXED_BLOB = "1f3c0cddf6cc978b66a08b75101de5710ceeed1d"
FIXED_PINS = {"worker.mjs": FIXED_BLOB, "prospective-worker.mjs": "f3c581564a8fcac27b67b03a476c8231910083f1"}
ACTIVE_RENAME_PINS = {"registry.mjs":"de7f8d922434e5bd3910c362e8adf333e8cf2e4a","contract.mjs":"b59cb1663b1c664adf3c2bbe353a9f1f72320c96"}
SMOKE_WORKFLOW_BLOB = "894580148c849e226142d66b4d559ba48d7b5a59"
OLD_CORRECTED_GITHUB = "8119f763da812a88557b4e43d0914d9e379292e5"
REVIEWED_HEAD = "e687e8036183e87d37d1d003d0eba96838e1bd32"
WORKER = "sarkaripe-recovery-watchdog"
ACCOUNT = "ecc9af7f38d772200122739c634457e0"
STAGE = "refs/heads/watchdog-smoke-stage-claims/"+FIXED_BLOB
ADMIT = "refs/heads/watchdog-smoke-admission-claims/"+FIXED_BLOB
CLAIMS = (STAGE,ADMIT)
PRIOR_CLAIMS = (( "refs/heads/watchdog-diagnostic-claims/"+SOURCE,"6487cc38a7610a27c859786105168a8bd41e4157","915dcedb75f3ad94960b22bb45adeea8bdb46b18","51c05c9e17b81160acf01089b7281d0f9cb844a3"),("refs/heads/watchdog-candidate-admission-claims/99100870-7de0-44a6-b240-e68177a5bdff","cfb7dddbc24c27cf707bcb3b4f2b95e618ef5a51","85f9c7cb9676ec2e33eebb3458a3abf83e5e6838","44c7a7ebb579f11eef7a51e170cd75e1530219c1"),("refs/heads/watchdog-redirect-stage-claims/"+OLD_CORRECTED_GITHUB,"a34f2325b4071554597c03d0cc0633b31ba1803c","24bc4ceb3033c29d7ea43198070c682f0c96dd50","2cae7e0248ad540c9225b0e19732d9b8bcdf1801"),("refs/heads/watchdog-redirect-admission-claims/"+OLD_CORRECTED_GITHUB,"35e8f5b39a9d410b317e8ad59843cbfa4b841491","c59c7392d601fd69ae55908a21ca301c7ed65afa","1f5e942c7d0d7f885d8892480c34b5a4b306aeed"),("refs/heads/watchdog-rename-stage-claims/de7f8d922434e5bd3910c362e8adf333e8cf2e4a","1b3aa2fb367e40c557787e3fa59b82bd3fe5efe1","b0cc33bfc04778873f041982aa89da3d8a05fb9f","9b38a3a20f2451389c4d68d74d8efe64001f49be"),("refs/heads/watchdog-rename-admission-claims/de7f8d922434e5bd3910c362e8adf333e8cf2e4a","cbada67c7420efa9c851ba8629c47473ccaf2d6b","72db0f7ab484e1b90ac05169437db783316a47d3","c4f9d7f1c24dc222818970d70ed508dccaf622fb"))
SHA = re.compile(r"[a-f0-9]{40}")
DIGITS = re.compile(r"[1-9][0-9]*")
STAMP = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z")
API = "https://api.github.com/repos/"+REPO

class Hold(Exception): pass
def require(ok, reason):
    if not ok: raise Hold(reason)
def obj(x): return x if isinstance(x,dict) else {}
def stamp(v):
    require(isinstance(v,str) and STAMP.fullmatch(v),"bad-comment-timestamp")
    try: return dt.datetime.fromisoformat(v[:-1]+"+00:00")
    except ValueError: raise Hold("bad-comment-timestamp") from None
def blob_sha(b): return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def strict(raw):
    def pairs(rows):
        out={}
        for k,v in rows:
            require(k not in out,"duplicate-json-key")
            out[k]=v
        return out
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=lambda _:(_ for _ in ()).throw(Hold("nonfinite-json")))
def expected_context(env):
    expected={"GITHUB_REPOSITORY":REPO,"GITHUB_REPOSITORY_ID":str(REPO_ID),"GITHUB_REPOSITORY_OWNER_ID":str(OWNER_ID),
              "GITHUB_REF":"refs/heads/main","GITHUB_ACTOR":OWNER,
              "GITHUB_ACTOR_ID":str(OWNER_ID),"GITHUB_TRIGGERING_ACTOR":OWNER,
              "GITHUB_RUN_ATTEMPT":"1","GITHUB_WORKFLOW_REF":REPO+"/"+WORKFLOW+"@refs/heads/main"}
    require(all(env.get(k)==v for k,v in expected.items()),"unauthorized-workflow-context")
    require(SHA.fullmatch(env.get("GITHUB_SHA","")) and DIGITS.fullmatch(env.get("GITHUB_RUN_ID","")),"bad-run-context")
    require(env.get("GITHUB_EVENT_NAME") == "issue_comment","bad-event")
def owner_user(u): return obj(u).get("id")==OWNER_ID and obj(u).get("login")==OWNER
def issue_ok(i):
    return isinstance(i,dict) and i.get("number")==ISSUE and i.get("id")==ISSUE_ID and i.get("locked") is True and i.get("state")=="open" and "pull_request" not in i and owner_user(i.get("user"))
def comment_ok(c):
    return isinstance(c,dict) and type(c.get("id")) is int and c["id"]>0 and owner_user(c.get("user")) and c.get("author_association")=="OWNER" and c.get("body")==COMMAND and c.get("created_at")==c.get("updated_at")
def gate(env,payload,now,*,deploying=False):
    expected_context(env)
    event=env["GITHUB_EVENT_NAME"]
    repo=obj(payload.get("repository"));issue=obj(payload.get("issue"));c=obj(payload.get("comment"))
    require(payload.get("action")=="created" and repo.get("id")==REPO_ID and repo.get("full_name")==REPO and repo.get("default_branch")=="main" and owner_user(repo.get("owner")) and owner_user(payload.get("sender")),"unauthorized-event-owner")
    require(issue_ok(issue) and comment_ok(c),"unauthorized-locked-comment")
    created=stamp(c["created_at"])
    require(dt.timedelta(0)<=now-created<=dt.timedelta(minutes=30 if deploying else 15),"stale-comment")
    return {"event":event,"comment_id":c["id"],"comment_created_at":c["created_at"]}
class NoRedirect(request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs): return None
class GitHub:
    def __init__(self,token,opener=None):
        # GitHub installation tokens can now be stateless ghs_APPID_JWT.
        # The authenticated API validates the credential; do not assume a byte length.
        require(isinstance(token,str) and re.fullmatch(r"[A-Za-z0-9._~+/-]+=*",token),"missing-or-invalid-github-bearer")
        self.token=token;self.opener=opener or request.build_opener(NoRedirect())
    def call(self,method,path,body=None,*,absent_ok=False):
        readonly=(path in ("/git/ref/heads/main","/issues/"+str(ISSUE),*["/git/ref/"+x.removeprefix("refs/") for x in (*CLAIMS,*[v[0] for v in PRIOR_CLAIMS])],"/actions/runs/53322952161","/actions/runs/53322952161/jobs","/actions/runs/53323443668","/actions/runs/53323443668/jobs","/actions/runs/53325740141","/actions/runs/53325740141/jobs") or bool(re.fullmatch(r"/issues/comments/[1-9][0-9]*",path)) or bool(re.fullmatch(r"/git/(commits|trees|blobs)/[a-f0-9]{40}",path)))
        create=path in ("/git/blobs","/git/trees","/git/commits","/git/refs")
        require((method=="GET" and readonly and body is None) or (method=="POST" and create and isinstance(body,dict)),"github-endpoint-rejected")
        if method=="POST" and path=="/git/refs": require(body.get("ref") in CLAIMS and set(body)=={"ref","sha"},"unknown-claim-ref")
        if absent_ok: require(method=="GET" and path in ["/git/ref/"+v.removeprefix("refs/") for v in CLAIMS],"unexpected-absence-check")
        data=None if body is None else json.dumps(body,separators=(",",":")).encode()
        req=request.Request(API+path,data=data,method=method,headers={"Authorization":"Bearer "+self.token,"Accept":"application/vnd.github+json","X-GitHub-Api-Version":"2022-11-28","Content-Type":"application/json","User-Agent":"justmockai-watchdog-diagnostic-once"})
        try:
            with self.opener.open(req,timeout=20) as r:
                require(r.status==(200 if method=="GET" else 201) and r.geturl()==API+path,"github-response-status")
                raw=r.read(2_000_001);require(len(raw)<=2_000_000,"github-response-too-large")
                out=strict(raw);require(isinstance(out,dict),"github-object-required");return out
        except error.HTTPError as exc:
            if method=="GET" and path in ["/git/ref/"+v.removeprefix("refs/") for v in CLAIMS] and absent_ok and exc.code==404: return None
            raise Hold("github-http-"+str(exc.code)) from None
        except (ValueError,OSError,TypeError): raise Hold("github-outcome-uncertain-no-retry") from None
def check_main(api,head):
    ref=api.call("GET","/git/ref/heads/main")
    require(ref.get("ref")=="refs/heads/main" and obj(ref.get("object")).get("type")=="commit" and obj(ref.get("object")).get("sha")==head,"main-drift")
def check_live(api,event):
    c=api.call("GET","/issues/comments/"+str(event["comment_id"]))
    i=api.call("GET","/issues/"+str(ISSUE))
    require(issue_ok(i) and comment_ok(c) and c["id"]==event["comment_id"] and c["created_at"]==event["comment_created_at"] and c.get("issue_url")==API+"/issues/"+str(ISSUE),"live-owner-command-changed")

def sha_from(x):
    v=obj(x).get("sha");require(isinstance(v,str) and SHA.fullmatch(v),"bad-git-sha");return v
def refpath(ref): return "/git/ref/"+ref.removeprefix("refs/")
def claim_data(env,event,kind,candidate=None,stage_sha=None):
    require(kind in CLAIMS,"bad-claim-kind")
    require((kind==STAGE and candidate is None and stage_sha is None) or (kind==ADMIT and isinstance(candidate,str) and UUID.fullmatch(candidate) and candidate!=OLD and isinstance(stage_sha,str) and SHA.fullmatch(stage_sha)),"bad-claim-context")
    return {"schema":1,"status":"claimed-do-not-replay","repo":REPO,"worker":WORKER,"account":ACCOUNT,"old_version":OLD,"old_deployment":OLD_DEPLOYMENT,"source":SOURCE,"fixed_blob":FIXED_BLOB,"fixed_pins":FIXED_PINS,"reviewed_head":REVIEWED_HEAD,"claim":kind,"candidate":candidate,"stage_claim":stage_sha,"head":env["GITHUB_SHA"],"run_id":env["GITHUB_RUN_ID"],"run_attempt":1,"issue":ISSUE,**event}
def receipt(data):return (json.dumps(data,sort_keys=True,separators=(",",":"))+"\n").encode()
def read_orphan(api,ref,commit,expected_tree=None,expected_blob=None,expected_raw=None):
    r=api.call("GET",refpath(ref))
    require(r.get("ref")==ref and obj(r.get("object")).get("type")=="commit" and obj(r.get("object")).get("sha")==commit,"claim-ref-drift")
    c=api.call("GET","/git/commits/"+commit)
    t=sha_from(c.get("tree"))
    require(c.get("sha")==commit and c.get("parents")==[] and (expected_tree is None or t==expected_tree),"claim-commit-drift")
    tr=api.call("GET","/git/trees/"+t);rows=tr.get("tree")
    require(tr.get("sha")==t and tr.get("truncated") is False and isinstance(rows,list) and len(rows)==1,"claim-tree-invalid")
    b=sha_from(rows[0])
    require(all(rows[0].get(k)==v for k,v in {"path":"receipt.json","mode":"100644","type":"blob"}.items()) and (expected_blob is None or b==expected_blob),"claim-tree-drift")
    blob=api.call("GET","/git/blobs/"+b)
    require(blob.get("sha")==b and blob.get("encoding")=="base64","claim-blob-invalid")
    try:raw=base64.b64decode("".join(blob["content"].split()),validate=True)
    except (ValueError,KeyError,TypeError):raise Hold("claim-blob-invalid") from None
    require(blob.get("size")==len(raw)==rows[0].get("size") and blob_sha(raw)==b and (expected_raw is None or raw==expected_raw),"claim-raw-drift")
    return raw
def verify_historical(api):
    for ref,sha,t,b in PRIOR_CLAIMS:read_orphan(api,ref,sha,t,b)
    for rid,head,path,jid,name in (
        (53322952161,"5b534aeb273fa1cfdfb0c1dc4c9a9f024cb13b33",".github/workflows/deploy-renamed-readonly-watchdog-once.yml",165135705767,"deploy"),
        (53323443668,"58afd7d6b27ac153534994ce95c8d0d636efc051",".github/workflows/observe-renamed-watchdog-normal-cron.yml",165137266162,"observe"),
        (53325740141,REVIEWED_HEAD,".github/workflows/prospective-dispatch-offline-ci.yml",165144526279,"offline")):
        ev=api.call("GET","/actions/runs/"+str(rid))
        require(all(ev.get(k)==v for k,v in {"id":rid,"head_sha":head,"path":path,"event":"pull_request" if rid==53325740141 else "issue_comment","run_attempt":1,"status":"completed","conclusion":"success"}.items()) and obj(ev.get("actor")).get("id")==OWNER_ID and obj(ev.get("triggering_actor")).get("id")==OWNER_ID,"smoke-proof-drift")
        j=api.call("GET","/actions/runs/"+str(rid)+"/jobs");rows=j.get("jobs")
        require(isinstance(rows,list) and any(all(x.get(k)==v for k,v in {"id":jid,"name":name,"status":"completed","conclusion":"success"}.items()) for x in rows),"smoke-proof-job-drift")
def reserve(api,env,event,kind,verify,candidate=None,stage_sha=None):
    verify()
    require(api.call("GET",refpath(kind),absent_ok=True) is None,"existing-claim-no-replay")
    data=claim_data(env,event,kind,candidate,stage_sha);raw=receipt(data);b=blob_sha(raw)
    require(sha_from(api.call("POST","/git/blobs",{"content":base64.b64encode(raw).decode("ascii"),"encoding":"base64"}))==b,"claim-blob-create-unconfirmed")
    t=sha_from(api.call("POST","/git/trees",{"tree":[{"path":"receipt.json","mode":"100644","type":"blob","sha":b}]}))
    sha=sha_from(api.call("POST","/git/commits",{"message":"Reserve harmless dispatch smoke "+("stage" if kind==STAGE else "admission")+" once; no replay","tree":t,"parents":[]}))
    verify();r=api.call("POST","/git/refs",{"ref":kind,"sha":sha})
    require(r.get("ref")==kind and obj(r.get("object")).get("sha")==sha,"claim-create-unconfirmed")
    read_orphan(api,kind,sha,t,b,raw)
    return sha
def load_audited():
    path=Path(__file__).with_name("deploy_watchdog_diagnostic.py")
    require(path.is_file() and not path.is_symlink() and blob_sha(path.read_bytes())=="68ef6ddf8968cc2963fb4fe298c7a24e193b2530","audited-helper-byte-pin-drift")
    spec=importlib.util.spec_from_file_location("audited_watchdog",path);d=importlib.util.module_from_spec(spec);spec.loader.exec_module(d)
    require((d.SOURCE,d.WORKER,d.ACCOUNT)==(SOURCE,WORKER,ACCOUNT),"audited-helper-pin-drift")
    return d
def corrected_modules(d,root,reviewed):
    historical=d.source_modules(root)
    old=[]
    for m in historical:
        if m["name"]=="github.mjs":
            raw=base64.b64decode(m["content_base64"],validate=True)
            before=b'method,redirect:"error",signal:';after=b'method,redirect:"manual",signal:'
            require(raw.count(before)==1 and raw.count(after)==0,"exact-redirect-location-drift")
            changed=raw.replace(before,after)
            require(blob_sha(changed)==OLD_CORRECTED_GITHUB and changed.replace(after,before)==raw,"corrected-module-pin-drift")
            old.append({**m,"content_base64":base64.b64encode(changed).decode("ascii")})
        elif m["name"] in ACTIVE_RENAME_PINS:
            raw=(reviewed/m["name"]).read_bytes();require(blob_sha(raw)==ACTIVE_RENAME_PINS[m["name"]],"current-audit-pin-drift")
            old.append({**m,"content_base64":base64.b64encode(raw).decode("ascii")})
        else:old.append(m)
    require(len(old)==6,"active-audit-module-count")
    receiver=reviewed.parent/".github/workflows/prospective-dispatch-smoke.yml"
    require(receiver.is_file() and not receiver.is_symlink() and blob_sha(receiver.read_bytes())==SMOKE_WORKFLOW_BLOB,"smoke-receiver-pin-drift")
    new=[]
    for m in old:
        if m["name"]!="worker.mjs":new.append(m);continue
        source=reviewed/"prospective-audit-entry.mjs"
        require(source.is_file() and not source.is_symlink(),"smoke-wrapper-missing")
        raw=source.read_bytes();require(blob_sha(raw)==FIXED_PINS["worker.mjs"],"smoke-wrapper-pin-drift")
        new.append({**m,"content_base64":base64.b64encode(raw).decode("ascii")})
    source=reviewed/"prospective-worker.mjs"
    require(source.is_file() and not source.is_symlink(),"smoke-transport-missing")
    raw=source.read_bytes();require(blob_sha(raw)==FIXED_PINS["prospective-worker.mjs"],"smoke-transport-pin-drift")
    new.append({"name":"prospective-worker.mjs","content_type":d.MIME,"content_base64":base64.b64encode(raw).decode("ascii")})
    require(len(new)==7 and [m["name"] for m,n in zip(old,new) if m!=n]==["worker.mjs"],"unexpected-smoke-module-delta")
    return old,new
UUID=re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")
ANNOTATION_KEYS={"workers/message","workers/tag","workers/triggered_by"}
def annotations(v):
    a=v.get("annotations")
    require(isinstance(a,dict) and set(a)<=ANNOTATION_KEYS and all(isinstance(x,str) and len(x)<=1024 for x in a.values()),"unexpected-annotation-inventory")
    return a
def deployment(d,api):
    out=api.call("GET",d.SCRIPT_PATH+"/deployments");rows=obj(out).get("deployments")
    require(isinstance(rows,list) and rows,"deployment-read-unconfirmed")
    r=obj(rows[0]);versions=r.get("versions")
    require(isinstance(versions,list) and len(versions)==1 and obj(versions[0]).get("percentage")==100 and isinstance(r.get("id"),str) and UUID.fullmatch(r["id"]) and isinstance(obj(versions[0]).get("version_id"),str) and UUID.fullmatch(versions[0]["version_id"]),"active-not-single-100-percent")
    return (r["id"],versions[0]["version_id"])
def version(d,api,ident,mods,deployed):
    v=api.call("GET",d.WORKER_PATH+"/versions/"+ident+"?include=modules")
    require(v.get("id")==ident,"exact-version-id-drift")
    d.verify_modules(v,mods);d.verify_no_migration(v,deployed=deployed)
    config=d.stable_config(v)
    require(v.get("compatibility_flags",[])==[],"compatibility-flags-unexpected")
    annotations(v)
    return v,config
def snapshot(d,api,oldmods,newmods,candidate=None,active_new=False):
    # Capture *all* settings and secret metadata in memory only. Never print.
    active=deployment(d,api)
    require(active==(OLD_DEPLOYMENT,OLD) if not active_new else active[1]==candidate and active[0]!=OLD_DEPLOYMENT,"active-version-or-deployment-drift")
    w=d.worker_config(d.get_worker(api));schedules=d.get_schedules(api)
    ov,config=version(d,api,OLD,oldmods,True)
    latest=api.call("GET",d.WORKER_PATH+"/versions/latest")
    wanted=candidate or OLD
    require(latest.get("id")==wanted and d.stable_config(latest)==config,"latest-version-or-config-drift")
    d.verify_no_migration(latest,deployed=active_new or candidate is None)
    target=ov
    if candidate:
        target,cc=version(d,api,candidate,newmods,active_new)
        require(cc==config,"corrected-inherited-config-drift")
    require(annotations(latest)==annotations(target),"latest-annotation-drift")
    settings,secret=d.get_settings(api,target)
    require(annotations(settings)==annotations(target),"legacy-settings-not-latest-annotations")
    require(deployment(d,api)==active,"active-drift-during-snapshot")
    return {"active":active,"worker":w,"schedules":schedules,"config":config,"settings":settings,"secret":secret}
def without_annotations(s):return {k:v for k,v in s.items() if k!="annotations"}
def equivalent_after_stage(before,after):
    # Only documented version annotation values may change on code-only PATCH;
    # unknown fields and every non-annotation setting remain equal.
    require(before["active"]==after["active"] and all(before[k]==after[k] for k in ("worker","schedules","config","secret")) and without_annotations(before["settings"])==without_annotations(after["settings"]),"staged-settings-or-config-drift-no-deploy")
    annotations(before["settings"]);annotations(after["settings"])
def operate(d,api,oldmods,newmods,verify,claim_stage,claim_admit):
    verify()
    before=snapshot(d,api,oldmods,newmods)
    require(snapshot(d,api,oldmods,newmods)==before,"initial-full-snapshot-drift")
    stage_sha=claim_stage()
    verify(stage_sha)
    require(snapshot(d,api,oldmods,newmods)==before,"immediate-preupload-drift")
    # Exactly one stage PATCH, fixed code-only endpoint, no config or secret data.
    patch=api.call("PATCH",d.WORKER_PATH+"/versions/latest?deploy=false",{"main_module":"worker.mjs","modules":newmods})
    candidate=obj(patch).get("id")
    require(isinstance(candidate,str) and UUID.fullmatch(candidate) and candidate!=OLD,"upload-receipt-unconfirmed-no-replay")
    print("Harmless dispatch smoke candidate staged; not yet active:",candidate,flush=True)
    staged=snapshot(d,api,oldmods,newmods,candidate)
    equivalent_after_stage(before,staged)
    require(snapshot(d,api,oldmods,newmods,candidate)==staged,"staged-repeat-drift-no-deploy")
    admit_sha=claim_admit(candidate,stage_sha)
    verify(stage_sha,candidate,admit_sha)
    require(snapshot(d,api,oldmods,newmods,candidate)==staged,"immediate-predeploy-drift")
    # Exactly one activation POST. Even a nonstandard success receipt or
    # transport exception is not a retry authorization. GET-only readback
    # establishes outcome if possible; otherwise held forever.
    post_ack=True
    try:
        api.call("POST",d.SCRIPT_PATH+"/deployments",{"strategy":"percentage","versions":[{"version_id":candidate,"percentage":100}]})
    except d.Hold:
        post_ack=False
    active=snapshot(d,api,oldmods,newmods,candidate,True)
    require(all(active[k]==staged[k] for k in ("worker","schedules","config","settings","secret")),"post-full-settings-drift-held")
    require(snapshot(d,api,oldmods,newmods,candidate,True)==active,"post-repeat-readback-drift-held")
    verify(stage_sha,candidate,admit_sha)
    return {"auditPlusHarmlessSmoke":True,"deploymentConfirmed":True,"candidate":candidate,"deploymentId":active["active"][0],"postTransportAcknowledged":post_ack,"exactCorrectedBlob":FIXED_BLOB,"modulePins":FIXED_PINS,"reviewedHead":REVIEWED_HEAD,"cronUnchanged":True,"noArming":True,"allSixHistoricalClaimsRetained":True,"newStageAndAdmissionClaimsRetained":True,"productionPublishingArmed":False}
def main():
    try:
        require(len(sys.argv)==3,"bad-invocation")
        env=os.environ;payload=strict(Path(env["GITHUB_EVENT_PATH"]).read_bytes())
        event=gate(env,payload,dt.datetime.now(dt.timezone.utc),deploying=False)
        d=load_audited();oldmods,newmods=corrected_modules(d,Path(sys.argv[1]),Path(sys.argv[2]))
        gh=GitHub(env.pop("WATCHDOG_GH_TOKEN",""))
        def verify(stage_sha=None,candidate=None,admit_sha=None):
            require(gate(env,payload,dt.datetime.now(dt.timezone.utc),deploying=True)==event,"owner-context-changed")
            check_main(gh,env["GITHUB_SHA"]);check_live(gh,event);verify_historical(gh)
            if stage_sha:read_orphan(gh,STAGE,stage_sha,expected_raw=receipt(claim_data(env,event,STAGE)))
            else:require(gh.call("GET",refpath(STAGE),absent_ok=True) is None,"stage-existing-no-replay")
            if admit_sha:read_orphan(gh,ADMIT,admit_sha,expected_raw=receipt(claim_data(env,event,ADMIT,candidate,stage_sha)))
            else:require(gh.call("GET",refpath(ADMIT),absent_ok=True) is None,"admit-existing-no-replay")
        api=d.Cloudflare(env.pop("CF_WATCHDOG_DEPLOY_TOKEN",""))
        result=operate(d,api,oldmods,newmods,verify,
            lambda:reserve(gh,env,event,STAGE,verify),
            lambda c,s:reserve(gh,env,event,ADMIT,lambda:verify(s),c,s))
        print(json.dumps(result,separators=(",",":")),flush=True);return 0
    except Hold as exc:print("HELD:",str(exc),"; no retry, reconcile read-only.",file=sys.stderr)
    except Exception:print("HELD: uncertain preflight/deployment; no retry, reconcile read-only.",file=sys.stderr)
    return 1
if __name__=="__main__":raise SystemExit(main())
