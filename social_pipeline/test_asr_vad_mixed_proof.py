import unittest
from types import SimpleNamespace
from social_pipeline.actual_asr import Held,align_measured_words
from social_pipeline.asr_vad_mixed_proof import validate_chunks,source_languages,offsets,RATE

class VADProofTests(unittest.TestCase):
 def test_actual_chunk_and_boundary_guard(self):
  chunks=validate_chunks([{"start":0,"end":16000},{"start":24000,"end":40000}],41000)
  self.assertEqual(source_languages(chunks,17000,23000),["en","hi"])
  self.assertEqual(source_languages([(10000,25000)],17000,23000),[None])
  for bad in ([{"start":0,"end":16000},{"start":15999,"end":32000}],
   [{"start":True,"end":1000}],[{"start":0,"end":41001}],[{"start":200,"end":100}],[{"start":0,"end":100}]):
   with self.assertRaises(Held):validate_chunks(bad,41000)
 def test_observed_word_absolute_offsets_no_interpolation(self):
  w=SimpleNamespace(word="पाँच",start=.25,end=.7,probability=.93)
  result=offsets([w],16000,32000)
  self.assertEqual(result,[{"text":"पाँच","start":1.25,"end":1.7,"probability":.93}])
  for w in (SimpleNamespace(word="पाँच",start=-.1,end=.2,probability=.8),
            SimpleNamespace(word="पाँच",start=.4,end=1.2,probability=.8),
            SimpleNamespace(word="पाँच",start=.1,end=.3,probability=float("nan"))):
   with self.assertRaises(Held):offsets([w],16000,32000)
 def test_zero_duration_word_is_not_repaired(self):
  w=SimpleNamespace(word="नहीं",start=.2,end=.2,probability=.9)
  raw=offsets([w],16000,32000)
  with self.assertRaises(Held):align_measured_words("नहीं",None,raw,2.5)
if __name__=="__main__":unittest.main()
