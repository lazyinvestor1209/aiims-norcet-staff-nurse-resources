"""One-shot owner release wrapper; original audited Cloudflare deployment is unchanged."""
import base64, datetime as dt, hashlib, importlib.util, json, os, re, sys
from pathlib import Path
from urllib import error, request

REPO = "lazyinvestor1209/aiims-norcet-staff-nurse-resources"
OWNER, OWNER_ID, REPO_ID = "lazyinvestor1209", 360935507, 1471139370
WORKFLOW = ".github/workflows/deploy-watchdog-diagnostic-once.yml"
ISSUE, ISSUE_ID = 1148, 7441028952  # dedicated locked owner issue
COMMAND = "deploy-reviewed-watchdog-diagnostic-2d35d1fe-authfix1-once"
SOURCE = "2d35d1fe0d164ee6d0bf615fefc46342c7b43c0c"
OLD = "b9382580-5ac6-4b76-b68b-95d50d9c4e1b"
WORKER = "sarkaripe-recovery-watchdog"
ACCOUNT = "ecc9af7f38d772200122739c634457e0"
CLAIM = "refs/heads/watchdog-diagnostic-claims/"+SOURCE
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
    require(env.get("GITHUB_EVENT_NAME") in ("issue_comment","workflow_dispatch"),"bad-event")
def owner_user(u): return obj(u).get("id")==OWNER_ID and obj(u).get("login")==OWNER
def issue_ok(i):
    return isinstance(i,dict) and i.get("number")==ISSUE and i.get("id")==ISSUE_ID and i.get("locked") is True and i.get("state")=="open" and "pull_request" not in i and owner_user(i.get("user"))
def comment_ok(c):
    return isinstance(c,dict) and type(c.get("id")) is int and c["id"]>0 and owner_user(c.get("user")) and c.get("author_association")=="OWNER" and c.get("body")==COMMAND and c.get("created_at")==c.get("updated_at")
def gate(env,payload,now,*,deploying=False):
    expected_context(env)
    event=env["GITHUB_EVENT_NAME"]
    if event=="workflow_dispatch":
        # Existing owner manual entry point remains available, but now shares one durable claim.
        return {"event":event,"comment_id":None,"comment_created_at":None}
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
        readonly=(path in ("/git/ref/heads/main","/git/ref/"+CLAIM.removeprefix("refs/"),"/issues/"+str(ISSUE)) or bool(re.fullmatch(r"/issues/comments/[1-9][0-9]*",path)) or bool(re.fullmatch(r"/git/(commits|trees|blobs)/[a-f0-9]{40}",path)))
        create=path in ("/git/blobs","/git/trees","/git/commits","/git/refs")
        require((method=="GET" and readonly and body is None) or (method=="POST" and create and isinstance(body,dict)),"github-endpoint-rejected")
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
    if event["event"]=="workflow_dispatch": return
    c=api.call("GET","/issues/comments/"+str(event["comment_id"]))
    i=api.call("GET","/issues/"+str(ISSUE))
    require(issue_ok(i) and comment_ok(c) and c["id"]==event["comment_id"] and c["created_at"]==event["comment_created_at"] and c.get("issue_url")==API+"/issues/"+str(ISSUE),"live-owner-command-changed")
def claim_receipt(env,event):
    return {"schema":1,"status":"claimed-do-not-replay","repo":REPO,"worker":WORKER,"account":ACCOUNT,"old_version":OLD,"source":SOURCE,"head":env["GITHUB_SHA"],"run_id":env["GITHUB_RUN_ID"],"run_attempt":1,"issue":ISSUE if event["event"]=="issue_comment" else None,**event}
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
    c=api.call("GET","/git/commits/"+claim_sha);require(c.get("sha")==claim_sha and c.get("parents")==[] and c.get("message")=="Reserve ONE reviewed read-only watchdog diagnostic deployment; no replay","claim-commit-invalid")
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
    sha=checked_sha(api.call("POST","/git/commits",{"message":"Reserve ONE reviewed read-only watchdog diagnostic deployment; no replay","tree":t,"parents":[]}))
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
def guarded_cloudflare(d,token,verify):
    class GuardedCloudflare(d.Cloudflare):
        def call(self,method,path,body=None):
            if method in ("PATCH","POST"):
                verify()
            return super().call(method,path,body)
    return GuardedCloudflare(token)

def main():
    try:
        require(len(sys.argv)==3 and sys.argv[1] in ("--claim","--deploy"),"bad-invocation")
        env=os.environ;deploying=sys.argv[1]=="--deploy"
        payload=strict(Path(env["GITHUB_EVENT_PATH"]).read_bytes())
        event=gate(env,payload,dt.datetime.now(dt.timezone.utc),deploying=deploying)
        d=load_audited();mods=d.source_modules(Path(sys.argv[2]))
        api=GitHub(env.pop("WATCHDOG_GH_TOKEN",""))
        if not deploying:
            sha=reserve(api,env,event)
            with open(env["GITHUB_OUTPUT"],"a") as out:out.write("claim_sha="+sha+"\n")
            print("Durable one-shot diagnostic claim verified; all later attempts held.")
        else:
            verify_claim(api,env,event,env.get("WATCHDOG_CLAIM_SHA",""))
            token=env.pop("CF_WATCHDOG_DEPLOY_TOKEN","")
            def recheck():
                require(gate(env,payload,dt.datetime.now(dt.timezone.utc),deploying=True)==event,"owner-context-changed")
                verify_claim(api,env,event,env["WATCHDOG_CLAIM_SHA"])
            try: new=d.deploy(guarded_cloudflare(d,token,recheck),mods)
            except d.Hold as exc: raise Hold(str(exc)) from None
            print("Verified exact read-only Worker version active:",new,flush=True)
            print("Wait for normal cron logs. No manual test, publication or arming.")
        return 0
    except Hold as exc:
        print("HELD:",str(exc),"; do not retry; inspect the durable claim.",file=sys.stderr)
    except Exception:
        print("HELD: audited preflight/deployment unsuccessful or uncertain; no retry.",file=sys.stderr)
    return 1
if __name__=="__main__":raise SystemExit(main())
