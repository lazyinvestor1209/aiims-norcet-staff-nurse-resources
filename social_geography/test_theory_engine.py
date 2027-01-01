import os, unittest, math
from PIL import Image
from theory_engine import *

FONT_REG=os.environ.get("SARKARIPE_FONT_REGULAR","/usr/share/fonts/truetype/artifacts/inter/Inter_400Regular.ttf")
FONT_BOLD=os.environ.get("SARKARIPE_FONT_BOLD","/usr/share/fonts/truetype/artifacts/inter/Inter_700Bold.ttf")

class TheoryTest(unittest.TestCase):
 def setUp(self):
    self.rows=load_catalog()
 def test_inventory_and_revisions(self):
    self.assertEqual(len(self.rows),4)
    self.assertEqual({l["id"]:fingerprint(l) for l in self.rows},REVIEWED)
    for l in self.rows:
        self.assertEqual(transcript(l)," ".join(s["hi"] for s in l["scenes"]))
        self.assertTrue(125<=len(transcript(l).split())<=150)
        self.assertNotIn("Option A",transcript(l))
 def test_selection_immutable_fail_closed(self):
    kwargs=dict(used_theory_ids=set(),recent_themes=set(),recent_topics=set(),recent_anchor_ids=set())
    first=choose(self.rows,**kwargs)
    self.assertEqual(first,self.rows[0])
    kwargs["recent_anchor_ids"].add(first["anchors"][0])
    self.assertEqual(choose(self.rows,**kwargs),self.rows[1])
    kwargs["recent_topics"].add("Indian geography")
    self.assertEqual(choose(self.rows,**kwargs),self.rows[2])
    kwargs["recent_themes"].add(self.rows[2]["theme"])
    self.assertEqual(choose(self.rows,**kwargs),self.rows[3])
    kwargs["used_theory_ids"].add(self.rows[3]["id"])
    with self.assertRaises(RuntimeError):choose(self.rows,**kwargs)
 def test_duration_bounds_no_retry_contract(self):
    for l in self.rows:
        for seconds in (48,53,58):
            p=timeline(l,seconds)
            self.assertTrue(50<=p.seconds<=60)
            self.assertEqual(p.at(0)[0],0);self.assertEqual(p.at(p.seconds)[0],5)
            self.assertEqual(len(p.cues),2)
            self.assertEqual(len(p.boundaries),6)
        for invalid in (47.999,58.001,math.nan,math.inf):
            with self.assertRaises(ValueError):timeline(l,invalid)
 def test_gap_alignment_effects_guard(self):
    for row in self.rows:
        lengths=[len(s["hi"].split()) for s in row["scenes"]]
        # Synthetic quiet gaps centred on calculated boundaries - actual audio not fabricated.
        gaps=[(53*sum(lengths[:i])/sum(lengths)-.30,53*sum(lengths[:i])/sum(lengths)+.30) for i in range(1,6)]
        p=timeline(row,53,gaps)
        self.assertEqual(p.seconds,55);self.assertEqual(len(p.cues),7)
        for cue in p.cues:
            for a,b in p.speech_intervals:
                self.assertFalse(cue.start<b+GUARD and a-GUARD<cue.start+cue.duration)
        for a,b in zip(p.boundaries,[*p.boundaries[1:],p.seconds]):self.assertGreaterEqual(b-a,4)
    with self.assertRaises(ValueError):timeline(self.rows[0],53,[(1,2),(.5,.7)])
 def test_render_all_scenes_and_brand_safe_regions(self):
    original=Image.new("RGB",(W,H),"#102B40")
    art=Artwork(original,FONT_REG,FONT_BOLD)
    for row in self.rows:
        for i in range(6):
            frame=art.render(row,i,.2)
            self.assertEqual(frame.size,(W,H))
            self.assertEqual(frame.getpixel((0,100)),original.getpixel((0,100)))
            self.assertEqual(frame.getpixel((100,1700)),original.getpixel((100,1700)))
            self.assertEqual(frame.tobytes(),art.render(row,i,.2).tobytes())
        self.assertNotEqual(art.render(row,5,.1).tobytes(),art.render(row,5,.8).tobytes())
    self.assertEqual(original.getpixel((500,500)),(16,43,64))
if __name__=="__main__":unittest.main()
