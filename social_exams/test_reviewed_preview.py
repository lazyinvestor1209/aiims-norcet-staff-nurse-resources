"""Offline source-reviewed carousel preview; never imported by the publisher."""
import os
import unittest
from pathlib import Path
import publish as p
from bank import make, bank
from render import render, caption

SOURCE="https://www.legislative.gov.in/static/uploads/2025/08/b9a933fb88c0a5afba254256bc55a3f0.pdf"
ROWS=(
    make("preview-polity-art32","Indian Polity","Which Article guarantees the right to approach the Supreme Court to enforce Fundamental Rights?","Article 32",["Article 14","Article 21","Article 44"],
         "Article 32 provides a remedy when a Fundamental Right is violated. A person can approach the Supreme Court, which may issue suitable orders or writs to protect that right.","Article 32: constitutional remedies."),
    make("preview-polity-art280","Indian Polity","Which constitutional body recommends how Union tax revenue should be shared with the States?","Finance Commission",["Election Commission","Union Public Service Commission","National Commission for Scheduled Castes"],
         "Article 280 establishes the Finance Commission. It recommends the distribution of certain tax revenues between the Union and the States, and how the States' share is allocated.","Article 280: Finance Commission."),
    make("preview-polity-part4","Indian Polity","Which Part of the Constitution contains the Directive Principles of State Policy?","Part IV",["Part III","Part II","Part V"],
         "Part IV contains the Directive Principles. They guide the State when making laws and policies but are not enforceable by courts.","Part IV: Directive Principles.")
)

class ReviewedPreview(unittest.TestCase):
    def test_offline_polity_carousel(self):
        self.assertEqual(len({q.id for q in ROWS}),3)
        self.assertFalse({q.fingerprint for q in ROWS}&{q.fingerprint for q in bank()})
        self.assertTrue(all(q.difficulty=="Easy" for q in ROWS))
        images=render(ROWS)
        self.assertEqual(len(images),6)
        self.assertTrue(all(im.size==(1080,1350) for im in images))
        text=caption(ROWS,6)+"\n\nSource: Legislative Department, Constitution of India (20 May 2026).\n"+SOURCE
        self.assertNotIn("Part IV",text)
        self.assertIn("not an official previous-year paper",text)
        # Existing CI preview job uploads exams-preview/; keep the additional
        # review artifact separate from the unchanged normal preview.
        if os.environ.get("GITHUB_ACTIONS")=="true":
            folder=Path("exams-preview/reviewed-polity")
            p.write_media(images,folder)
            (folder/"caption.txt").write_text(text,encoding="utf-8")
            print("Rendered source-reviewed Polity six-card offline draft; no account access.")
