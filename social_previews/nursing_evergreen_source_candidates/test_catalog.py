"""Offline invariant check for held Nursing evergreen source candidates only."""
from pathlib import Path
import hashlib
import json
import unittest

CATALOG_PATH = Path(__file__).with_name("catalog.json")

def sha_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

def canonical_sha(value):
    return sha_text(json.dumps(value, sort_keys=True, separators=(",",":"), ensure_ascii=False))

def validate_catalog(catalog):
    assert catalog["schema"] == 1
    assert catalog["status"] == "held_source_candidates_only"
    assert catalog["catalog_ready_for_runtime"] is False
    seen = set()
    aliases = set()
    assert 3 <= len(catalog["candidates"]) <= 6
    for c in catalog["candidates"]:
        assert c["account"] == "nursing" and c["category"] == "nursing_concept"
        assert c["source_reviewed"] is True and c["renderer_ready"] is False
        assert c["publication_allowed"] is False and c["fresh_news"] is False
        assert c["published_at"] is None and c["event_at"] is None
        assert c["source_readiness"] == "source_reviewed_pending_native_geometry_review"
        assert c["renderer_requirements"] and c["clinical_guard"]
        for key in ("identity","source_id"):
            assert c[key] not in seen and c[key].startswith("nursing")
            seen.add(c[key])
        for alias in [c["canonical_topic"], *c["topic_aliases"]]:
            n = " ".join(alias.casefold().split())
            assert n and n not in aliases
            aliases.add(n)
        assert c["official_url"].startswith("https://") and c["supporting_url"].startswith("https://")
        assert c["official_url"] != c["supporting_url"]
        assert set(c["source_anchor_candidates"]) == {c["official_url"],c["supporting_url"]}
        assert all(len(items) >= 2 and all(isinstance(i,str) and i.strip() for i in items) for items in c["source_anchor_candidates"].values())
        assert isinstance(c["facts"],dict) and len(c["facts"]) >= 3
        assert c["normalized_content_sha256"] == canonical_sha(c["facts"])
        assert len(c["sections"]) == 5
        assert all(set(s) == {"title","script","visual","labels"} and s["title"] and s["script"] and s["visual"] and s["labels"] for s in c["sections"])
        assert c["transcript"] == " ".join(s["script"] for s in c["sections"])
        assert 100 <= len(c["transcript"].split()) <= 120
        assert c["transcript_sha256"] == sha_text(c["transcript"])
        assert c["scene_plan_sha256"] == canonical_sha(c["sections"])
        assert c["caption_sha256"] == sha_text(c["caption"])
        assert c["official_url"] in c["caption"] and c["supporting_url"] in c["caption"]
        assert c["voice"]["name"] == "Kore" and c["voice"]["locale"] == "hi-IN"
        assert "Original proposed script" in c["rights"]
    return catalog

class CatalogTests(unittest.TestCase):
    def fresh(self):
        return json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    def test_exact_held_shape_hashes_and_unique_ids(self):
        validate_catalog(self.fresh())
    def test_mutated_transcript_rejected(self):
        c=self.fresh();c["candidates"][0]["sections"][0]["script"]+=" बदल दिया।"
        with self.assertRaises(AssertionError):validate_catalog(c)
    def test_forged_release_admission_rejected(self):
        c=self.fresh();c["candidates"][0]["renderer_ready"]=True
        with self.assertRaises(AssertionError):validate_catalog(c)
    def test_duplicate_identity_rejected(self):
        c=self.fresh();c["candidates"][1]["identity"]=c["candidates"][0]["identity"]
        with self.assertRaises(AssertionError):validate_catalog(c)
    def test_changed_fact_rejected(self):
        c=self.fresh();c["candidates"][0]["facts"]["filter"]="Incorrect"
        with self.assertRaises(AssertionError):validate_catalog(c)

if __name__ == "__main__":
    unittest.main()
