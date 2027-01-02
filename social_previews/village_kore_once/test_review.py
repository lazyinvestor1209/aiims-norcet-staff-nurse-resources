import base64,datetime as dt,io,json,math,subprocess,tarfile,tempfile,unittest,wave,array
from pathlib import Path
from hashlib import sha256
from unittest.mock import Mock,MagicMock
import review as r

def tone():
 b=io.BytesIO()
 with wave.open(b,"wb") as w:
  w.setnchannels(1);w.setsampwidth(2);w.setframerate(16000)
  w.writeframes(array.array("h",(int(1400*math.sin(2*math.pi*220*t/16000)) for t in range(16000*40))).tobytes())
 return b.getvalue()

class TestVillageReview(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.wav=tone()
 def test_hold_and_script(self):
  self.assertEqual(len(r.exact_script().split()),114)
  self.assertEqual(r.sha(r.TRANSCRIPT.encode()),r.TRANSCRIPT_SHA256)
  with self.assertRaisesRegex(r.Held,"VILLAGE_RELEASE_HELD"):r.auth(None,{}, {},enabled=False)
 def test_exact_owner_head_day_proof(self):
  now=dt.datetime(2027,1,2,0,0,tzinfo=dt.timezone.utc);head="a"*40;key="synthetic-test-key-not-real-Z001"
  e={"GITHUB_REPOSITORY":r.REPO,"GITHUB_REPOSITORY_ID":r.REPO_ID,"GITHUB_REF":"refs/heads/main","GITHUB_WORKFLOW_REF":r.WORKFLOW,"GITHUB_EVENT_NAME":"issue_comment","GITHUB_RUN_ATTEMPT":"1","GITHUB_ACTOR_ID":r.OWNER_ID,"GITHUB_RUN_ID":"123","GITHUB_SHA":head}
  date=now.isoformat()
  p={"action":"created","sender":{"id":int(r.OWNER_ID)},"issue":{"number":1143,"id":7440758727,"locked":True,"state":"open","user":{"id":int(r.OWNER_ID)}},"comment":{"id":1234,"issue_url":r.ISSUE_URL,"author_association":"OWNER","body":f"village-ghanti-60s-kore-review {head} dedicated-youtube-free-no-billing-one-call","user":{"id":int(r.OWNER_ID)},"created_at":date,"updated_at":date}}
  f=dict(r.FREE_PROOF);v=dict(r.VISUAL_PROOF);c=b"-----BEGIN CERTIFICATE----- fixture"
  kw={"enabled":True,"free":f,"visual":v,"cert_pin":r.sha(c),"cert_bytes":c,"key":key}
  self.assertEqual(r.auth(now,e,p,**kw)["head"],head)
  with self.assertRaises(r.Held):r.auth(now+dt.timedelta(minutes=31),e,p,**kw)
  e["GITHUB_RUN_ATTEMPT"]="2"
  with self.assertRaises(r.Held):r.auth(now,e,p,**kw)
  e["GITHUB_RUN_ATTEMPT"]="1";p["issue"]["locked"]=False
  with self.assertRaises(r.Held):r.auth(now,e,p,**kw)
  p["issue"]["locked"]=True;p["comment"]["body"]="wrong"
  with self.assertRaises(r.Held):r.auth(now,e,p,**kw)
  p["comment"]["body"]=f"village-ghanti-60s-kore-review {head} dedicated-youtube-free-no-billing-one-call";f["owner_attestation"]="wrong"
  with self.assertRaises(r.Held):r.auth(now,e,p,**kw)
  f.update(r.FREE_PROOF);v["video_sha256"]="b"*64
  with self.assertRaises(r.Held):r.auth(now,e,p,**kw)
  v.update(r.VISUAL_PROOF);p["comment"]["user"]["id"]=1
  with self.assertRaises(r.Held):r.auth(now,e,p,**kw)
 def test_live_comment_readback(self):
  date="2027-01-02T00:00:00Z"
  c={"id":1234,"issue_url":r.ISSUE_URL,"author_association":"OWNER","body":"exact body","created_at":date,"updated_at":date,"user":{"id":int(r.OWNER_ID)}}
  i={"id":7440758727,"number":1143,"locked":True,"state":"open","user":{"id":int(r.OWNER_ID)},"url":r.ISSUE_URL}
  op=MagicMock()
  def call(req,timeout):
   obj=i if req.full_url==r.ISSUE_URL else c
   resp=MagicMock();resp.__enter__.return_value.read.return_value=json.dumps(obj).encode();return resp
  op.open.side_effect=call
  self.assertTrue(r.verify_live_comment({"comment":dict(c)},"synthetic-token",op))
  self.assertEqual(op.open.call_count,2)
  i["locked"]=False
  with self.assertRaisesRegex(r.Held,"VILLAGE_LIVE_OWNER_COMMENT_CHANGED"):r.verify_live_comment({"comment":dict(c)},"synthetic-token",op)
  i["locked"]=True;pending=dict(c);c["updated_at"]="2027-01-02T00:01:00Z"
  with self.assertRaisesRegex(r.Held,"VILLAGE_LIVE_OWNER_COMMENT_CHANGED"):r.verify_live_comment({"comment":pending},"synthetic-token",op)
  c["updated_at"]=date;c["author_association"]="MEMBER"
  with self.assertRaisesRegex(r.Held,"VILLAGE_LIVE_OWNER_COMMENT_CHANGED"):r.verify_live_comment({"comment":pending},"synthetic-token",op)
  op.open.side_effect=OSError("private error")
  with self.assertRaisesRegex(r.Held,"VILLAGE_LIVE_ISSUE_READ_REQUIRED"):r.verify_live_comment({"comment":pending},"synthetic-token",op)
 def test_one_request_and_reservation(self):
  j={"status":"completed","steps":[{"type":"model_output","content":[{"type":"audio","data":base64.b64encode(self.wav).decode()}]}]}
  op=MagicMock();op.open.return_value.__enter__.return_value.read.return_value=json.dumps(j).encode()
  reserve=Mock(return_value=True);client=r.OneCall()
  self.assertEqual(client.generate("synthetic-not-real",reserve,op),self.wav)
  reserve.assert_called_once();op.open.assert_called_once()
  body=json.loads(op.open.call_args.args[0].data)
  self.assertEqual(body["model"],r.MODEL);self.assertEqual(body["generation_config"]["speech_config"][0]["voice"],"Kore")
  self.assertEqual(body["input"][0]["content"][0]["text"],r.TRANSCRIPT)
  with self.assertRaises(r.Held):client.generate("synthetic-not-real",reserve,op)
  op.open.assert_called_once()
  bad=Mock();bad.open.side_effect=OSError("private raw detail")
  client=r.OneCall()
  with self.assertRaisesRegex(r.Held,"VILLAGE_PROVIDER_CONNECTION_HELD"):client.generate("synthetic-not-real",lambda:True,bad)
  with self.assertRaises(r.Held):client.generate("synthetic-not-real",lambda:True,bad)
  bad.open.assert_called_once()
  never=Mock()
  with self.assertRaises(r.Held):r.OneCall().generate("synthetic-not-real",lambda:False,never)
  never.open.assert_not_called()
 def test_actual_openssl_roundtrip_synthetic_only(self):
  with tempfile.TemporaryDirectory() as td:
   d=Path(td);k=d/"key.pem";c=d/"cert.pem"
   subprocess.run(["openssl","req","-x509","-newkey","rsa:2048","-nodes","-keyout",str(k),"-out",str(c),"-subj","/CN=ephemeral-offline-test","-days","1"],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
   r.preflight_encryption(c);receipt=r.inspect_wav(self.wav)
   self.assertEqual(receipt["seconds"],40)
   self.assertTrue(180<=receipt["estimated_median_voiced_pitch_hz"]<=260)
   r.encrypt(self.wav,receipt,c,d/"out")
   self.assertEqual(set(p.name for p in (d/"out").iterdir()),{"review.cms","ciphertext.sha256"})
   raw=subprocess.check_output(["openssl","cms","-decrypt","-binary","-inform","DER","-in",str(d/"out/review.cms"),"-recip",str(c),"-inkey",str(k)],stderr=subprocess.DEVNULL)
   with tarfile.open(fileobj=io.BytesIO(raw),mode="r") as t:
    self.assertEqual(t.extractfile("narration.wav").read(),self.wav)
    self.assertEqual(json.loads(t.extractfile("receipt.json").read())["seconds"],40)
   # A changed ciphertext must fail authentication.
   altered=bytearray((d/"out/review.cms").read_bytes());altered[-24]^=1
   bad=subprocess.run(["openssl","cms","-decrypt","-binary","-inform","DER","-recip",str(c),"-inkey",str(k)],input=altered,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
   self.assertNotEqual(bad.returncode,0)

if __name__=="__main__":unittest.main()
