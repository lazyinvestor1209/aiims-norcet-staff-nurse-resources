"""Source-only nominal workflow gate/verified artifact persistence (stdlib)."""
import base64,datetime as dt,hashlib,json,os,re,subprocess,sys
from pathlib import Path
from zoneinfo import ZoneInfo
from urllib import request,error
from social_pipeline.remote_slot_journal import Journal,Slot,need,sha,digest,encode,STAGES,Held
from social_pipeline.git_slot_transport import GitRefTransport
from social_pipeline.catalog_scene_director import verify_catalog_direction
ROOT=Path(__file__).resolve().parents[1]
REPO="lazyinvestor1209/test-ai-platform";REPO_ID=1471139370;OWNER_ID=360935507
UTC=dt.timezone.utc;IST=ZoneInfo("Asia/Kolkata")
REQUIRED_FILES={"social_pipeline/recurring_source_release.py","social_pipeline/recurring_source_runner.py","social_pipeline/recurring_runtime_bridge.py","social_pipeline/recurring_generation.py","social_pipeline/catalog_scene_director.py","social_pipeline/scene_director.py","social_pipeline/remote_slot_journal.py","social_pipeline/git_slot_transport.py","social_pipeline/generation_preview.py","social_pipeline/stage_machine.py",".github/workflows/recurring-reel.yml"}
INTENT_FIELDS={"account","day","hour","repo_id","owner_id","route_id","issue_number","issue_id","head","contract_sha256","schedule_sha256","route_map_sha256","request_id","idempotency_key"}
BUNDLE_FIELDS={"schema","mode","slot","run_id","request_id","ledger_commit","source_identity","source_id","source_review_sha256","template_sha256","transcript_sha256","scene_plan_sha256","files","actual_voice","publication_authorized"}
def hash_file(p):
    h=hashlib.sha256()
    with p.open("rb") as r:
        for part in iter(lambda:r.read(1048576),b""):h.update(part)
    return h.hexdigest()
def strict_json(raw):
    def unique(pairs):
        d=dict(pairs);need(len(d)==len(pairs),"DUPLICATE_JSON_KEY");return d
    return json.loads(raw,object_pairs_hook=unique)
def numeric(x):return isinstance(x,str) and re.fullmatch("[1-9][0-9]*",x) is not None
def gate(env,event,config,now,root=ROOT,checkout=None):
    need(type(config) is dict and config.get("schema")==1 and config.get("mode")=="source-only" and type(config.get("admission")) is dict,"SOURCE_RELEASE_DISABLED")
    a=config["admission"]
    need(set(a)=={"account","release_at","contract_sha256","route_map_sha256","schedule_sha256","issue_id","owner_approval_sha256","files","candidate_modules"}
         and a["account"]=="nursing" and sha(a["owner_approval_sha256"]) and type(a["issue_id"]) is int and a["issue_id"]>0,"SOURCE_RELEASE_SCOPE")
    need(type(a["files"]) is dict and REQUIRED_FILES.issubset(a["files"]) and type(a["candidate_modules"]) is list and bool(a["candidate_modules"]),"EXECUTABLE_MANIFEST")
    for mod in a["candidate_modules"]:
        need(isinstance(mod,str) and re.fullmatch(r"social_previews\.[a-z0-9_]+\.candidate",mod) and mod.replace(".","/")+".py" in a["files"],"CANDIDATE_PIN")
    for mod in a["candidate_modules"]:
        folder=root/Path(mod.replace(".","/")).parent
        need(folder.is_dir() and all(str(p.relative_to(root)) in a["files"] for p in folder.rglob("*") if p.is_file() and "__pycache__" not in p.parts and not p.name.startswith("test_")),"CANDIDATE_TRANSITIVE_PIN")
    for rel,h in a["files"].items():
        need(isinstance(rel,str) and re.fullmatch(r"(?:social_pipeline|social_previews|social_motion|social_voice|\.github/workflows)/[A-Za-z0-9_./-]+",rel)
             and ".." not in Path(rel).parts and sha(h),"EXECUTABLE_PATH")
        p=root/rel;need(p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(root.resolve()) and hash_file(p)==h,"EXECUTABLE_DRIFT")
    need(digest(a["files"])==a["contract_sha256"],"EXECUTABLE_CONTRACT_DRIFT")
    need(env.get("GITHUB_EVENT_NAME")=="workflow_dispatch" and env.get("GITHUB_REPOSITORY")==REPO and env.get("GITHUB_REF")=="refs/heads/main"
      and env.get("GITHUB_WORKFLOW_REF")==REPO+"/.github/workflows/recurring-reel.yml@refs/heads/main" and env.get("GITHUB_RUN_ATTEMPT")=="1" and numeric(env.get("GITHUB_RUN_ID"))
      and env.get("GITHUB_REPOSITORY_ID")==str(REPO_ID) and env.get("GITHUB_REPOSITORY_OWNER_ID")==str(OWNER_ID) and event.get("repository",{}).get("owner",{}).get("id")==OWNER_ID and event.get("repository",{}).get("id")==REPO_ID and event.get("repository",{}).get("full_name")==REPO and event.get("sender",{}).get("id")==OWNER_ID and event.get("ref") in ("main","refs/heads/main"),"DISPATCH_SCOPE")
    raw=event.get("inputs",{});need(type(raw) is dict and set(raw)=={"intent"} and isinstance(raw["intent"],str) and len(raw["intent"])<4096,"DISPATCH_INPUT")
    i=strict_json(raw["intent"]);need(type(i) is dict and set(i)==INTENT_FIELDS and i["account"]==a["account"] and i["repo_id"]==REPO_ID and i["owner_id"]==OWNER_ID
      and i["route_id"]=="nursing-reel" and i["issue_number"]==820 and i["issue_id"]==a["issue_id"] and type(i["hour"]) is int and i["hour"] in (6,16,19) and sha(i["request_id"],32),"NOMINAL_SCOPE")
    if checkout is None:checkout=subprocess.check_output(["git","rev-parse","HEAD"],cwd=root,text=True).strip()
    need(sha(i["head"],40) and i["head"]==env.get("GITHUB_SHA")==checkout and all(sha(i[k]) and i[k]==a[k] for k in ("contract_sha256","route_map_sha256","schedule_sha256")),"HEAD_OR_RELEASE_DRIFT")
    day=dt.date.fromisoformat(i["day"]);need(day.isoformat()==i["day"],"DAY_SCOPE")
    nominal=dt.datetime.combine(day,dt.time(i["hour"]),IST).astimezone(UTC);cutover=dt.datetime.fromisoformat(a["release_at"])
    need(cutover.tzinfo is not None and cutover.utcoffset()==dt.timedelta(0) and now.tzinfo is not None and nominal>=cutover and now>=nominal+dt.timedelta(minutes=10),"NOT_DUE_OR_PRE_CUTOVER")
    stable="|".join(("nursing",f"{REPO_ID}:nursing-reel:reel-{day.isoformat()}-{i['hour']:02d}",i["contract_sha256"],i["route_map_sha256"]))
    need(i["idempotency_key"]==stable,"IDEMPOTENCY_DRIFT")
    return i,a,Slot(i["account"],i["day"],i["hour"],i["contract_sha256"],i["route_map_sha256"],i["schedule_sha256"],i["head"])
def bundle(out,i,slot,run,ledger_commit,source):
    paths=sorted(out.iterdir());files={}
    for p in paths:
        need(p.is_file() and not p.is_symlink() and re.fullmatch(r"(?:source|manifest|visual|stage-summary|native-preview-receipt)\.json|scene-[1-9][0-9]*\.png|native-preview\.mp4",p.name),"UNEXPECTED_ARTIFACT_FILE")
        need(0<p.stat().st_size<=100_000_000,"ARTIFACT_FILE_SIZE")
        files[p.name]={"size":p.stat().st_size,"sha256":hash_file(p)}
    required={"source.json","manifest.json","visual.json","stage-summary.json","native-preview.mp4","native-preview-receipt.json"}
    need(required.issubset(files) and any(k.startswith("scene-") for k in files),"INCOMPLETE_SOURCE_BUNDLE")
    m=strict_json((out/"manifest.json").read_bytes())
    b={"schema":1,"mode":"actual-source-only","slot":slot.value,"run_id":run,"request_id":i["request_id"],"ledger_commit":ledger_commit,"source_identity":m["identity"],"source_id":m["source_id"],
       "source_review_sha256":files["source.json"]["sha256"],"template_sha256":files["manifest.json"]["sha256"],"transcript_sha256":m["transcript_sha256"],"scene_plan_sha256":m["scene_plan_sha256"],
       "files":files,"actual_voice":False,"publication_authorized":False}
    need(source["source_identity"]==b["source_identity"] and source["source_id"]==b["source_id"],"SOURCE_RECEIPT_DRIFT")
    verify_catalog_direction(m,source)
    (out/"bundle.json").write_bytes(encode(b));return b
def verify_bundle(folder,expected_hash,slot,i,run):
    p=folder/"bundle.json";need(p.is_file() and not p.is_symlink() and p.stat().st_size<=100_000 and sha(expected_hash) and hash_file(p)==expected_hash,"BUNDLE_SHA_DRIFT")
    b=strict_json(p.read_bytes())
    need(type(b) is dict and set(b)==BUNDLE_FIELDS and b["schema"]==1 and b["mode"]=="actual-source-only" and b["slot"]==slot.value and b["run_id"]==run and b["request_id"]==i["request_id"]
      and sha(b["ledger_commit"],40) and all(sha(b[k]) for k in ("source_review_sha256","template_sha256","transcript_sha256","scene_plan_sha256")) and b["actual_voice"] is False and b["publication_authorized"] is False
      and all(isinstance(b[k],str) and re.fullmatch("[A-Za-z0-9._-]{1,180}",b[k]) for k in ("source_id","source_identity")),"BUNDLE_SCOPE")
    files=b["files"];need(type(files) is dict and len(files)<=20 and {"source.json","manifest.json","visual.json","stage-summary.json","native-preview-receipt.json","native-preview.mp4"}.issubset(files)
      and {p.name for p in folder.iterdir()}==set(files)|{"bundle.json"},"ARTIFACT_MEMBER_SET")
    for n,v in files.items():
        need(re.fullmatch(r"(?:source|manifest|visual|stage-summary|native-preview-receipt)\.json|scene-[1-9][0-9]*\.png|native-preview\.mp4",n) and type(v) is dict and set(v)=={"size","sha256"} and type(v["size"]) is int and 0<v["size"]<=100_000_000 and sha(v["sha256"]),"ARTIFACT_MEMBER_SCOPE")
        p=folder/n;need(p.is_file() and not p.is_symlink() and p.stat().st_size==v["size"] and hash_file(p)==v["sha256"],"ARTIFACT_MEMBER_DRIFT")
    need(files["source.json"]["sha256"]==b["source_review_sha256"] and files["manifest.json"]["sha256"]==b["template_sha256"],"SOURCE_MANIFEST_DRIFT")
    manifest=strict_json((folder/"manifest.json").read_bytes());source=strict_json((folder/"source.json").read_bytes());visual=strict_json((folder/"native-preview-receipt.json").read_bytes());summary=strict_json((folder/"stage-summary.json").read_bytes())
    need(manifest["identity"]==b["source_identity"] and manifest["source_id"]==b["source_id"] and manifest["transcript_sha256"]==b["transcript_sha256"] and manifest["scene_plan_sha256"]==b["scene_plan_sha256"]
      and source["manifest"]==manifest and source["source"]["official_facts_verified"] is True and source["source"]["rights_verified"] is True
      and summary.get("stage")=="voice_reserve" and summary.get("publish_authorized") is False and summary.get("contract_sha256")==slot.contract
      and visual["video_sha256"]==files["native-preview.mp4"]["sha256"] and visual["decoded_full"] is True and visual["actual_native_frames"]>0 and visual["actual_audio"] is False,"SOURCE_VISUAL_RECEIPT")
    verify_catalog_direction(manifest,source["source"])
    return b
def verify_metadata(m,artifact_id,archive_sha,run,head):
    need(numeric(artifact_id) and numeric(run) and sha(archive_sha) and type(m) is dict and str(m.get("id"))==artifact_id and m.get("expired") is False
      and m.get("digest")=="sha256:"+archive_sha and m.get("name")=="nominal-source-"+run
      and str(m.get("workflow_run",{}).get("id"))==run and m["workflow_run"].get("head_sha")==head and m["workflow_run"].get("repository_id")==REPO_ID,"ARTIFACT_METADATA_DRIFT")
    return True
class NoRedirect(request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):raise Held("GITHUB_REDIRECT_HELD")
def api_transport(token):
    need(isinstance(token,str) and bool(token),"SCOPED_TOKEN_REQUIRED")
    def send(method,path,data=None):
        need(path.startswith("/repos/"+REPO+"/") and method in ("GET","POST","PATCH"),"GITHUB_API_SCOPE")
        req=request.Request("https://api.github.com"+path,data=None if data is None else encode(data),method=method,headers={"Authorization":"Bearer "+token,"Accept":"application/vnd.github+json","Content-Type":"application/json","User-Agent":"JustMockAI-source-journal","X-GitHub-Api-Version":"2022-11-28"})
        try:
            with request.build_opener(NoRedirect()).open(req,timeout=30) as resp:
                raw=resp.read(5_000_000);return resp.status,strict_json(raw)
        except error.HTTPError as e:
            return e.code,{}
        except Exception:raise Held("GITHUB_REQUEST_UNCONFIRMED") from None
    return send
def verified_metadata(transport,artifact_id,archive_sha,run,head):
    code,m=transport("GET",f"/repos/{REPO}/actions/artifacts/{artifact_id}")
    need(code==200,"ARTIFACT_READ_UNAVAILABLE");verify_metadata(m,artifact_id,archive_sha,run,head)
def commit_source_prefix(journal,slot,b,descriptor,run_claim):
    """Commit only research→visual preflight from fully verified source bundle.
    Never create voice_reserve or any provider intent. Descriptor bytes were
    independently read in separate read-only job.
    """
    need(descriptor["sha256"]==hashlib.sha256(encode(b)).hexdigest() and descriptor["size"]==len(encode(b)) and b["slot"]==slot.value and b["actual_voice"] is False and b["publication_authorized"] is False,"JOURNAL_BUNDLE_BINDING")
    tip,row=journal.start(slot)
    need(row["status"]=="ready" and row["next"]<=STAGES.index("voice_reserve") and all(e["result"]==descriptor for e in row["history"]),"JOURNAL_PREFIX_DRIFT")
    while row["next"]<STAGES.index("voice_reserve"):
        stage=STAGES[row["next"]]
        admission={"mode":"local_template","source_review_sha256":descriptor["sha256"],"template_sha256":b["template_sha256"],"transcript_sha256":b["transcript_sha256"]} if stage in ("script_reserve","script") else None
        tip,c=journal.claim(slot,run_claim,stage,tip,script_admission=admission)
        tip,row=journal.finish(slot,tip,c,descriptor)
    return tip,row
def check_ledger(transport,b,slot):
    branch="sarkaripe-social-publisher-state";path=f"/repos/{REPO}/git/ref/heads/{branch}"
    code,ref=transport("GET",path);need(code==200 and ref.get("ref")=="refs/heads/"+branch and ref.get("object",{}).get("sha")==b["ledger_commit"],"FRESH_ACCOUNT_LEDGER_DRIFT")
    code,obj=transport("GET",f"/repos/{REPO}/contents/ledger.json?ref={b['ledger_commit']}")
    need(code==200 and obj.get("encoding")=="base64","ACCOUNT_LEDGER_UNAVAILABLE")
    ledger=strict_json(base64.b64decode(obj["content"]));nominal=f"reel-{slot.day}-{slot.hour:02d}"
    need(type(ledger.get("slots")) is dict and type(ledger.get("used_ids")) is list and nominal not in ledger["slots"]
      and all(type(e) is dict and e.get("status")=="published" for e in ledger["slots"].values()) and b["source_id"] not in ledger["used_ids"] and b["source_identity"] not in ledger["used_ids"],"ACCOUNT_SLOT_OR_SOURCE_USED")
    code,ref=transport("GET",path);need(code==200 and ref.get("object",{}).get("sha")==b["ledger_commit"],"FRESH_ACCOUNT_LEDGER_DRIFT")
def load_gate():
    env=os.environ;event=strict_json(Path(env["GITHUB_EVENT_PATH"]).read_bytes());config=strict_json((ROOT/"social_pipeline/recurring_source_admission.json").read_bytes())
    return gate(env,event,config,dt.datetime.now(UTC))
def output(k,v):
    need(isinstance(v,str) and "\n" not in v and "\r" not in v,"OUTPUT_SCOPE")
    with Path(os.environ["GITHUB_OUTPUT"]).open("a") as f:f.write(k+"="+v+"\n")
def main():
    i,a,slot=load_gate();mode=sys.argv[1];run=os.environ["GITHUB_RUN_ID"]
    if mode=="gate":
        output("authorized","true");return
    artifact_id=os.environ["ARTIFACT_ID"];archive_sha=os.environ["ARTIFACT_DIGEST"];bundle_sha=os.environ["BUNDLE_SHA"]
    if mode=="verify":
        b=verify_bundle(Path(sys.argv[2]),bundle_sha,slot,i,run)
        verified_metadata(api_transport(os.environ["ARTIFACT_READ_TOKEN"]),artifact_id,archive_sha,run,slot.head)
        output("bundle_b64",base64.b64encode(encode(b)).decode());return
    need(mode=="commit","EXPLICIT_SOURCE_MODE_REQUIRED")
    raw=base64.b64decode(os.environ["VERIFIED_BUNDLE_B64"]);need(len(raw)<=100_000 and hashlib.sha256(raw).hexdigest()==bundle_sha,"VERIFIED_BUNDLE_OUTPUT_DRIFT")
    b=strict_json(raw)
    transport=api_transport(os.environ["JOURNAL_WRITE_TOKEN"])
    verified_metadata(transport,artifact_id,archive_sha,run,slot.head);check_ledger(transport,b,slot)
    descriptor={"uri":f"artifact:{run}:{artifact_id}:bundle.json","sha256":bundle_sha,"size":len(raw)}
    tip,row=commit_source_prefix(Journal(GitRefTransport(transport)),slot,b,descriptor,hashlib.sha256((run+":"+i["request_id"]).encode()).hexdigest()[:32])
    print("Verified SOURCE-ONLY journal staged; voice not reserved; no publication.",tip)
    need(STAGES[row["next"]]=="voice_reserve","SOURCE_PREFIX_STOP")
if __name__=="__main__":
    try:main()
    except Exception as e:
        message=str(e);print(message if re.fullmatch("[A-Z0-9_]{1,100}",message) else "SOURCE_RELEASE_HELD",file=sys.stderr);sys.exit(1)
