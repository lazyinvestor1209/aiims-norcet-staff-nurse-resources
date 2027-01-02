import unittest
import numpy as np
from social_motion.scene_cue_mix import mix_scene_cues,synth,CUE,RATE,rms,peak

class TestSceneCue(unittest.TestCase):
 def synthetic_voice(self,seconds=5):
  t=np.arange(round(seconds*RATE))/RATE
  # Technical test carrier, not a person's voice or generated speech.
  return .18*np.sin(2*np.pi*170*t)*(.75+.25*np.sin(2*np.pi*2.4*t))
 def test_every_original_cue_deterministic_and_bounded(self):
  for kind,(duration,*_) in CUE.items():
   a=synth(kind,7);b=synth(kind,7)
   self.assertEqual(len(a),round(duration*RATE));self.assertTrue(np.array_equal(a,b))
   self.assertAlmostEqual(rms(a),1.0,places=6);self.assertEqual(a[0],0);self.assertEqual(a[-1],0)
 def test_mixed_levels_and_preserved_narration_outside_cues(self):
  v=self.synthetic_voice()
  cues=[{"kind":"clap","at":.4,"purpose":"answer_reveal"},{"kind":"swish","at":1.2,"purpose":"scene_transition"},
        {"kind":"pop","at":2.0,"purpose":"item_reveal"},{"kind":"list_click","at":2.7,"purpose":"list_item"},
        {"kind":"tick","at":3.1,"purpose":"timer_start"},{"kind":"reveal_chime","at":3.7,"purpose":"key_point"},
        {"kind":"tap","at":4.4,"purpose":"object_interaction"}]
  y,r=mix_scene_cues(v,cues)
  self.assertEqual(len(y),len(v));self.assertLessEqual(peak(y),.92)
  self.assertTrue(np.allclose(y[:round(.4*RATE)],v[:round(.4*RATE)],atol=1e-7))
  self.assertTrue(all(-25<x["cue_relative_to_voice_db"]<0 for x in r["cues"]))
  self.assertFalse(r["publication_allowed"]);self.assertFalse(r["actual_listening_reviewed"])
  self.assertEqual(r["warnings"],[])
  z,q=mix_scene_cues(v,cues);self.assertTrue(np.array_equal(y,z));self.assertEqual(r,q)
 def test_peak_headroom_and_no_time_change(self):
  v=.99*np.sin(2*np.pi*130*np.arange(RATE*2)/RATE)
  y,r=mix_scene_cues(v,[{"kind":"clap","at":.1,"purpose":"contrast_reveal"}])
  self.assertLessEqual(peak(y),.9200001);self.assertEqual(len(y),len(v))
  self.assertLess(r["voice_gain_db"],0)
 def test_bad_events_rejected_and_ambient_explicit(self):
  v=self.synthetic_voice()
  for cues in ([{"kind":"tick","at":.2,"purpose":"answer_reveal"}],
               [{"kind":"pop","at":4.98,"purpose":"hook"}],
               [{"kind":"clap","at":.5,"purpose":"answer_reveal"},{"kind":"pop","at":.55,"purpose":"hook"}],
               [{"kind":"sample","at":.2,"purpose":"key_point"}]):
   with self.assertRaises(ValueError):mix_scene_cues(v,cues)
  a,r=mix_scene_cues(v,[]);self.assertTrue(np.allclose(a,v,atol=1e-7));self.assertIsNone(r["ambient_context"])
  with self.assertRaises(ValueError):mix_scene_cues(v,[],ambient_context="rain")
  b,r=mix_scene_cues(v,[],ambient_context="clinical_non_alarm");self.assertEqual(len(b),len(v));self.assertLess(r["fx_stem_rms_dbfs"],-45)
if __name__=="__main__":unittest.main()
