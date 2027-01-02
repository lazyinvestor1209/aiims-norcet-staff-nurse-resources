import unittest
from social_pipeline.actual_asr import align_measured_words,Held,digest,canonical
from social_pipeline.asr_mixed_fixture import SCRIPT,SECTIONS,ALIASES,ALIAS_SHA

def words(texts):
 return [{"text":x,"start":i*.5,"end":i*.5+.4,"probability":.94} for i,x in enumerate(texts)]
class MixedGate(unittest.TestCase):
 def test_actual_shape_fixture_with_reviewed_acronym_and_numbers(self):
  w=words(("S","S","C","What","is","2","plus","3","इसका","जवाब","5","है","6","नहीं"))
  r=align_measured_words(SCRIPT,SECTIONS,w,8,aliases=ALIASES,expected_aliases_sha256=ALIAS_SHA)
  self.assertTrue(r["alignment_passed"])
  self.assertEqual([s["text"] for s in r["sections"]],list(SECTIONS))
  self.assertFalse(r["publication_allowed"]);self.assertNotIn("actual_asr_executed",r)
 def test_wrong_number_acronym_or_omitted_negation_hold(self):
  good=["SSC","What","is","2","plus","3","इसका","जवाब","5","है","6","नहीं"]
  for at,new in ((0,"RRB"),(3,"4"),(8,"6"),(11,None)):
   changed=good.copy()
   if new is None:changed.pop(at)
   else:changed[at]=new
   with self.assertRaises(Held):
    align_measured_words(SCRIPT,SECTIONS,words(changed),8,aliases=ALIASES,expected_aliases_sha256=ALIAS_SHA)
 def test_standalone_numeric_operator_cannot_disappear(self):
  for expected,observed in (("5",["-","5"]),("5",[".","5"]),("5 2",["5","/","2"]),("5 2",["5",".","2"]),("5 2",["5","-","2"])):
   with self.assertRaises(Held):align_measured_words(expected,None,words(observed),3)
if __name__=="__main__":unittest.main()
