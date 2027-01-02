import base64,datetime as dt,io,json,os,sys,unittest,urllib.error,wave
from pathlib import Path
from unittest.mock import Mock,patch
sys.path.insert(0,str(Path(__file__).resolve().parent))
import review as r
class VoiceTests(unittest.TestCase):
 def setUp(self):
  self.m=r.load_manifest()
 def test_exact_payloads_and_routes(self):
  self.assertEqual(sum(len(x) for x in r.ROUTES.values()),4)
  for ident,row in self.m["scripts"].items():
   p=json.loads(r.payload_for(ident,row));self.assertEqual(p["model"],"gemini-3.8-flash-lite-tts")
   self.assertEqual(p["generation_config"],{"speech_config":[{"voice":"Kore"}]})
   self.assertEqual(p["input"][0]["content"][0]["text"]," ".join(row["sections"]))
   self.assertEqual(r.digest(" ".join(row["sections"])),row["transcript_sha256"])
 def test_key_hint_and_no_rotation(self):
  with patch.object(r,"HISTORY") as hist:
   hist.read_bytes.return_value=json.dumps({"exams":{"free_tier":True,"owner_one_attempt_unknown_quota":True,"mapping_hint_sha256":r.digest("abcd"),"project_sha256":"fixture"}}).encode()
   self.assertEqual(r.bind("exams","fake-key-never-use-1234abcd")[1],"fixture")
   with self.assertRaisesRegex(r.Hold,"MISMATCH"):r.bind("exams","fake-key-never-use-1234zzzz")
 def test_owner_exact_event(self):
  head="a"*40;now=dt.datetime(2027,1,2,16,30,tzinfo=dt.timezone.utc)
  env={"GITHUB_REPOSITORY":r.REPO,"GITHUB_REPOSITORY_ID":str(r.REPO_ID),"GITHUB_REPOSITORY_OWNER_ID":str(r.OWNER),"GITHUB_REF":"refs/heads/main","GITHUB_EVENT_NAME":"issue_comment","GITHUB_WORKFLOW_REF":r.FLOW,"GITHUB_ACTOR_ID":str(r.OWNER),"GITHUB_RUN_ATTEMPT":"1","GITHUB_RUN_ID":"1","GITHUB_SHA":head}
  c={"id":1,"user":{"id":r.OWNER},"author_association":"OWNER","body":r.COMMAND+" "+head,"issue_url":f"https://api.github.com/repos/{r.REPO}/issues/{r.ISSUE}","created_at":"2027-01-02T16:29:00Z","updated_at":"2027-01-02T16:29:00Z"}
  e={"action":"created","comment":c,"repository":{"id":r.REPO_ID,"owner":{"id":r.OWNER},"full_name":r.REPO},"sender":{"id":r.OWNER},"issue":{"number":r.ISSUE,"id":r.ISSUE_ID,"locked":True,"state":"open","user":{"id":r.OWNER}}}
  self.assertEqual(r.authorize(env,e,now,"nursing")["head"],head)
  with self.assertRaises(r.Hold):r.authorize({**env,"GITHUB_RUN_ATTEMPT":"2"},e,now,"nursing")
  with self.assertRaises(r.Hold):r.authorize(env,{**e,"comment":{**c,"body":c["body"]+" changed"}},now,"youtube")
 def test_quota_one_attempt_no_retry(self):
  op=Mock();op.open.side_effect=urllib.error.HTTPError(r.ENDPOINT,429,"test",{},None)
  with self.assertRaisesRegex(r.Hold,"QUOTA"):r.request_once("fake-fixture-only-key",b"{}","test words",op)
  self.assertEqual(op.open.call_count,1)
 def test_synthetic_wav_and_unique_reservation(self):
  b=io.BytesIO()
  with wave.open(b,"wb") as w:
   w.setnchannels(1);w.setsampwidth(2);w.setframerate(16000);w.writeframes(b"\x00\x08"*8000+b"\x00\xf8"*8000)
  raw=json.dumps({"steps":[{"type":"model_output","content":[{"type":"audio","data":base64.b64encode(b.getvalue()).decode()}]}]}).encode()
  data,qa=r.wav_result(raw,"test words");self.assertEqual(qa["seconds"],1)
  self.assertEqual(qa["audio_sha256"],r.digest(data))
  refs=[r.reservation_ref(row) for row in self.m["scripts"].values()]
  self.assertEqual(len(set(refs)),4)
 def test_hold_before_provider_on_existing_reservation(self):
  row=self.m["scripts"]["nursing-concept"];a={"head":"a"*40}
  with patch.object(r,"git",return_value="existing") as g:
   with self.assertRaisesRegex(r.Hold,"EXISTING"):r.reserve("nursing-concept",row,a,"p","proof","sha",lambda:a)
   self.assertEqual(g.call_count,1)
if __name__=="__main__":unittest.main()
