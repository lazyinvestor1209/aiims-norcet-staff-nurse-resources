import tempfile,unittest,wave
from pathlib import Path
from unittest.mock import patch
from social_pipeline.actual_asr import *

def words(*texts):return [{"text":x,"start":i*.5,"end":i*.5+.4,"probability":.98} for i,x in enumerate(texts)]
class AlignmentTests(unittest.TestCase):
 def test_exact_mixed_sections(self):
  secs=("GNM किया है?","118 posts हैं।")
  w=words("GNM","किया","है","११८","posts","हैं")
  r=align_measured_words(" ".join(secs),secs,w,4)
  self.assertEqual(r["sections"],[{"text":secs[0],"start":0,"end":1.4},{"text":secs[1],"start":1.5,"end":2.9}])
  self.assertEqual(r["words"],w);self.assertTrue(r["alignment_passed"])
  self.assertFalse(r["human_listening_reviewed"]);self.assertFalse(r["publication_allowed"])
  self.assertNotIn("actual_asr_executed",r)
 def test_no_skips_wrong_numbers_or_reordering(self):
  script="118 posts हैं"
  for w in (words("119","posts","हैं"),words("118","हैं"),words("posts","118","हैं"),words("118","new","posts","हैं")):
   with self.assertRaisesRegex(Held,"ASR_TRANSCRIPT"):align_measured_words(script,None,w,4)
 def test_explicit_exact_reviewed_numeric_alias(self):
  script="एक सौ अठारह posts"
  a=(("एक सौ अठारह","118"),);h=digest(canonical(list(a)))
  r=align_measured_words(script,None,words("118","posts"),2,aliases=a,expected_aliases_sha256=h)
  self.assertEqual(r["phrases"][0]["text"],script)
  with self.assertRaises(Held):align_measured_words(script,None,words("118","posts"),2,aliases=a)
  with self.assertRaises(Held):align_measured_words(script,None,words("119","posts"),2,aliases=a,expected_aliases_sha256=h)
 def test_numeric_punctuation_and_mixed_unicode(self):
  self.assertEqual(tokens("₹1,12,400, हिंदी ३५०"),("₹112400","हिंदी","350"))
 def test_numeric_semantics_fail_closed(self):
  for expected,actual in (("92%","92"),("−5","5"),("+5","5"),("1.2","1 2"),("1.2","12"),("1/2","1 2"),("3:2","3 2"),("₹350","350"),("1,2","12"),("1–5","1 5"),(".5","5"),("<5",">5"),("5×2","5 2"),("5=2","5 2"),("5·2","5 2")):
   self.assertNotEqual(tokens(expected),tokens(actual))
   with self.assertRaisesRegex(Held,"ASR_TRANSCRIPT"):align_measured_words(expected,None,words(actual),2)
  for expr in ("m²","½","5⊕2"):
   with self.assertRaisesRegex(Held,"UNSUPPORTED"):tokens(expr)
  self.assertEqual(tokens("−5"),tokens("-5"))
  self.assertEqual(tokens("1,12,400"),tokens("112400"))
  self.assertEqual(tokens("1,234,500"),tokens("1234500"))
  self.assertEqual(tokens("118."),tokens("118"))
  a=(("92%","92 प्रतिशत"),);r=align_measured_words("92%",None,words("92","प्रतिशत"),2,aliases=a,expected_aliases_sha256=digest(canonical(list(a))))
  self.assertEqual(r["phrases"][0]["text"],"92%")
 def test_no_fake_interval_or_ambiguous_section(self):
  for bad in ({"start":-1},{"end":100},{"probability":float("nan")},{"probability":.01},{"start":.7,"end":.6}):
   w=words("hello");w[0].update(bad)
   with self.assertRaises(Held):align_measured_words("hello",None,w,2)
  with self.assertRaises(Held):align_measured_words("hello",("hi",),words("hello"),2)
 def test_combined_asr_word_kept_actual_interval(self):
  w=[{"text":"hello there","start":0.1,"end":0.8,"probability":.95}]
  r=align_measured_words("hello there",None,w,1.1)
  self.assertEqual(r["phrases"],[{"text":"hello there","start":.1,"end":.8}])
 def test_exact_observed_model_lock_pin(self):
  with patch("social_pipeline.actual_asr.verified_version",return_value="1.2.1"):
   with self.assertRaisesRegex(Held,"REVIEWED_MODEL_LOCK_SHA_REQUIRED"):preflight_model("/not-used","a"*64)
 def test_source_file_pin_rejects_before_model(self):
  with tempfile.TemporaryDirectory() as td:
   p=Path(td)/"x.wav"
   with wave.open(str(p),"wb") as f:
    f.setnchannels(1);f.setsampwidth(2);f.setframerate(16000);f.writeframes(b"\x00\x00"*1600)
   with patch("social_pipeline.actual_asr.preflight_model") as m:
    with self.assertRaisesRegex(Held,"AUDIO_HASH_MISMATCH"):
     align_audio(p,"a"*64,"hello",digest(b"hello"),Path(td)/"model",expected_model_lock_sha256="b"*64)
    m.assert_not_called()
if __name__=="__main__":unittest.main()
