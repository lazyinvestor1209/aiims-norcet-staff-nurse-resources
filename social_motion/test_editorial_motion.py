import unittest,hashlib
from dataclasses import replace
from editorial_motion import *
from cinematic_mix import mix, metrics
from scene_keywords import BANK,EDITORIAL,author_scene_prompt

def sample():
    items=(
      ("title","Why does a cube cast this shadow?",("A simple light test",),""),
      ("timeline","Start with a light source",("Light","Object","Screen"),""),
      ("list","Three things matter",("Distance","Size","Direction"),""),
      ("reveal","Which makes it larger?",("Move the object","Keep the screen still"),"shadow-size"),
      ("document","Here is the clue",("Object nearer light","Larger screen shadow"),"shadow-size"),
      ("number","Try the idea next time",("3","things to check"),""),
    )
    return tuple(Beat(role,kind,head,words,2.,"hold","original geometry demonstration",True,key,SEMANTIC_EFFECTS[role],"science",EDITORIAL[kind][:2])
                 for role,(kind,head,words,key) in zip(ROLES,items))
class Tests(unittest.TestCase):
    def test_story_and_real_frames(self):
        b=sample();self.assertTrue(validate_story("science",b))
        a=render_frame(b[1],.1);c=render_frame(b[1],1.5)
        self.assertEqual(a.size,(360,640));self.assertNotEqual(a.tobytes(),c.tobytes())
        self.assertEqual(c.tobytes(),render_frame(b[1],1.5).tobytes())
        for beat in b:
            for t in (0,1.5):self.assertEqual(render_frame(beat,t).mode,"RGB")
    def test_truthful_gap_and_camera(self):
        b=sample()
        with self.assertRaises(ValueError):validate_story("science",(*b[:4],replace(b[4],resolution_key="wrong"),b[-1]))
        self.assertEqual(camera_recipe("fictional_story","orbit")["native_recipe"],"held_native_path_review")
        self.assertFalse(camera_recipe("science","push")["native_3d_rendered"])
        with self.assertRaises(ValueError):camera_recipe("clinical","crash_zoom")
        with self.assertRaises(ValueError):render_frame(replace(b[0],camera="orbit"),.5)
    def test_geography_and_critical_data(self):
        b=sample();geo=tuple(replace(x,keyword_topic="india_geography") for x in (replace(b[0],format="map",visual_keywords=EDITORIAL["map"][:2]),replace(b[1],format="map",items=("Source linework",),visual_keywords=EDITORIAL["map"][:2]),*b[2:]))
        m=MapGraphic(((.2,.4),(.7,.6)),(.2,.3,.5,.7),"a"*64,"original-owned",True,True)
        # Synthetic non-geographic shape tests the gate only; no actual India claim.
        self.assertTrue(validate_story("india_geography",geo,map_graphic=m))
        with self.assertRaises(ValueError):validate_story("india_geography",geo,map_graphic=replace(m,exact_registration_reviewed=False))
        with self.assertRaises(ValueError):validate_story("india_geography",b,map_graphic=m)
        with self.assertRaises(ValueError):render_frame(geo[0],.5,map_graphic=replace(m,non_boundary=False))
        with self.assertRaises(ValueError):validate_story("india_geography",(replace(geo[0],items=("one","two")),*geo[1:]),map_graphic=m)
        with self.assertRaises(ValueError):render_frame(replace(geo[0],items=("one","two")),.5,map_graphic=m)
        with self.assertRaises(ValueError):validate_story("science",(*b[:-1],replace(b[-1],items=("1","two","three"))))
        with self.assertRaises(ValueError):render_frame(replace(b[-1],items=("1","two","three")),.5)
    def test_original_audio_cue_timing(self):
        b=sample();c=cue_plan(b)
        self.assertEqual(tuple(x.start for x in c),(.1,2.1,4.1,6.1,8.1,10.1))
        track,gain=mix(12,c)
        self.assertLess(metrics(track)["sample_peak_dbfs"],-15)
        self.assertEqual(len(track),12*48000*2)
    def test_scene_keywords_and_blank_footer(self):
        b=sample();prompts=author_story_review("science",b)
        self.assertEqual(len(prompts),6);self.assertIn(b[0].visual_keywords[0],prompts[0])
        self.assertIn("No on-canvas",prompts[0]);self.assertIn("caption/platform metadata",prompts[0])
        for topic in BANK:
            p=author_scene_prompt(topic,"title",BANK[topic][:2],route="native_3d_review")
            self.assertIn(BANK[topic][0],p)
        with self.assertRaises(ValueError):author_scene_prompt("clinical","title",BANK["fictional_story"][:2],route="native_3d_review")
        with self.assertRaises(ValueError):render_frame(replace(b[0],visual_keywords=BANK["science"][:2]),.5)
        im=render_frame(b[0],1.5)
        self.assertEqual(set(im.crop((0,560,360,640)).getdata()),{PALETTE["ink"]})
    def test_actual_caption_contract(self):
        base=render_frame(sample()[0],.6)
        args=dict(caption=Caption(.2,1.4,"A simple light test","light"),actual_audio_sha256="b"*64,
                  timing_receipt_sha256="c"*64,actual_alignment_reviewed=True,actual_voice_present=True)
        # Synthetic gate test; not an actual narrated clip.
        self.assertNotEqual(base.tobytes(),verified_caption_overlay(base,.5,**args).tobytes())
        self.assertEqual(base.tobytes(),verified_caption_overlay(base,1.5,**args).tobytes())
        with self.assertRaises(ValueError):verified_caption_overlay(base,.5,**dict(args,actual_alignment_reviewed=False))
        phrase=replace(args["caption"],emphasis="simple light")
        multi=verified_caption_overlay(base,.5,**dict(args,caption=phrase))
        single=verified_caption_overlay(base,.5,**args)
        accent=PALETTE["accent"]
        self.assertGreater(sum(p==accent for p in multi.getdata()),sum(p==accent for p in single.getdata()))
        with self.assertRaises(ValueError):verified_caption_overlay(base,.5,**dict(args,caption=replace(phrase,emphasis="ight")))
        with self.assertRaises(ValueError):verified_caption_overlay(base,.5,**dict(args,caption=replace(phrase,emphasis="simple test")))
if __name__=="__main__":unittest.main()
