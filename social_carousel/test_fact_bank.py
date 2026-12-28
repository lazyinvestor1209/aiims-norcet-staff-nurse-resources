"""Regression tests for offline generation from reference-backed fact rows."""
from collections import Counter
from pathlib import Path
import tempfile
import unittest

from fact_bank import compile_facts, REL, SOURCES
from question_bank import load_bank, fingerprint
from publisher import fresh_state, remember_questions, historical_stems

ROOT = Path(__file__).resolve().parents[1]


class TestFactBank(unittest.TestCase):
    def test_compiles_originals_without_reassigning_difficulty(self):
        facts = compile_facts(ROOT / REL)
        counts = Counter(q.difficulty for q in facts)
        self.assertGreaterEqual(counts["Easy"], 71)
        self.assertGreaterEqual(counts["Medium"], 39)
        self.assertEqual(sum(counts.values()), len(facts))
        self.assertEqual(len(set(q.id for q in facts)), len(facts))
        self.assertEqual(len(set(q.stem_hash for q in facts)), len(facts))
        rows = {("fact:" + x.split("|")[0]): x.split("|") for x in
                (ROOT / REL).read_text().splitlines() if x and not x.startswith("#")}
        self.assertEqual(facts, compile_facts(ROOT / REL))
        for q in facts:
            row = rows[q.id]
            self.assertEqual(q.options["ABCD".index(q.letter)], row[5])
            self.assertEqual(set(q.options), set(row[5:9]))
            self.assertEqual(q.difficulty, row[1])
            self.assertEqual(q.evidence, (SOURCES[row[3]],))
            self.assertEqual(q.exam, "NORCET-style practice")
            self.assertEqual(q.label, "NORCET-style practice")
            self.assertTrue(q.stem.endswith("?"))

    def test_invalid_row_fails_closed(self):
        original = next(x for x in (ROOT / REL).read_text().splitlines()
                        if x and not x.startswith("#"))
        for invalid in (original.replace("|Easy|", "|Hard|", 1),
                        original.replace("|bodyintro|", "|unknown-source|", 1),
                        original + "\n" + original,
                        "|".join(original.split("|")[:6] + [original.split("|")[5]]
                                 + original.split("|")[7:])):
            with tempfile.TemporaryDirectory() as tmp:
                path = Path(tmp) / "facts.tsv"
                path.write_text(invalid)
                with self.assertRaises(ValueError):
                    compile_facts(path)

    def test_fact_ids_persist_across_reruns_and_ledger(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / REL
            path.parent.mkdir(parents=True)
            path.write_text((ROOT / REL).read_text())
            facts = load_bank(root)
            self.assertEqual(facts, compile_facts(path))
            ledger = fresh_state()
            remember_questions(ledger, facts[:3], facts)
            next_run = load_bank(root)
            self.assertTrue(all(q.id in ledger["used_ids"] and q.stem_hash in ledger["used_stems"]
                                for q in next_run[:3]))
            self.assertTrue(all(q.id.startswith("fact:") for q in next_run))
            self.assertTrue(all(fingerprint(stem) in ledger["used_stems"]
                                for stem in historical_stems(ledger,next_run)))


if __name__ == "__main__":
    unittest.main()
