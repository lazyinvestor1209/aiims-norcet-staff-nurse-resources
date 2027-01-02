"""One-shot admission of the exact already-staged read-only candidate; never uploads."""
import base64, datetime as dt, hashlib, importlib.util, json, os, re, sys
from pathlib import Path
from urllib import error, request

REPO = "lazyinvestor1209/aiims-norcet-staff-nurse-resources"
OWNER, OWNER_ID, REPO_ID = "lazyinvestor1209", 360935507, 1471139370
WORKFLOW = ".github/workflows/admit-staged-watchdog-99100870-once.yml"
ISSUE, ISSUE_ID = 1148, 7441028952  # dedicated locked owner issue
COMMAND = "activate-staged-readonly-watchdog-99100870-once"
SOURCE = "2d35d1fe0d164ee6d0bf615fefc46342c7b43c0c"
OLD = "b9382580-5ac6-4b76-b68b-95d50d9c4e1b"
WORKER = "sarkaripe-recovery-watchdog"
ACCOUNT = "ecc9af7f38d772200122739c634457e0"
CANDIDATE="99100870-7de0-44a6-b240-e68177a5bdff"
ORIGINAL_CLAIM="refs/heads/watchdog-diagnostic-claims/"+SOURCE
ORIGINAL_COMMIT="6487cc38a7610a27c859786105168a8bd41e4157"
ORIGINAL_TREE="915dcedb75f3ad94960b22bb45adeea8bdb46b18"
ORIGINAL_BLOB="51c05c9e17b81160acf01089b7281d0f9cb844a3"
PRIOR_RUN=53234346384;PRIOR_HEAD="7812b8e9117b9d56262b1c47b92198cb5610f669";PRIOR_COMMENT=8296534695
PROBE_RUN=53235067978;PROBE_HEAD="c22b0c16163539122d72bde62cf5b3f02457d842"
PROBE_DIGEST="21c47fd3f78a7cf7afa98d205c3f38d815d7fb78a9e10fd800a712f7d28ca088"
CLAIM="refs/heads/watchdog-candidate-admission-claims/"+CANDIDATE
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
    expected={"GITHUB_REPOSITORY":REPO,"GITHUB_REPOSITORY_ID":str(REPO_ID),
              "GITHUB_REF":"refs/heads/main","GITHUB_ACTOR":OWNER,
              "GITHUB_ACTOR_ID":str(OWNER_ID),"GITHUB_TRIGGERING_ACTOR":OWNER,
              "GITHUB_RUN_ATTEMPT":"1","GITHUB_WORKFLOW_REF":REPO+"/"+WORKFLOW+"@refs/heads/main"}
    require(all(env.get(k)==v for k,v in expected.items()),"unauthorized-workflow-context")
    require(SHA.fullmatch(env.get("GITHUB_SHA","")) and DIGITS.fullmatch(env.get("GITHUB_RUN_ID","")),"bad-run-context")
    require(env.get("GITHUB_EVENT_NAME")=="issue_comment","bad-event")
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
        readonly=(path in ("/git/ref/heads/main","/git/ref/"+CLAIM.removeprefix("refs/"),"/git/ref/"+ORIGINAL_CLAIM.removeprefix("refs/"),"/issues/"+str(ISSUE),"/actions/runs/"+str(PRIOR_RUN),"/actions/runs/"+str(PRIOR_RUN)+"/jobs","/actions/runs/"+str(PROBE_RUN),"/actions/runs/"+str(PROBE_RUN)+"/jobs") or bool(re.fullmatch(r"/issues/comments/[1-9][0-9]*",path)) or bool(re.fullmatch(r"/git/(commits|trees|blobs)/[a-f0-9]{40}",path)))
        create=path in ("/git/blobs","/git/trees","/git/commits","/git/refs")
        require((method=="GET" and readonly and body is None) or (method=="POST" and create and isinstance(body,dict)),"github-endpoint-rejected")
        if method=="POST" and path=="/git/refs":
            require(set(body)=={"ref","sha"} and body["ref"]==CLAIM and isinstance(body["sha"],str) and SHA.fullmatch(body["sha"]),"candidate-claim-ref-only")
        data=None if body is None else json.dumps(body,separators=(",",":")).encode()
        req=request.Request(API+path,data=data,method=method,headers={"Authorization":"Bearer "+self.token,"Accept":"application/vnd.github+json","X-GitHub-Api-Version":"2022-11-28","Content-Type":"application/json","User-Agent":"justmockai-watchdog-diagnostic-once"})
        try:
            with self.opener.open(req,timeout=20) as r:
                require(r.status==(200 if method=="GET" else 201) and r.geturl()==API+path,"github-response-status")
                raw=r.read(2_000_001);require(len(raw)<=2_000_000,"github-response-too-large")
                out=strict(raw);require(isinstance(out,dict),"github-object-required");return out
        except error.HTTPError as exc:
            if method=="GET" and path=="/git/ref/"+CLAIM.removeprefix("refs/") and absent_ok and exc.code==404: return None
            raise Hold("github-http-"+str(exc.code)) from None
        except (ValueError,OSError,TypeError): raise Hold("github-outcome-uncertain-no-retry") from None
def check_main(api,head):
    ref=api.call("GET","/git/ref/heads/main")
    require(ref.get("ref")=="refs/heads/main" and obj(ref.get("object")).get("type")=="commit" and obj(ref.get("object")).get("sha")==head,"main-drift")
def check_live(api,event):
    c=api.call("GET","/issues/comments/"+str(event["comment_id"]))
    i=api.call("GET","/issues/"+str(ISSUE))
    require(issue_ok(i) and comment_ok(c) and c["id"]==event["comment_id"] and c["created_at"]==event["comment_created_at"] and c.get("issue_url")==API+"/issues/"+str(ISSUE),"live-owner-command-changed")
def claim_receipt(env,event):
    return {"schema":1,"status":"candidate-admission-claimed-do-not-replay","repo":REPO,"worker":WORKER,"account":ACCOUNT,"old_version":OLD,"source":SOURCE,"candidate":CANDIDATE,"original_claim_commit":ORIGINAL_COMMIT,"prior_run":PRIOR_RUN,"probe_run":PROBE_RUN,"probe_report_sha256":PROBE_DIGEST,"head":env["GITHUB_SHA"],"run_id":env["GITHUB_RUN_ID"],"run_attempt":1,"issue":ISSUE if event["event"]=="issue_comment" else None,**event}
def receipt_bytes(env,event):
    return (json.dumps(claim_receipt(env,event),sort_keys=True,separators=(",",":"))+"\n").encode()
def checked_sha(obj_):
    v=obj(obj_).get("sha")
    require(isinstance(v,str) and SHA.fullmatch(v),"github-object-sha-unconfirmed")
    return v
def claim_path():return "/git/ref/"+CLAIM.removeprefix("refs/")
def verify_claim(api,env,event,claim_sha):
    require(isinstance(claim_sha,str) and SHA.fullmatch(claim_sha),"bad-claim-sha")
    check_main(api,env["GITHUB_SHA"]);check_live(api,event)
    ref=api.call("GET",claim_path());require(ref.get("ref")==CLAIM and obj(ref.get("object")).get("type")=="commit" and obj(ref.get("object")).get("sha")==claim_sha,"claim-ref-drift")
    c=api.call("GET","/git/commits/"+claim_sha);require(c.get("sha")==claim_sha and c.get("parents")==[] and c.get("message")=="Reserve ONE exact staged read-only candidate admission; no replay","claim-commit-invalid")
    tree_sha=checked_sha(c.get("tree"));tree=api.call("GET","/git/trees/"+tree_sha)
    raw=receipt_bytes(env,event);bsha=blob_sha(raw)
    rows=tree.get("tree")
    require(tree.get("sha")==tree_sha and tree.get("truncated") is False and isinstance(rows,list) and len(rows)==1 and all(rows[0].get(k)==v for k,v in {"path":"receipt.json","type":"blob","mode":"100644","sha":bsha,"size":len(raw)}.items()),"claim-tree-invalid")
    b=api.call("GET","/git/blobs/"+bsha)
    require(b.get("sha")==bsha and b.get("encoding")=="base64" and b.get("size")==len(raw),"claim-blob-invalid")
    try: got=base64.b64decode("".join(b["content"].split()),validate=True)
    except (ValueError,KeyError,TypeError): raise Hold("claim-blob-invalid") from None
    require(got==raw,"claim-receipt-mismatch")
def reserve(api,env,event):
    check_main(api,env["GITHUB_SHA"]); check_live(api,event)
    require(api.call("GET",claim_path(),absent_ok=True) is None,"existing-claim-no-replay")
    raw=receipt_bytes(env,event);bsha=blob_sha(raw)
    require(checked_sha(api.call("POST","/git/blobs",{"content":base64.b64encode(raw).decode(),"encoding":"base64"}))==bsha,"claim-blob-create-unconfirmed")
    t=checked_sha(api.call("POST","/git/trees",{"tree":[{"path":"receipt.json","mode":"100644","type":"blob","sha":bsha}]}))
    sha=checked_sha(api.call("POST","/git/commits",{"message":"Reserve ONE exact staged read-only candidate admission; no replay","tree":t,"parents":[]}))
    check_main(api,env["GITHUB_SHA"]);check_live(api,event)
    # Atomic creation: already-existing or ambiguous response holds, never force/retry/delete.
    ref=api.call("POST","/git/refs",{"ref":CLAIM,"sha":sha})
    require(ref.get("ref")==CLAIM and obj(ref.get("object")).get("sha")==sha,"claim-create-unconfirmed")
    verify_claim(api,env,event,sha)
    return sha

def load_audited():
    path=Path(__file__).with_name("deploy_watchdog_diagnostic.py")
    require(path.is_file() and not path.is_symlink(),"audited-helper-missing")
    require(blob_sha(path.read_bytes())=="68ef6ddf8968cc2963fb4fe298c7a24e193b2530","audited-helper-byte-pin-drift")
    spec=importlib.util.spec_from_file_location("reviewed_watchdog",path)
    d=importlib.util.module_from_spec(spec);spec.loader.exec_module(d)
    require((d.REPO,d.SOURCE,d.OLD_VERSION,d.WORKER,d.ACCOUNT)==(REPO,SOURCE,OLD,WORKER,ACCOUNT),"audited-helper-pin-drift")
    return d

def verify_prior_evidence(api):
    ref=api.call("GET","/git/ref/"+ORIGINAL_CLAIM.removeprefix("refs/"))
    require(ref.get("ref")==ORIGINAL_CLAIM and obj(ref.get("object")).get("type")=="commit" and obj(ref.get("object")).get("sha")==ORIGINAL_COMMIT,"original-claim-ref-drift")
    c=api.call("GET","/git/commits/"+ORIGINAL_COMMIT)
    require(c.get("sha")==ORIGINAL_COMMIT and c.get("parents")==[] and obj(c.get("tree")).get("sha")==ORIGINAL_TREE,"original-claim-commit-drift")
    t=api.call("GET","/git/trees/"+ORIGINAL_TREE);rows=t.get("tree")
    require(t.get("sha")==ORIGINAL_TREE and t.get("truncated") is False and isinstance(rows,list) and len(rows)==1 and all(rows[0].get(k)==v for k,v in {"path":"receipt.json","mode":"100644","type":"blob","sha":ORIGINAL_BLOB}.items()),"original-claim-tree-drift")
    b=api.call("GET","/git/blobs/"+ORIGINAL_BLOB)
    require(b.get("sha")==ORIGINAL_BLOB and b.get("encoding")=="base64","original-claim-blob-drift")
    raw=base64.b64decode("".join(b["content"].split()),validate=True)
    require(blob_sha(raw)==ORIGINAL_BLOB and b.get("size")==len(raw),"original-claim-raw-drift")
    prior=strict(raw)
    expected={"schema":1,"status":"claimed-do-not-replay","repo":REPO,"worker":WORKER,"account":ACCOUNT,"old_version":OLD,"source":SOURCE,"head":PRIOR_HEAD,"run_id":str(PRIOR_RUN),"run_attempt":1,"event":"issue_comment","issue":ISSUE,"comment_id":PRIOR_COMMENT}
    require(isinstance(prior,dict) and all(prior.get(k)==v for k,v in expected.items()),"original-claim-receipt-drift")
    for rid,head,conclusion,path,jobs in (
        (PRIOR_RUN,PRIOR_HEAD,"failure",".github/workflows/deploy-watchdog-diagnostic-once.yml",{164854651689:("claim","success"),164854783993:("deploy","failure"),164854653450:("offline","skipped")}),
        (PROBE_RUN,PROBE_HEAD,"success",".github/workflows/probe-staged-watchdog-99100870.yml",{164856974149:("inspect","success"),164856975428:("fixtures","skipped")})):
        r=api.call("GET","/actions/runs/"+str(rid))
        require(all(r.get(k)==v for k,v in {"id":rid,"head_sha":head,"run_attempt":1,"event":"issue_comment","path":path,"status":"completed","conclusion":conclusion}.items()) and obj(r.get("actor")).get("id")==OWNER_ID and obj(r.get("triggering_actor")).get("id")==OWNER_ID,"prior-evidence-run-drift")
        batch=api.call("GET","/actions/runs/"+str(rid)+"/jobs");j=batch.get("jobs")
        require(batch.get("total_count")==len(jobs) and isinstance(j,list) and len(j)==len(jobs) and {row.get("id"):(row.get("name"),row.get("conclusion")) for row in j}==jobs and all(row.get("status")=="completed" for row in j),"prior-evidence-jobs-drift")

def load_probe():
    path=Path(__file__).with_name("probe_staged_watchdog.py")
    require(path.is_file() and not path.is_symlink() and blob_sha(path.read_bytes())=="9526cd386cec44415f727cdac0b492a25526319a","projected-probe-byte-pin-drift")
    spec=importlib.util.spec_from_file_location("reviewed_probe",path);p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p)
    require((p.SOURCE,p.OLD,p.CANDIDATE,p.WORKER,p.ACCOUNT,p.CLAIM_COMMIT)==(SOURCE,OLD,CANDIDATE,WORKER,ACCOUNT,ORIGINAL_COMMIT),"projected-probe-pin-drift")
    return p
def projected_digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":")).encode()).hexdigest()

def capture(d,api,mods):
    worker=d.get_worker(api);schedules=d.get_schedules(api)
    require(d.active_version(api)==OLD,"active-not-exact-old")
    latest=api.call("GET",d.WORKER_PATH+"/versions/latest")
    old=api.call("GET",d.WORKER_PATH+"/versions/"+OLD+"?include=modules")
    candidate=api.call("GET",d.WORKER_PATH+"/versions/"+CANDIDATE+"?include=modules")
    require(latest.get("id")==CANDIDATE and old.get("id")==OLD and candidate.get("id")==CANDIDATE,"exact-version-drift")
    config=d.stable_config(old)
    require(d.stable_config(candidate)==config==d.stable_config(latest),"stable-version-config-drift")
    d.verify_modules(candidate,mods)
    d.verify_no_migration(old,deployed=True);d.verify_no_migration(candidate);d.verify_no_migration(latest)
    settings,secret=d.get_settings(api,candidate)
    # Compare annotations to the currently staged version, not the active old version.
    # Exact prior safe projection pins the known difference class. Never drop any
    # field from the live full settings snapshot; post checks use exact equality.
    require(isinstance(settings.get("annotations"),dict) and settings["annotations"]==candidate.get("annotations")==latest.get("annotations") and settings["annotations"]!=old.get("annotations"),"candidate-annotation-mismatch")
    return {"worker":d.worker_config(worker),"schedules":schedules,"config":config,"settings":settings,"secret":secret,
            "old_annotations":old.get("annotations"),"candidate_annotations":candidate.get("annotations")}
class OnePost:
    """Only a single POST to the already-staged exact candidate, no PATCH/upload."""
    def __init__(self,token,opener=None):
        require(isinstance(token,str) and re.fullmatch(r"[A-Za-z0-9._~+/-]+=*",token),"missing-cloudflare-bearer")
        self.token=token;self.opener=opener or request.build_opener(request.ProxyHandler({}),NoRedirect());self.attempted=False
    def deploy(self):
        require(not self.attempted,"candidate-post-already-attempted");self.attempted=True
        url="https://api.cloudflare.com/client/v4/accounts/"+ACCOUNT+"/workers/scripts/"+WORKER+"/deployments"
        body={"strategy":"percentage","versions":[{"version_id":CANDIDATE,"percentage":100}]}
        h={"Authorization":"Bearer "+self.token,"Accept":"application/json","Content-Type":"application/json","User-Agent":"reviewed-staged-candidate-admission-once"}
        try:
            with self.opener.open(request.Request(url,method="POST",headers=h,data=json.dumps(body,separators=(",",":")).encode()),timeout=45) as r:
                require(r.status==200 and r.geturl()==url,"deployment-response-unconfirmed")
                raw=r.read(8_000_001);require(len(raw)<=8_000_000,"deployment-response-too-large")
                out=strict(raw)
        except error.HTTPError as exc:raise Hold("cloudflare-post-http-"+str(exc.code)) from None
        except (OSError,ValueError,TypeError):raise Hold("cloudflare-post-outcome-unconfirmed") from None
        require(isinstance(out,dict) and out.get("success") is True,"deployment-receipt-unconfirmed")
        receipt=obj(out.get("result"))
        require(re.fullmatch(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}",str(receipt.get("id",""))) and receipt.get("strategy")=="percentage" and receipt.get("versions")==body["versions"],"deployment-receipt-unconfirmed")
        return receipt["id"]
def post_readback(d,api,mods,before):
    require(d.active_version(api)==CANDIDATE,"deployed-candidate-readback-unconfirmed")
    latest=api.call("GET",d.WORKER_PATH+"/versions/latest")
    candidate=api.call("GET",d.WORKER_PATH+"/versions/"+CANDIDATE+"?include=modules")
    require(latest.get("id")==CANDIDATE and candidate.get("id")==CANDIDATE and d.stable_config(latest)==before["config"]==d.stable_config(candidate),"post-version-config-drift")
    d.verify_modules(candidate,mods);d.verify_no_migration(candidate,deployed=True);d.verify_no_migration(latest,deployed=True)
    require(candidate.get("annotations")==before["candidate_annotations"]==latest.get("annotations"),"post-candidate-annotations-drift")
    require(d.worker_config(d.get_worker(api))==before["worker"] and d.get_schedules(api)==before["schedules"],"post-worker-or-cron-config-drift")
    settings,secret=d.get_settings(api,candidate)
    require(settings==before["settings"] and secret==before["secret"],"post-full-settings-or-secret-drift")
    require(d.active_version(api)==CANDIDATE,"post-active-candidate-drift")
def activate(d,p,reader,post,mods,verify):
    verify()
    # Require the exact safe GET-only report previously independently inspected,
    # not merely a generic claim of similar configuration.
    report=p.observe(d,reader,mods)
    require(projected_digest(report)==PROBE_DIGEST,"reviewed-projection-drift")
    before=capture(d,reader,mods)
    require(capture(d,reader,mods)==before,"pre-post-full-settings-drift")
    verify()
    require(capture(d,reader,mods)==before,"immediate-pre-post-full-settings-drift")
    receipt=post.deploy()
    post_readback(d,reader,mods,before)
    verify()
    return receipt

def main():
    try:
        require(len(sys.argv)==3 and sys.argv[1] in ("--claim","--activate"),"bad-invocation")
        env=os.environ;deploying=sys.argv[1]=="--activate"
        payload=strict(Path(env["GITHUB_EVENT_PATH"]).read_bytes())
        event=gate(env,payload,dt.datetime.now(dt.timezone.utc),deploying=deploying)
        d=load_audited();p=load_probe();mods=d.source_modules(Path(sys.argv[2]))
        api=GitHub(env.pop("WATCHDOG_GH_TOKEN",""))
        check_main(api,env["GITHUB_SHA"]);check_live(api,event);verify_prior_evidence(api)
        if not deploying:
            sha=reserve(api,env,event)
            with open(env["GITHUB_OUTPUT"],"a") as out:out.write("claim_sha="+sha+"\n")
            print("Permanent candidate-admission claim verified; original claim retained.")
        else:
            def verify():
                require(gate(env,payload,dt.datetime.now(dt.timezone.utc),deploying=True)==event,"owner-context-drift")
                verify_claim(api,env,event,env.get("WATCHDOG_CLAIM_SHA",""));verify_prior_evidence(api)
            verify()
            token=env.pop("CF_WATCHDOG_DEPLOY_TOKEN","")
            reader=p.Reader(token,"cloudflare");post=OnePost(token)
            try:receipt=activate(d,p,reader,post,mods,verify)
            except (d.Hold,p.Hold) as exc:raise Hold(str(exc)) from None
            print("Verified already-staged read-only diagnostic active at 100%:",CANDIDATE)
            print("Deployment receipt:",receipt)
            print("No upload, cron change, arming or publication. Inspect next ordinary cron logs.")
        return 0
    except Hold as exc:
        print("HELD:",str(exc),"; do not retry; both permanent claims retained.",file=sys.stderr)
    except Exception:
        print("HELD: activation outcome uncertain or preflight failed; inspect state; no retry or rollback.",file=sys.stderr)
    return 1
if __name__=="__main__":raise SystemExit(main())
