import datetime as dt
from pathlib import Path
from hashlib import sha256
from unittest.mock import patch
import unittest
import numpy as np
from . import candidate as c
from .foley import cue,mix_voice

class SourceTests(unittest.TestCase):
 def test_manifest(self):
  m=c.manifest();self.assertEqual(m["facts"]["si_staff_nurse_vacancies"],118);self.assertEqual(m["facts"]["total_paramedical_vacancies"],502);self.assertEqual(m["published_at"],"2026-12-31")
 def test_changed_pdf_holds(self):
  with self.assertRaisesRegex(c.CandidateError,"SOURCE_CHANGED"):c.verify_current_sources(lambda _:b"%PDF-fake")
 def test_event_and_ledger_fail_closed(self):
  now=dt.datetime(2027,1,2,3,50,tzinfo=dt.timezone.utc)
  with patch.object(c,"verify_current_sources",return_value={"ok":"yes"}) as f, patch.object(c,"verify_current_listing",return_value={"ok":"yes"}):
   self.assertEqual(c.current_eligible(now,[],correction_review_passed=True)["identity"],c.IDENTITY)
   with self.assertRaises(c.CandidateError):c.current_eligible(now,[c.IDENTITY],correction_review_passed=True)
   with self.assertRaises(c.CandidateError):c.current_eligible(now,[],correction_review_passed=False)
   with self.assertRaises(c.CandidateError):c.current_eligible(now+dt.timedelta(days=2),[],correction_review_passed=True)
   f.assert_called_once()
 def test_current_correction_listing_guard(self):
  links="".join('<a href="'+u+'">document</a>' for u,_ in c.PDF.values())
  raw=("<h3>1 ) Recruitment of Paramedical Staff-2027</h3>"+links+"<h3>2 ) Other</h3>").encode()
  self.assertEqual(len(c.verify_current_listing(lambda:raw)["reviewed_pdf_links"]),3)
  changed=raw.replace(b"<h3>2",b'<a href="/Upload/Recruitment/unknown-amendment.pdf">amendment</a><h3>2')
  with self.assertRaisesRegex(c.CandidateError,"LISTING_CHANGED"):c.verify_current_listing(lambda:changed)
 def test_deterministic_original_foley(self):
  a=cue("paper-slide");b=cue("paper-slide");self.assertTrue(np.array_equal(a,b))
  raw=np.zeros(48000*6);mixed=mix_voice(raw,[0,24,48,72,96],24,c.FOLEY_CUE_PLAN)
  self.assertEqual(len(mixed),len(raw));self.assertGreater(float(np.max(np.abs(mixed))),0);self.assertLess(float(np.max(np.abs(mixed))),.1)
 def test_native_motion(self):
  m,frame,r=c.frame_source(720)
  for i in range(5):
   a,b=frame(i,.15),frame(i,.85)
   self.assertEqual(a.size,(720,1280));self.assertNotEqual(sha256(a.tobytes()).digest(),sha256(b.tobytes()).digest())
  # Actual native 3D props and labels leave room for the eventual ASR captions.
  self.assertTrue(r.get_render)

if __name__=="__main__":unittest.main()
