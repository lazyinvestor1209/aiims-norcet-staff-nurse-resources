"""Concept content is never a question, cannot be reused, and fails closed."""
import copy
import unittest
from urllib.parse import urlparse
from concept_lessons import LESSONS, choose_lesson, remaining_lessons, render_lesson, lesson_caption

class TestConceptLessons(unittest.TestCase):
    def test_unique_reviewed_pool_and_five_content_cards(self):
        self.assertGreaterEqual(len(LESSONS),20)
        self.assertEqual(LESSONS[0]["id"],"concept-heart-flow-v1")
        self.assertEqual(len({x["id"] for x in LESSONS}),len(LESSONS))
        for lesson in LESSONS:
            source=urlparse(lesson["source"])
            self.assertEqual(source.scheme,"https")
            self.assertIn(source.hostname,("www.nhlbi.nih.gov","www.niddk.nih.gov","www.ahrq.gov","www.cdc.gov","cdn.who.int","www.who.int","www.fda.gov","www.nice.org.uk","ipc.gov.in","www.nhs.uk","www.accessdata.fda.gov"))
            self.assertEqual(len(lesson["cards"]),5)
            for title,nodes,explanation,tip in lesson["cards"]:
                self.assertTrue(all((title,explanation,tip)))
                self.assertIn(len(nodes),(2,3))
                self.assertFalse(title.endswith("?"))
            caption=lesson_caption(lesson)
            self.assertIn(lesson["source"],caption)
            self.assertIn("concept revision",caption)
            self.assertNotIn("PYQ",caption)
            self.assertNotIn("Q3",caption)
            self.assertNotIn("IST",caption)

    def test_reserved_lessons_never_reused_and_legacy_ledger_unchanged(self):
        ledger={"slots":{"old":{"questions":["existing-1"],"status":"published"}},"used_ids":["existing-1"],"used_stems":["abc"]}
        original=copy.deepcopy(ledger)
        self.assertEqual(choose_lesson(ledger),LESSONS[0])
        self.assertEqual(ledger,original)
        for index,lesson in enumerate(LESSONS):
            self.assertEqual(len(remaining_lessons(ledger)),len(LESSONS)-index)
            self.assertEqual(choose_lesson(ledger)["id"],lesson["id"])
            ledger["slots"][str(index)]={"concept_id":lesson["id"],"status":"reserved"}
        with self.assertRaises(RuntimeError):
            choose_lesson(ledger)
        self.assertEqual(ledger["used_ids"],original["used_ids"])
        self.assertEqual(ledger["used_stems"],original["used_stems"])

    def test_all_visual_cards_render(self):
        for lesson in LESSONS:
            with self.subTest(lesson=lesson["id"]):
                images=render_lesson(lesson)
                self.assertEqual(len(images),5)
                self.assertTrue(all(image.size==(1080,1350) for image in images))
