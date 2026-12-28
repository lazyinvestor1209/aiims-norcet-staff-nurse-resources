import unittest
from pathlib import Path
from datetime import date
from unittest.mock import patch
from collections import Counter
from publisher import fresh_state, prepare_legacy_slot as prepare_slot, remember_questions, near_duplicate, historical_stems
from image_questions import load_images, choose_image, render_image_question, validate_svg
from verified_pyq import load_verified, full_posts, verified_evidence

ROOT=Path(__file__).resolve().parents[1]

class SlotContentTests(unittest.TestCase):
    def test_original_diagrams_and_exhaustion(self):
        items=load_images(ROOT)
        self.assertEqual(len(items),20)
        self.assertEqual(len({item.question.id for item in items}),20)
        self.assertEqual(len({item.asset_blob for item in items}),20)
        self.assertEqual(sum(item.question.id.startswith('social-image-') for item in items),10)
        state=fresh_state()
        for index in range(20):
            item=choose_image(items,state,historical_stems(state,()),near_duplicate)
            self.assertEqual(render_image_question(item).size,(1080,1350))
            state["slots"][str(index)]={"image_asset_blob":item.asset_blob}
            remember_questions(state,[item.question])
        with self.assertRaisesRegex(RuntimeError,"No unused reviewed image"):
            choose_image(items,state,historical_stems(state,()),near_duplicate)
    def test_new_diagram_pins(self):
        original_read=Path.read_bytes
        def modified(path):
            if path.name=="fowler-position-v1.svg": return b"changed"
            return original_read(path)
        with patch.object(Path,"read_bytes",modified):
            with self.assertRaisesRegex(RuntimeError,"Original diagram identity changed"):
                load_images(ROOT)
    def test_svg_guards(self):
        svg=b'<svg xmlns="http://www.w3.org/2000/svg" width="640" height="300" viewBox="0 0 640 300">'
        for bad in (b'<script/>',b'<image href="https://test.invalid/x"/>',b'<text>Answer</text>'):
            with self.assertRaises(ValueError): validate_svg(svg+bad+b'</svg>')
    def test_verified_sources_and_exhaustion(self):
        pool=load_verified(ROOT)
        self.assertEqual(len(pool),37)
        self.assertEqual(full_posts(pool),11)
        for q in pool:
            e=verified_evidence(q)
            self.assertTrue(e["official_paper"].startswith("https://"))
            self.assertTrue(e["official_final_key"].startswith("https://"))
            self.assertNotEqual(e["official_paper"],e["official_final_key"])
            self.assertIn(q.difficulty,("Easy","Medium"))
            self.assertNotIn("NORCET",q.exam)
        state=fresh_state()
        with patch("publisher.render",return_value=[1,2]),patch("publisher.theme.question",return_value=5),patch("publisher.theme.promo",return_value=6):
            for i in range(11):
                selected,slides,cap,meta,evidence=prepare_slot([],state,22,date(2026,12,28),root=ROOT)
                self.assertEqual(len(slides),6)
                self.assertEqual(Counter(q.difficulty for q in selected),{"Easy":2,"Medium":1})
                self.assertEqual(meta["content_mode"],"verified_pyq")
                self.assertTrue(all(e["official_paper"] in cap and e["official_final_key"] in cap for e in evidence))
                if i==0:self.assertTrue(all(e["national"] for e in evidence))
                remember_questions(state,selected)
            with self.assertRaisesRegex(RuntimeError,"Insufficient unused verified"):
                prepare_slot([],state,22,date(2026,12,28),root=ROOT)
    def test_pin_failure(self):
        with patch.object(Path,"read_bytes",return_value=b"changed"):
            with self.assertRaises(ValueError): load_verified(ROOT)
            with self.assertRaises(RuntimeError): load_images(ROOT)

if __name__=="__main__":unittest.main()
