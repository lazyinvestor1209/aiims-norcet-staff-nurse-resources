import hashlib
import math
from pathlib import Path
import tempfile
import unittest
from PIL import ImageChops
from social_visuals.concept_3d import (
    MotionCard, MotionError, LESSONS, reviewed_cards, render, expand_card,
    illuminated_fraction, light_vector, HEART_POINTS, heart_edge, BLUE, RED,
)

class MotionTests(unittest.TestCase):
    def test_source_and_review_pin_fail_closed(self):
        script="Reviewed fixture text (not a voice recording)."
        pin=hashlib.sha256(script.encode()).hexdigest()
        kwargs=dict(lesson="moon-phases",account="exams",source=LESSONS["moon-phases"].source,transcript=script,approved_transcript_sha256=pin)
        self.assertEqual(len(reviewed_cards(**kwargs)),5)
        for change in (dict(account="nursing"),dict(source="https://example.com"),dict(transcript="different"),dict(approved_transcript_sha256="bad"),dict(lesson="unreviewed")):
            with self.assertRaises(MotionError):reviewed_cards(**{**kwargs,**change})

    def test_true_phase_geometry(self):
        for angle,expected in [(0,0),(math.pi/2,.5),(math.pi,1),(3*math.pi/2,.5),(2*math.pi,0)]:
            self.assertAlmostEqual(illuminated_fraction(angle),expected)
        self.assertGreater(light_vector(math.pi/2)[0],.99)
        self.assertLess(light_vector(3*math.pi/2)[0],-.99)
        new=render(MotionCard("moon-phases",0),0,(540,960))
        waxing=render(MotionCard("moon-phases",2),0,(540,960))
        full=render(MotionCard("moon-phases",3),0,(540,960))
        self.assertLess(sum(new.getpixel((270,380))),150)
        self.assertGreater(sum(full.getpixel((270,380))),450)
        self.assertGreater(sum(waxing.getpixel((365,380))),2*sum(waxing.getpixel((175,380))))

    def test_heart_topology_and_oxygen_scheme(self):
        self.assertEqual(HEART_POINTS[0],HEART_POINTS[-1])
        for i in range(7):
            a,b,c=heart_edge(i)
            self.assertEqual((a,b),(HEART_POINTS[i],HEART_POINTS[i+1]))
        self.assertEqual(heart_edge(2)[2],BLUE)
        self.assertEqual(heart_edge(3)[2],RED)

    def test_both_topics_actual_motion_and_repeatability(self):
        for lesson in LESSONS:
            card=MotionCard(lesson,0)
            a=render(card,.1,(540,960))
            b=render(card,.9,(540,960))
            self.assertEqual(a.size,(540,960))
            self.assertIsNotNone(ImageChops.difference(a,b).getbbox())
            self.assertIsNone(ImageChops.difference(a,render(card,.1,(540,960))).getbbox())

    def test_timeline_duration_and_fresh_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            card=MotionCard("moon-phases",0)
            result=expand_card(card,61,(270,480),Path(tmp),"motion-review")
            self.assertEqual(sum(n for _,n in result),61)
            self.assertEqual(result[-1][1],1)
            self.assertEqual(len(result),21)
            self.assertTrue(all((Path(tmp)/name).is_file() for name,_ in result))
            with self.assertRaises(MotionError):expand_card(card,61,(270,480),Path(tmp),"motion-review")
            with self.assertRaises(MotionError):expand_card(card,59,(270,480),Path(tmp),"other")
            with self.assertRaises(MotionError):expand_card(card,60,(270,480),Path(tmp),"../escape")
            with self.assertRaises(MotionError):render(card,1.1)
            with self.assertRaises(MotionError):render(MotionCard("unknown",0),0)

if __name__=="__main__":unittest.main()
