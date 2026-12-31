import unittest
from pathlib import Path
from datetime import date,timedelta
from unittest.mock import patch
from collections import Counter
from copy import deepcopy
from dataclasses import replace
from publisher import prepare_scheduled_mcq_carousel,load_bank,fresh_state, prepare_legacy_slot as prepare_slot, remember_questions, near_duplicate, historical_stems
from image_questions import image_topic,load_images, choose_image, render_image_question, validate_svg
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
    def test_next_profile_offline_mcq_rotation_and_reservation(self):
        bank=load_bank(ROOT)
        day=date(2026,12,31)
        while day.toordinal()%3: day+=timedelta(days=1)
        state=fresh_state(); before=deepcopy(state)
        from paired_topics import future_pair_ids
        from nursing_copy import does_not_disclose
        from question_bank import normalized_stem
        chosen,slides,cap,meta,evidence=prepare_scheduled_mcq_carousel(bank,state,day,ROOT)
        self.assertEqual(state,before)
        self.assertEqual(meta["content_mode"],"image")
        self.assertEqual(meta["image_id"],chosen[0].id)
        self.assertEqual(meta["questions"],[q.id for q in chosen])
        self.assertEqual(meta["stems"],[q.stem_hash for q in chosen])
        self.assertEqual(Counter(q.difficulty for q in chosen),{"Easy":2,"Medium":1})
        self.assertEqual(len(slides),6)
        self.assertTrue(all(im.size==(1080,1350) for im in slides))
        self.assertTrue(meta["image_asset_blob"])
        self.assertTrue(all(q.evidence for q in chosen))
        self.assertTrue(does_not_disclose(meta["topic"],chosen[0]))
        self.assertTrue(does_not_disclose(cap,chosen[2]))
        self.assertTrue(all(q.id not in future_pair_ids(state) for q in chosen))
        self.assertTrue(does_not_disclose(chosen[2].subject,chosen[2]))
        self.assertEqual(evidence[:2],[q.__dict__ for q in chosen[:2]])
        self.assertEqual(evidence[2],{"role":"unanswered-challenge","stem_hash":chosen[2].stem_hash})
        self.assertIn("Comment your answer to Q3",cap)
        self.assertLessEqual(len(cap),2200)
        state["slots"][day.isoformat()+"-13"]=meta
        remember_questions(state,chosen,bank)
        regular=prepare_scheduled_mcq_carousel(bank,state,day+timedelta(days=1),ROOT)
        self.assertEqual(regular[3]["content_mode"],"practice")
        self.assertNotIn("image_asset_blob",regular[3])
        self.assertTrue(set(meta["questions"]).isdisjoint(regular[3]["questions"]))
        # Clinical wording is preferred, but the same strict original/source
        # and difficulty checks permit broader nursing knowledge when the
        # clinical reserve cannot make a complete post. Unknown failures stay closed.
        with patch("publisher.choose",side_effect=[RuntimeError("Insufficient unused, eligible Easy questions that fit the design. No publication."),(regular[0],regular[1])]) as pick:
            fallback=prepare_scheduled_mcq_carousel(bank,state,day+timedelta(days=1),ROOT)
            self.assertEqual(pick.call_count,2)
            self.assertEqual(fallback[3]["questions"],regular[3]["questions"])
            self.assertTrue(set(pick.call_args_list[0].args[0]).issubset(set(pick.call_args_list[1].args[0])))
        with patch("publisher.choose",side_effect=RuntimeError("Unexpected renderer failure")):
            with self.assertRaisesRegex(RuntimeError,"Unexpected renderer failure"):
                prepare_scheduled_mcq_carousel(bank,state,day+timedelta(days=1),ROOT)
        # Exhaustion allows ordinary practice, while corrupted artwork fails closed.
        with patch("publisher.choose_image",side_effect=RuntimeError("No unused reviewed image questions. No publication.")):
            self.assertEqual(prepare_scheduled_mcq_carousel(bank,state,day,ROOT)[3]["content_mode"],"practice")
        with patch("publisher.load_images",side_effect=RuntimeError("Unapproved source identity")):
            with self.assertRaisesRegex(RuntimeError,"Unapproved source identity"):
                prepare_scheduled_mcq_carousel(bank,state,day,ROOT)
        # An image may be absent from the ordinary question bank: exact
        # reserved identity and hash must still block its selection.
        candidates=load_images(ROOT)[:2]
        held=fresh_state()
        held["slots"]["held-id"]={"paired_question_id":candidates[0].question.id}
        held["slots"]["held-hash"]={"paired_stem_hash":candidates[1].question.stem_hash}
        with patch("publisher.load_images",return_value=candidates):
            result=prepare_scheduled_mcq_carousel(bank,held,day,ROOT)
            self.assertEqual(result[3]["content_mode"],"practice")
            self.assertTrue({x.question.id for x in candidates}.isdisjoint(result[3]["questions"]))
        # A direct answer in the Q3 subject/header is a disclosure even
        # when neither the earlier explanations nor caption mention it.
        q3=chosen[2]
        leaked=replace(q3,subject=q3.options["ABCD".index(q3.letter)])
        with patch("publisher.choose",side_effect=[([*chosen[:2],leaked],slides),(chosen,slides)]) as pick:
            checked=prepare_scheduled_mcq_carousel(bank,fresh_state(),day,ROOT)
            self.assertEqual(pick.call_count,2)
            self.assertEqual(checked[0][2],q3)
        for item in load_images(ROOT):
            self.assertTrue(does_not_disclose(image_topic(item),item.question))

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
