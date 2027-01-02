"""Separately admitted replacement for two successful but inaccessible encrypted drafts.
No replay of #1227 claims, no Exams, no publisher/paid fallback.
"""
from __future__ import annotations
import datetime as dt,json,os,sys,urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
DIR=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from social_previews.voice_batch_review import review as base

COMMAND="recover-voice-drafts-2bcdaf3e-once"
FLOW=base.REPO+"/.github/workflows/voice-draft-recovery-once.yml@refs/heads/main"
CERT_SHA="2bcdaf3e4e57516df60218d8a84062e79a26727314962c2513e8a1391ae9cc61"
PRIVATE_BACKUP_SHA="a6a31f5b0f85da31cbfdd011ebf0a89250a297063bc1005f9dc97729e5b7d48d"
OLD_RUN=53323949710
OLD_HEAD="14819a88118d4d94c43f2b4558371ab81d27eb98"
PROOFS={
 "nursing":{"ident":"nursing-concept","transcript":"d463a726599f3bfb11361801f1715dd3aa09e73c513eedf66f05601a801d34a1","prior_commit":"b75b06f280f1bfb5de1d5010fe288c5aa92bfa5a","job":165138855297,"artifact":18474884363,"digest":"sha256:31e4bc6240908639ad94284614836d25f5d75624c2df49aafed8cc7a3fb5d91e","prior_audio_sha":"c064d040316722f5c1367467fbd29f8842ee956b8476552153362eec9d3a84d8"},
 "youtube":{"ident":"youtube-continuation","transcript":"7f12b44bee3a8bbfcd84d65cf078a6e53c1c2ac8a7cd06d768c442f09f163b0b","prior_commit":"368c30d47ec9a890aa72e9eb08368f6a945f99d4","job":165138855659,"artifact":18475817358,"digest":"sha256:dad719771c6d10f3e3554e6a4865b430e0cb47f05718957c7454856741cdec0d","prior_audio_sha":"059d79a7fac9706f90fc0bf320aec8ddac7b6ed724e88f3a2844466e985f9247"}
}
# This isolated entrypoint reuses the prior exact authorization gate with the
# new exact workflow and command; old order, scripts, claims remain untouched.
base.FLOW=FLOW
base.COMMAND=COMMAND
def old_ref(row):return base.reservation_ref(row)
def replacement_ref(row):
 return "refs/heads/preview-voice-recovery-claims/20270102-2bcdaf3e-"+row["transcript_sha256"]
def exact(project):
 base.need(project in PROOFS,"RECOVERY_EXAMS_OUT_OF_SCOPE")
 proof=PROOFS[project];row=base.load_manifest()["scripts"][proof["ident"]]
 base.need(row["project"]==project and row["transcript_sha256"]==proof["transcript"],"RECOVERY_SCRIPT_DRIFT")
 return proof,row
def certificate():
 cert=DIR/"recipient-cert.pem"
 b=cert.read_bytes()
 base.need(base.digest(b)==CERT_SHA and b.startswith(b"-----BEGIN CERTIFICATE-----") and b"PRIVATE KEY" not in b,"RECOVERY_CERT_PIN_REQUIRED")
 base.openssl("x509","-in",str(cert),"-noout","-checkend","3600")
 base.need(bool(base.openssl("cms","-encrypt","-binary","-aes-256-gcm","-outform","DER",str(cert),stdin=b"recovery-fixture")),"RECOVERY_CERT_INVALID")
 return cert
def get_proof(path,token,opener=None):
 known={f"/actions/runs/{OLD_RUN}",f"/actions/runs/{OLD_RUN}/jobs",f"/actions/runs/{OLD_RUN}/artifacts"}
 base.need(path in known,"RECOVERY_READ_SCOPE")
 url="https://api.github.com/repos/"+base.REPO+path
 req=urllib.request.Request(url,headers={"Authorization":"Bearer "+token,"Accept":"application/vnd.github+json","User-Agent":"justmockai-voice-recovery"},method="GET")
 try:
  with (opener or urllib.request.build_opener(base.NoRedirect())).open(req,timeout=15) as res:
   base.need(res.status==200 and res.geturl()==url,"RECOVERY_READ_STATUS");b=res.read(1_000_001)
  base.need(len(b)<=1_000_000,"RECOVERY_READ_LIMIT")
  return base.strict_json(b)
 except Exception:raise base.Hold("RECOVERY_PRIOR_EVIDENCE_UNAVAILABLE") from None
def verify_prior(project,proof,row,token,reader=get_proof):
 # Historical original reservation must remain exact and immutable.
 base.need(base.git("ls-remote","--heads","origin",old_ref(row)).split()[:1]==[proof["prior_commit"]],"ORIGINAL_VOICE_CLAIM_DRIFT")
 run=reader(f"/actions/runs/{OLD_RUN}",token)
 base.need(all(run.get(k)==v for k,v in {"id":OLD_RUN,"head_sha":OLD_HEAD,"event":"issue_comment","path":".github/workflows/voice-batch-review-once.yml","run_attempt":1,"status":"completed","conclusion":"failure"}.items())
  and run.get("actor",{}).get("id")==base.OWNER and run.get("triggering_actor",{}).get("id")==base.OWNER,"ORIGINAL_RUN_DRIFT")
 jobs=reader(f"/actions/runs/{OLD_RUN}/jobs",token).get("jobs")
 matches=[j for j in jobs if j.get("id")==proof["job"]]
 base.need(len(matches)==1 and matches[0].get("status")=="completed" and matches[0].get("conclusion")=="success","ORIGINAL_JOB_NOT_CONFIRMED")
 artifacts=reader(f"/actions/runs/{OLD_RUN}/artifacts",token).get("artifacts",[])
 matches=[x for x in artifacts if x.get("id")==proof["artifact"]]
 base.need(len(matches)==1,"ORIGINAL_ARTIFACT_NOT_UNIQUE")
 artifact=matches[0]
 base.need(all(artifact.get(k)==v for k,v in {"id":proof["artifact"],"name":f"encrypted-voice-drafts-{project}-{OLD_RUN}","digest":proof["digest"],"expired":False}.items())
   and artifact.get("workflow_run",{}).get("id")==OLD_RUN and artifact["workflow_run"].get("head_sha")==OLD_HEAD,"ORIGINAL_ARTIFACT_DRIFT")
 return True
def reserve_replacement(project,proof,row,a,pin,key_proof,request_sha,verify):
 ref=replacement_ref(row)
 base.need(verify()==a and not base.git("ls-remote","--heads","origin",ref),"REPLACEMENT_ALREADY_RESERVED_NO_REPLAY")
 record={**a,"status":"replacement-reserved-do-not-replay","reason":"prior successful encrypted artifact inaccessible after confirmed review-computer reset; original claim unchanged","prior_run":OLD_RUN,"prior_claim":proof["prior_commit"],"prior_artifact_id":proof["artifact"],"prior_artifact_sha256":proof["digest"],"prior_audio_sha256":proof["prior_audio_sha"],"recipient_cert_sha256":CERT_SHA,"private_backup_sha256":PRIVATE_BACKUP_SHA,"script_id":proof["ident"],"transcript_sha256":row["transcript_sha256"],"project":project,"project_sha256":pin,"key_proof":key_proof,"request_sha256":request_sha,"model":base.MODEL,"voice":base.VOICE,"calls":1}
 blob=base.git("hash-object","-w","--stdin",stdin=(json.dumps(record,sort_keys=True)+"\n").encode())
 tree=base.git("mktree",stdin=f"100644 blob {blob}\treceipt.json\n".encode())
 commit=base.git("-c","user.name=JustMockAI voice recovery","-c","user.email=actions@users.noreply.github.com","commit-tree",tree,"-m","Reserve one explicit replacement voice draft; preserve original")
 base.need(verify()==a,"RECOVERY_OWNER_CONTEXT_CHANGED")
 base.git("push",f"--force-with-lease={ref}:","origin",f"{commit}:{ref}")
 base.need(base.git("ls-remote","--heads","origin",ref).split()[:1]==[commit] and base.git("ls-remote","--heads","origin",old_ref(row)).split()[:1]==[proof["prior_commit"]] and verify()==a,"RECOVERY_RESERVATION_UNCONFIRMED")
 return commit

def actual_timing(data,receipt,row,out,cert,proof):
 # Voice is already privately encrypted. Optional local ASR cannot cause
 # another provider call and cannot lose or block that immutable audio.
 try:
  from social_pipeline.actual_asr import align_audio_graded,MODEL_LOCK_SHA
  import tempfile
  model=Path(os.environ["RUNNER_TEMP"])/"asr-model"
  if not model.is_dir():raise base.Hold("ASR_MODEL_UNAVAILABLE")
  with tempfile.TemporaryDirectory(dir=os.environ["RUNNER_TEMP"]) as d:
   wav=Path(d)/"narration.wav";wav.write_bytes(data)
   graded=align_audio_graded(wav,receipt["audio_sha256"]," ".join(row["sections"]),row["transcript_sha256"],model,expected_model_lock_sha256=MODEL_LOCK_SHA,section_texts=row["sections"],provider_receipt_sha256=base.digest(json.dumps(receipt,sort_keys=True,separators=(",",":"))),provider_transcript_sha256=row["transcript_sha256"])
  need=graded.get("actual_asr_executed") is True and graded.get("word_timestamps_measured") is True and graded.get("audio_sha256")==receipt["audio_sha256"]
  base.need(need,"ASR_RECEIPT_HELD")
  base.encrypt(cert,out,proof["ident"]+"-timing",data,{**receipt,"actual_asr":graded})
  print("ACTUAL_LOCAL_ASR_MEASURED",proof["ident"],flush=True)
 except Exception:
  print("LOCAL_ASR_HELD; original encrypted WAV retained, no TTS replay",flush=True)

def run(project):
 proof,row=exact(project);cert=certificate()
 env=dict(os.environ);event=base.strict_json(Path(env["GITHUB_EVENT_PATH"]).read_bytes())
 raw=os.environ.pop("ACCOUNT_GEMINI_KEY","");env.pop("ACCOUNT_GEMINI_KEY",None)
 token=os.environ.pop("VOICE_GITHUB_READ_TOKEN","");env.pop("VOICE_GITHUB_READ_TOKEN",None)
 base.need(token and not any(c.isspace() for c in token) and not any(os.environ.get(s) for s in base.SECRET_NAMES.values()),"RECOVERY_TOKEN_OR_SCOPE")
 verify=lambda:base.verify_live(env,event,project,token)
 a=verify();key,pin,key_proof=base.bind(project,raw);verify_prior(project,proof,row,token)
 body=base.payload_for(proof["ident"],row);request_sha=base.digest(body)
 out=Path(os.environ["RUNNER_TEMP"])/"voice-recovery";base.need(not out.exists(),"RECOVERY_OUTPUT_NOT_FRESH")
 claim=reserve_replacement(project,proof,row,a,pin,key_proof,request_sha,verify)
 base.need(verify()==a and verify_prior(project,proof,row,token),"RECOVERY_PRIOR_CONTEXT_CHANGED")
 data,qa=base.request_once(key,body," ".join(row["sections"]))
 receipt={**a,**qa,"script_id":proof["ident"],"model":base.MODEL,"voice":base.VOICE,"source":row["source"],"project":project,"project_proof":key_proof,"request_sha256":request_sha,"transcript_sha256":row["transcript_sha256"],"replacement_claim":claim,"prior_claim":proof["prior_commit"],"prior_artifact_id":proof["artifact"],"prior_audio_sha256":proof["prior_audio_sha"],"recipient_cert_sha256":CERT_SHA,"requests":1,"status":"ENCRYPTED REPLACEMENT VOICE DRAFT ONLY"}
 base.encrypt(cert,out,proof["ident"],data,receipt)
 print(f"RECOVERY_VOICE_READY {proof['ident']} seconds={qa['seconds']:.3f} sha256={qa['audio_sha256']}",flush=True)
 # Private ephemeral runner bytes for trusted later local ASR, never uploaded raw.
 local=Path(os.environ["RUNNER_TEMP"])/"voice-recovery-local";local.mkdir(mode=0o700)
 (local/"narration.wav").write_bytes(data);(local/"receipt.json").write_text(json.dumps(receipt,sort_keys=True))
 for p in local.iterdir():p.chmod(0o600)

def measure(project):
 proof,row=exact(project);cert=certificate();local=Path(os.environ["RUNNER_TEMP"])/"voice-recovery-local"
 try:
  receipt=base.strict_json((local/"receipt.json").read_bytes());data=(local/"narration.wav").read_bytes()
  base.need(receipt["script_id"]==proof["ident"] and receipt["transcript_sha256"]==row["transcript_sha256"] and receipt["audio_sha256"]==base.digest(data) and receipt["head"]==os.environ["GITHUB_SHA"] and receipt["run_id"]==os.environ["GITHUB_RUN_ID"],"ASR_LOCAL_RECEIPT_CHANGED")
  actual_timing(data,receipt,row,Path(os.environ["RUNNER_TEMP"])/"voice-recovery-timing",cert,proof)
 finally:
  for name in ("narration.wav","receipt.json"):
   (local/name).unlink(missing_ok=True)
def main():
 try:
  if sys.argv[1:]==["offline"]:
   certificate()
   for project in PROOFS:
    proof,row=exact(project);base.payload_for(proof["ident"],row);base.need(old_ref(row)!=replacement_ref(row),"RECOVERY_REF_COLLISION")
   print("Recovery exact input/ciphertext preflight passed; no provider");return 0
  if len(sys.argv)==3 and sys.argv[1]=="measure":measure(sys.argv[2]);return 0
  base.need(len(sys.argv)==2,"RECOVERY_COMMAND_SCOPE");run(sys.argv[1]);return 0
 except base.Hold as e:print("VOICE RECOVERY HELD:",str(e),file=sys.stderr);return 1
 except Exception:print("VOICE RECOVERY HELD: unexpected or uncertain; no replay",file=sys.stderr);return 1
if __name__=="__main__":raise SystemExit(main())
