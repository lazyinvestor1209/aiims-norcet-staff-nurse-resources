"""Offline fixtures only. No real speech, provider, publication or actual ASR claim."""
import datetime as dt
import tempfile
from pathlib import Path
from hashlib import sha256
from unittest.mock import patch
import unittest
from . import nursing_runtime as n
from social_previews.nursing_crpf_20270102 import candidate as c

NOW=dt.datetime(2027,1,2,3,50,tzinfo=dt.timezone.utc)
def listing_fixture():
 links="".join('<a href="'+u+'">document</a>' for u,_ in c.PDF.values())
 return ("<h3>1 ) Recruitment of Paramedical Staff-2027</h3>"+links+"<h3>2 ) Other</h3>").encode()
class RuntimeTests(unittest.TestCase):
 def test_fresh_source_enumeration_synthetic(self):
  visited=[]
  def fetch(url):
   visited.append(url);return listing_fixture() if url==c.LISTING_URL else b"<html><a href='/notice'>Nursing Officer notice</a></html>"
  # TEST ONLY: no downloaded official bytes falsely labelled real source. Exact
  # candidate module separately verifies source pin and unknown amendment guard.
  with patch.object(c,"verify_current_sources",return_value={k:v[1] for k,v in c.PDF.items()}):
   r=n.research(NOW,[],fetch_listing=fetch,fetch_pdf=lambda _:b"TEST")
  self.assertEqual(set(visited),set(n.OFFICIAL_LISTINGS.values()))
  self.assertEqual(r.crpf_candidate["identity"],c.IDENTITY);self.assertTrue(r.unresolved)
  with self.assertRaises(n.Held):n.source_for_shared(r,research_artifact=None,broader_review=None)
 def test_unknown_amendment_fails_fixture(self):
  raw=listing_fixture().replace(b"<h3>2",b'<a href="/Upload/Recruitment/unknown.pdf">amendment</a><h3>2')
  with patch.object(c,"verify_current_sources",side_effect=AssertionError("must not fetch after listing changed")):
   r=n.research(NOW,[],fetch_listing=lambda url:raw if url==c.LISTING_URL else b"<html></html>",fetch_pdf=lambda _:b"TEST")
  self.assertIsNone(r.crpf_candidate);self.assertIn("crpf:CRPF_LISTING_CHANGED_REVIEW_REQUIRED",r.unresolved)
 def test_no_provider_without_activation(self):
  with self.assertRaisesRegex(n.Held,"VOICE_ADAPTER_HELD"):n.generate_voice(None,None,"",NOW,durable_reserve=lambda *_:True)
 def test_voice_admission_rejects_quota_and_wrong_project_mapping(self):
  key="x"*27+"TEST";m=c.manifest();import json;facts=tuple(k+"="+json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(",",":")) for k,v in sorted(m["facts"].items()));script=n.LocalScript(c.IDENTITY,n.canonical(list(facts)),n.filehash(c.ROOT/"manifest.json"),m["transcript"],m["transcript_sha256"],m["scene_plan_sha256"])
  good=n.VoiceAdmission("nursing","e"*64,sha256(key.encode()).hexdigest(),True,1,NOW.astimezone(n.PT).date().isoformat(),NOW,"f"*64,"nursing:test","1"*64,script.transcript_sha256,script.template_sha256,script.source_sha256)
  self.assertTrue(n.validate_voice_admission(good,key,NOW,script))
  from dataclasses import replace
  for bad in (replace(good,remaining=0),replace(good,free_tier=False),replace(good,provider_day="2027-01-02"),replace(good,account="exams")):
   with self.assertRaises(n.Held):n.validate_voice_admission(bad,key,NOW,script)
  with self.assertRaises(n.Held):n.validate_voice_admission(good,key+"bad",NOW,script)
  with self.assertRaises(n.Held):n.validate_voice_admission(good,"y"*27+"TEST",NOW,script)
 def test_normalize_synthetic_wav_hash_bridge(self):
  # Pure laboratory tone used only to test real WAV decode/resample and hash binding.
  import io,wave,numpy as np
  f=io.BytesIO();rate=24000
  t=np.arange(rate*55)/rate
  pcm=np.round(.04*np.sin(2*np.pi*220*t)*32767).astype("<i2").tobytes()
  with wave.open(f,"wb") as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(rate);w.writeframes(pcm)
  raw=f.getvalue();digest=sha256(raw).hexdigest()
  with tempfile.TemporaryDirectory() as td:
   bridge=n.normalize_voice(raw,digest,Path(td));v=n.read_voice(bridge)
   self.assertEqual(bridge.raw_audio_sha256,digest);self.assertEqual(bridge.sample_count,48000*55);self.assertEqual(len(v),bridge.sample_count)
   self.assertEqual(bridge.wav_sha256,n.filehash(bridge.normalized_wav))
   with self.assertRaises(n.Held):n.normalize_voice(raw,"a"*64,Path(td))
   bridge.normalized_wav.write_bytes(b"not the reviewed WAV")
   with self.assertRaises(n.Held):n.read_voice(bridge)
 def test_fake_asr_never_claims_actual(self):
  a=n.ASR((("test",0.,1.),),(),"a"*64,"b"*64,"c"*64,"d"*64,False)
  with self.assertRaisesRegex(n.Held,"ACTUAL_ASR_REVIEW_REQUIRED"):n.measured_timing(a,None,None,audio_review_artifact=None,audio_review_sha256=None)
 def test_native_offline_end_to_end(self):
  m=c.manifest();script=n.LocalScript(c.IDENTITY,"a"*64,n.filehash(c.ROOT/"manifest.json"),m["transcript"],m["transcript_sha256"],m["scene_plan_sha256"])
  proof,frame=n.visual_preflight(script,width=360)
  self.assertTrue(proof["preflight_only"]);self.assertFalse(proof["actual_visual_reviewed"])
  with tempfile.TemporaryDirectory() as d:
   receipt=n.synthetic_render_fixture(frame,Path(d)/"synthetic")
   self.assertTrue(receipt["synthetic_fixture"]);self.assertTrue(receipt["full_decode"]);self.assertFalse(receipt["publication_admitted"]);self.assertFalse(receipt["actual_audio_reviewed"])
   self.assertEqual(receipt["native_frames"],60);self.assertEqual(receipt["native_dimensions"],[360,640])
 def test_shared_typed_source_and_script_when_composed(self):
  from social_pipeline.stage_machine import check_source
  with patch.object(c,"verify_current_sources",return_value={k:v[1] for k,v in c.PDF.items()}):
   r=n.research(NOW,[],fetch_listing=lambda url:listing_fixture() if url==c.LISTING_URL else b"<html></html>",fetch_pdf=lambda _:b"TEST")
  # Explicit isolated synthetic typed-bridge test. Do not create a fictitious
  # independent review artefact or advance any shared Store production stage.
  from dataclasses import replace
  fixture=replace(r,unresolved=())
  fixture=replace(fixture,receipt_sha256=n.canonical(n.research_payload(fixture)))
  with tempfile.TemporaryDirectory() as td:
   research_path=n.persist_research(fixture,Path(td))
   src=n.source_for_shared(fixture,research_artifact=research_path,broader_review=None)
   check_source(src,"nursing",NOW)
   draft=n.write_script(src);self.assertEqual(draft.mode,"local_source_pinned_template")
   self.assertEqual(draft.transcript_sha256,c.TRANSCRIPT_SHA)

if __name__=="__main__":unittest.main()
