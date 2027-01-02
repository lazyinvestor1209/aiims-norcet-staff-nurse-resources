"""Stdlib atomic invocation claim; never sends provider requests.

Separate process wrapper consumes the remote permit once, then replaces itself
with a sanitized token-free provider process. Raw invocation capability is
passed once through a private pipe, never environment/output/Git.
"""
import hashlib,hmac,json,os,secrets,sys
from pathlib import Path
from social_pipeline import recurring_voice_continuation as c,recurring_source_release as s
from social_pipeline.remote_slot_journal import Journal,need,sha,encode,Held,digest
from social_pipeline.git_slot_transport import GitRefTransport
def consumption_ref(slot):
    return f"heads/social-voice-consumed-v1/{slot.account}/{slot.day}/{slot.hour:02d}00"
def binding(slot,a,run,permit,reservation_desc):
    return {"slot":slot.value,"project_sha256":a["project_sha256"],"provider_day":a["provider_day"],"run_id":run,"permit_sha256":digest(permit),"reservation_descriptor":reservation_desc,"purpose":"one-provider-invocation"}
def consume(git,slot,a,run,permit,reservation_desc):
    raw=secrets.token_hex(32);record={**binding(slot,a,run,permit,reservation_desc),"nonce_sha256":hashlib.sha256(raw.encode()).hexdigest()}
    ref=consumption_ref(slot)
    need(git.read(ref) is None,"VOICE_INVOCATION_ALREADY_CONSUMED")
    try:commit=git.create(ref,record)
    except Exception:raise Held("VOICE_INVOCATION_CREATE_UNCONFIRMED") from None
    need(git.read(ref)==(commit,record),"VOICE_INVOCATION_READBACK_UNCONFIRMED")
    return {"ref":ref,"commit":commit,"record":record,"capability":raw}
def validate_handoff(envelope,slot,a,run,permit,reservation_desc):
    need(type(envelope) is dict and set(envelope)=={"ref","commit","record","capability"} and envelope["ref"]==consumption_ref(slot) and sha(envelope["commit"],40)
      and sha(envelope["capability"]) and type(envelope["record"]) is dict,"VOICE_INVOCATION_HANDOFF")
    record=envelope["record"];expected={**binding(slot,a,run,permit,reservation_desc),"nonce_sha256":hashlib.sha256(envelope["capability"].encode()).hexdigest()}
    need(record==expected,"VOICE_INVOCATION_BINDING")
    return {k:envelope[k] for k in ("ref","commit","record")}
def read_handoff(slot,a,run,permit,reservation_desc):
    # Private inherited one-use pipe; bytes are consumed exactly once, not
    # copied via reusable job output. An ordinary direct call has no pipe.
    value=os.environ.pop("VOICE_CONSUMPTION_FD","")
    need(value.isdecimal() and 3<=int(value)<=1024,"VOICE_INVOCATION_HANDOFF_REQUIRED")
    fd=int(value)
    try:
        with os.fdopen(fd,"rb",closefd=True) as pipe:raw=pipe.read(16385)
        need(0<len(raw)<=16384,"VOICE_INVOCATION_HANDOFF_REQUIRED")
        return validate_handoff(s.strict_json(raw),slot,a,run,permit,reservation_desc)
    except OSError:raise Held("VOICE_INVOCATION_HANDOFF_REQUIRED") from None
def verify_consumed_receipt(git,slot,a,run,permit,desc,consumption):
    need(type(consumption) is dict and set(consumption)=={"ref","commit","record"} and consumption["ref"]==consumption_ref(slot) and sha(consumption["commit"],40),"VOICE_CONSUMPTION_RECEIPT")
    record=consumption["record"];expected=binding(slot,a,run,permit,desc)
    need(type(record) is dict and set(record)==set(expected)|{"nonce_sha256"} and sha(record["nonce_sha256"]) and all(record[k]==v for k,v in expected.items())
      and git.read(consumption["ref"])==(consumption["commit"],record),"VOICE_CONSUMPTION_RECEIPT_DRIFT")
def main():
    i,sa,slot,a=c.load();run=os.environ["GITHUB_RUN_ID"]
    source,res_dir,out=map(Path,sys.argv[1:4])
    # This stdlib process alone gets scoped Git write token. It verifies actual
    # source and reservation metadata without importing any provider/renderer.
    token=os.environ.pop("CONSUMPTION_WRITE_TOKEN","")
    transport=s.api_transport(token);git=GitRefTransport(transport);j=Journal(git)
    b=s.verify_bundle(source,os.environ["SOURCE_BUNDLE_SHA"],slot,i,run);c.source_scope(b,a,slot,run)
    s.verified_metadata(transport,os.environ["SOURCE_ARTIFACT_ID"],os.environ["SOURCE_ARTIFACT_DIGEST"],run,slot.head)
    source_desc=c.descriptor(run,os.environ["SOURCE_ARTIFACT_ID"],"bundle.json",(source/"bundle.json").read_bytes())
    res=c.read_exact(res_dir/"reservation.json",os.environ["RESERVATION_SHA"])
    c.artifact_meta(transport,os.environ["RESERVATION_ID"],os.environ["RESERVATION_DIGEST"],run,slot.head,"nominal-voice-reservation")
    rd=c.descriptor(run,os.environ["RESERVATION_ID"],"reservation.json",(res_dir/"reservation.json").read_bytes())
    _,permit=c.env_data("PERMIT_B64");_,commitment=c.bind_key(os.environ.get("ACCOUNT_GEMINI_KEY",""),a,slot,run)
    need(hmac.compare_digest(commitment,res["key_commitment"]) and res["source_descriptor"]==source_desc,"KEY_OR_SOURCE_BINDING_DRIFT")
    c.verify_effect(j,git,slot,a,res,permit,rd,run);s.check_ledger(transport,b,slot)
    need(not out.exists(),"VOICE_OUTPUT_ALREADY_EXISTS")
    envelope=consume(git,slot,a,run,permit,rd)
    # No Git credential is inherited by provider process. Pipe read is the
    # only handoff, consumed once; duplicate wrapper loses atomic ref create.
    env=dict(os.environ)
    for name in ("CONSUMPTION_WRITE_TOKEN","CONTINUATION_READ_TOKEN","GITHUB_TOKEN","GH_TOKEN","JOURNAL_TOKEN","PIPELINE_WRITE_TOKEN","SOURCE_READ_TOKEN","ARTIFACT_READ_TOKEN","ACTIONS_RUNTIME_TOKEN"):
        env.pop(name,None)
    read_fd,write_fd=os.pipe()
    os.set_inheritable(read_fd,True)
    raw=encode(envelope);need(len(raw)<4096,"VOICE_HANDOFF_SIZE")
    try:
        need(os.write(write_fd,raw)==len(raw),"VOICE_HANDOFF_WRITE")
    finally:os.close(write_fd)
    env["VOICE_CONSUMPTION_FD"]=str(read_fd)
    os.execve(sys.executable,[sys.executable,"-m","social_pipeline.recurring_voice_media","call",str(source),str(res_dir),str(out)],env)
if __name__=="__main__":
    try:main()
    except Exception as e:
        import re
        message=str(e);print(message if re.fullmatch("[A-Z0-9_]{1,100}",message) else "VOICE_INVOCATION_HELD",file=sys.stderr);sys.exit(1)
