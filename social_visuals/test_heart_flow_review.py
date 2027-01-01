"""Offline source-specific draft consistency. Does not admit production or call a provider."""
from hashlib import sha256
import json
from pathlib import Path
import unittest
from PIL import ImageChops
from social_visuals.concept_3d import LESSONS, reviewed_cards, render
from social_voice.motion_admissions import PRODUCTION_ADMISSIONS

class HeartFlowReview(unittest.TestCase):
    def setUp(self):
        self.data=json.loads((Path(__file__).parent/"review/heart-flow-hindi-20270101.json").read_text())
    def test_bound_source_transcript_and_weights(self):
        data=self.data
        self.assertEqual(data["status"],"held-source-reviewed-not-admitted")
        text=data["transcript"]
        self.assertEqual(text," ".join(s["text"] for s in data["sections"]))
        self.assertEqual(sha256(text.encode()).hexdigest(),data["transcript_sha256"])
        self.assertEqual(sum(s["words"] for s in data["sections"]),len(text.split()))
        self.assertEqual([len(s["text"].split()) for s in data["sections"]],[33,25,22,22,28])
        self.assertEqual(sum(s["estimated_visual_frames_10fps"] for s in data["sections"]),550)
        self.assertEqual(data["source"],LESSONS["heart-flow"].source)
        self.assertEqual(data["voice"]["provider_call"],"not-made")
        self.assertEqual(data["voice"]["name"],"Kore")
        self.assertNotIn(("nursing",data["source_id"]),PRODUCTION_ADMISSIONS)
    def test_each_reviewed_scene_has_real_motion(self):
        d=self.data
        cards=reviewed_cards(lesson=d["lesson"],account=d["account"],source=d["source"],
             transcript=d["transcript"],approved_transcript_sha256=d["transcript_sha256"])
        self.assertEqual(len(cards),5)
        for i,card in enumerate(cards):
            self.assertEqual(card.scene,i)
            a=render(card,.15,(540,960));b=render(card,.85,(540,960))
            self.assertIsNotNone(ImageChops.difference(a,b).getbbox())

if __name__=="__main__":unittest.main()
