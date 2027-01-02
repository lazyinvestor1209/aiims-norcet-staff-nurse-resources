import unittest
from unittest.mock import patch
from social_pipeline.actual_asr import Held,align_audio_graded,digest,canonical
from social_pipeline.graded_asr import grade_measured

def words(seq,low=None):
 return [{"text":x,"start":i*.4,"end":i*.4+.3,"probability":.35 if i==low else .96} for i,x in enumerate(seq)]
def measured(seq,low=None,**kw):
 return dict({"actual_asr_executed":True,"words":words(seq,low),"duration_seconds":12,
              "pcm_peak":.3,"pcm_rms":.03,"vad_speech_seconds":8},**kw)
class GradedTests(unittest.TestCase):
 def test_full_exact_with_confidence_filtered(self):
  s="SSC question starts now"
  r=grade_measured(s,None,measured(s.split()))
  self.assertTrue(r["alignment_passed"]);self.assertTrue(r["speech_presence_verified"])
  self.assertFalse(r["critical_fact_mismatch"]);self.assertEqual(r["verified_phrases"][0]["text"],s)
  self.assertEqual(r["sections"][0]["text"],s);self.assertFalse(r["publication_allowed"])
  r=grade_measured(s,None,measured(s.split(),low=1))
  self.assertTrue(r["alignment_passed"]);self.assertEqual(r["verified_phrases"],[])
  self.assertEqual(r["warning_reason"],"ASR_NO_VERIFIED_CAPTIONS")
 def test_mixed_failure_is_warning_not_fabricated_caption(self):
  sections=("SSC question starts now","इसका जवाब पाँच है छह नहीं")
  r=grade_measured(" ".join(sections),sections,measured("SSC question starts now It's not your mom punch hey".split()))
  self.assertFalse(r["alignment_passed"]);self.assertFalse(r["critical_fact_mismatch"])
  self.assertEqual(r["warning_reason"],"ASR_PARTIAL_EXACT_PHRASES")
  self.assertEqual(r["verified_phrases"],[{"text":sections[0],"start":0.0,"end":1.5000000000000002}])
  self.assertEqual(r["sections"],[]);self.assertTrue(r["human_listening_review_required"])
 def test_high_confidence_number_and_negation_are_held(self):
  for script,heard in [
   ("The score is five marks today","The score is six marks today"),
   ("This is not final joining","This is final joining"),
   ("The score is ninety two percent","The score is ninety three percent"),
   ("The score is 92% today","The score is 92 today"),
   ("The answer is five","The answer is six")]:
   r=grade_measured(script,None,measured(heard.split()))
   # ninety two→ninety three differs on exact numeric token two/three.
   self.assertTrue(r["critical_fact_mismatch"],(script,r))
   self.assertEqual(r["warning_reason"],"ASR_CRITICAL_FACT_MISMATCH")
   self.assertEqual(r["verified_phrases"],[]);self.assertFalse(r["publication_allowed"])
 def test_low_confidence_material_uncertainty_is_warning(self):
  s="The score is five marks today"
  r=grade_measured(s,None,measured("The score is six marks today".split(),low=3))
  self.assertFalse(r["critical_fact_mismatch"]);self.assertFalse(r["alignment_passed"])
  self.assertEqual(r["warning_reason"],"ASR_NO_VERIFIED_CAPTIONS")
  self.assertEqual(r["verified_phrases"],[])
 def test_empty_asr_with_actual_speech_is_warning(self):
  r=grade_measured("hello there",None,measured([]))
  self.assertTrue(r["speech_presence_verified"]);self.assertFalse(r["word_timestamps_measured"])
  self.assertEqual(r["observed_word_count"],0);self.assertEqual(r["warning_reason"],"ASR_NO_VERIFIED_CAPTIONS")
 def test_missing_audible_speech_is_hard_hold(self):
  for bad in ({"pcm_peak":0},{"pcm_rms":0},{"vad_speech_seconds":0},{"vad_speech_seconds":1},{"actual_asr_executed":False}):
   with self.assertRaises(Held):grade_measured("hello there",None,measured(["hello","there"],**bad))
 def test_high_confidence_exact_reviewed_alias_not_contradiction(self):
  s="The answer is पाँच today"
  a=(("पाँच","5"),);r=grade_measured(s,None,measured("The answer is 5 today".split()),aliases=a,expected_aliases_sha256=digest(canonical(list(a))))
  self.assertTrue(r["alignment_passed"]);self.assertFalse(r["critical_fact_mismatch"])
 def test_bad_words_never_generate_invented_captions(self):
  m=measured(["hello","there","reader"]);m["words"][1]["end"]=m["words"][1]["start"]
  r=grade_measured("hello there reader",None,m)
  self.assertFalse(r["alignment_passed"]);self.assertEqual(r["verified_phrases"],[])
 def test_detached_numeric_operators_omit_all_captions_not_render(self):
  for script,heard in [
   ("The score is 5 marks today","The score is - 5 marks today"),
   ("The score is 5 marks today","The score is . 5 marks today"),
   ("The score is 5 2 marks today","The score is 5 / 2 marks today")]:
   m=measured(heard.split())
   r=grade_measured(script,None,m)
   self.assertTrue(r["speech_presence_verified"]);self.assertFalse(r["critical_fact_mismatch"])
   self.assertEqual(r["verified_phrases"],[]);self.assertEqual(r["warning_reason"],"ASR_NO_VERIFIED_CAPTIONS")
   self.assertEqual(r["caption_suppression_reason"],"ASR_AMBIGUOUS_STANDALONE_NUMERIC_OPERATOR")
   # Strict failure may precede the detached operator: still no partial captions.
   m["words"][0]["end"]=m["words"][0]["start"]
   r=grade_measured(script,None,m)
   self.assertEqual(r["verified_phrases"],[]);self.assertEqual(r["caption_suppression_reason"],"ASR_AMBIGUOUS_STANDALONE_NUMERIC_OPERATOR")
 def test_provider_receipt_pin_before_asr(self):
  with patch("social_pipeline.actual_asr.measure_actual_audio") as m:
   with self.assertRaisesRegex(Held,"PROVIDER_TRANSCRIPT"):
    align_audio_graded("unused","a"*64,"hello",digest(b"hello"),"unused",
     expected_model_lock_sha256="b"*64,provider_receipt_sha256="c"*64,provider_transcript_sha256="d"*64)
   m.assert_not_called()
if __name__=="__main__":unittest.main()
