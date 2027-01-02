"""Exact one-time owner diagnostic. No provider, billing, publish, or repo write."""
import base64,datetime as dt,hashlib,hmac,json,os,re,subprocess,sys
from pathlib import Path
from social_project_audit import project_binding as prior
ROOT=Path(__file__).resolve().parent
COMMAND="verify-full-key-binding-20270102-retry1"
WORKFLOW="full-gemini-key-binding.yml"
N_HINT="bfad98f7c3b820e7c553eb39ad07be84bcd676dec9f26f14f329f39001b780da"
E_HINT="2d3740d8ff7f9b3e48502b6cea1af4cf303693b2844590ca04e776f809fff01c"
PUBLIC_DER_SHA256="d17778f2441bdb695e0cc229cd54b23106064f7ebc4e9fff397bdb948bd91388"
def verify_public_key():
    der=subprocess.check_output(["openssl","pkey","-pubin","-in",str(ROOT/"owner-key-diagnostic-public.pem"),"-outform","DER"],stderr=subprocess.DEVNULL,timeout=20)
    if not hmac.compare_digest(hashlib.sha256(der).hexdigest(),PUBLIC_DER_SHA256):raise ValueError("PUBLIC_KEY_PIN_MISMATCH")
def authorize():
    # Reuse exact previously reviewed repo/owner/live locked issue gate,
    # but explicit distinct one-time command/date/workflow, never old route.
    prior.COMMAND=COMMAND;prior.DAY=dt.date(2027,1,2);prior.WORKFLOW=WORKFLOW
    prior.authorize()
def usable(value):
    # Existing successful one-off gates accept opaque trimmed key shape, not
    # only the legacy AIza prefix. No shape length/suffix is ever printed.
    return isinstance(value,str) and 20<=len(value)<=256 and re.fullmatch("[A-Za-z0-9_-]+",value) is not None
def classify(n,e):
    nvalid=usable(n);evalid=usable(e)
    relation=("SAME" if hmac.compare_digest(n,e) else "DISTINCT") if nvalid and evalid else "UNKNOWN"
    a=("N_OWNER_SCREENSHOT_MATCH" if hmac.compare_digest(hashlib.sha256(n[-4:].encode()).hexdigest(),N_HINT) else "N_MAPPING_UNKNOWN") if nvalid else "N_KEY_MISSING" if not n else "N_KEY_SHAPE_HELD"
    b=("E_REVIEWED_SCREENSHOT_CANDIDATE_MATCH" if hmac.compare_digest(hashlib.sha256(e[-4:].encode()).hexdigest(),E_HINT) else "E_MAPPING_UNKNOWN") if evalid else "E_KEY_MISSING" if not e else "E_KEY_SHAPE_HELD"
    return a,b,relation
def encrypted_receipt(key,account,mapping,event,env):
    # Full raw-key SHA only inside randomized RSA OAEP encrypted receipt.
    verify_public_key()
    if not usable(key):raise ValueError("KEY_UNAVAILABLE")
    payload={"schema":1,"account":account,"mapping":mapping,
       "key_sha256":hashlib.sha256(key.encode("ascii")).hexdigest(),"run_id":env["GITHUB_RUN_ID"],
       "comment_id":event["comment"]["id"],"head":env["GITHUB_SHA"]}
    raw=json.dumps(payload,sort_keys=True,separators=(",",":")).encode()
    if len(raw)>318:raise ValueError("RECEIPT_OVERSIZE")
    ciphertext=subprocess.check_output(["openssl","pkeyutl","-encrypt","-pubin","-inkey",str(ROOT/"owner-key-diagnostic-public.pem"),
         "-pkeyopt","rsa_padding_mode:oaep","-pkeyopt","rsa_oaep_md:sha256","-pkeyopt","rsa_mgf1_md:sha256"],
         input=raw,stderr=subprocess.DEVNULL,timeout=20)
    if len(ciphertext)!=384:raise ValueError("ENCRYPTION_INVALID")
    return base64.b64encode(ciphertext).decode("ascii")
def main():
    authorize();verify_public_key()
    if sys.argv[1:]==["--gate"]:
        with Path(os.environ["GITHUB_OUTPUT"]).open("a") as o:o.write("authorized=true\n")
        return
    if sys.argv[1:]!=["--encrypt"]:raise ValueError("MODE_INVALID")
    event=json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text())
    n=os.environ.get("GEMINI_API_KEY","");e=os.environ.get("EXAMS_GEMINI_API_KEY","")
    nm,em,relation=classify(n,e)
    print("NURSING_MAPPING="+nm,flush=True);print("EXAMS_MAPPING="+em,flush=True);print("KEY_RELATION="+relation,flush=True)
    if relation!="DISTINCT":raise ValueError("DISTINCT_KEYS_REQUIRED")
    # Return only reviewed mapping candidates. No fingerprint for unknown.
    if nm=="N_OWNER_SCREENSHOT_MATCH":print("NURSING_ENCRYPTED_RECEIPT="+encrypted_receipt(n,"nursing",nm,event,os.environ),flush=True)
    if em=="E_REVIEWED_SCREENSHOT_CANDIDATE_MATCH":print("EXAMS_ENCRYPTED_RECEIPT="+encrypted_receipt(e,"exams",em,event,os.environ),flush=True)
    if nm!="N_OWNER_SCREENSHOT_MATCH" or em!="E_REVIEWED_SCREENSHOT_CANDIDATE_MATCH":raise ValueError("MAPPING_NOT_CONFIRMED")
if __name__=="__main__":
    try:main()
    except Exception:raise SystemExit("Owner key diagnostic held safely.") from None
