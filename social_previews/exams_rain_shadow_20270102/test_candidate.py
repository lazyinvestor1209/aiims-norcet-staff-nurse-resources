import datetime as dt,unittest
from PIL import ImageChops
from . import candidate as c
class Tests(unittest.TestCase):
 def test_source_no_news_claim(self):
    now=dt.datetime(2027,1,2,4,tzinfo=dt.timezone.utc)
    r=c.current_eligible(now,(),correction_review_passed=True)
    self.assertTrue(r["evergreen_reviewed_static"]);self.assertNotIn("published_at",r)
    with self.assertRaisesRegex(c.CandidateError,"GHATS_ALREADY_USED"):c.current_eligible(now,(c.IDENTITY,),correction_review_passed=True)
 def test_native_original_geometry(self):
    m,frame,_=c.frame_source(720)
    for i in range(len(m["sections"])):
        a=frame(i,.1);b=frame(i,.8);self.assertEqual(a.size,(720,1280))
        self.assertIsNotNone(ImageChops.difference(a,b).getbbox())
    with self.assertRaises(c.CandidateError):c.frame_source(1080)
if __name__=="__main__":unittest.main()
