"""Offline exact catalog-scene connection; no live source, voice or publish."""
import copy,datetime as dt,json,types,unittest
from pathlib import Path
from unittest.mock import patch
from PIL import Image
from social_pipeline import recurring_generation as r
from social_pipeline.catalog_scene_director import ROUTES,verify_catalog_direction,SceneAdmissionError,sha

ROOT=Path(__file__).resolve().parents[1]
def manifest(module):
    return json.loads((ROOT/Path(module.replace(".","/")).parent/"manifest.json").read_text(encoding="utf-8"))
def candidate(module):
    m=manifest(module)
    # Fixture stands in for exact existing verified-result returned by source adapter.
    verified={k:m[k] for k in ("identity","source_reviewed","normalized_content_sha256","official_url")}
    fake=types.SimpleNamespace(frame_source=lambda width:(m,lambda i,t:Image.new("RGB",(width,1280)),None))
    with patch.object(r.importlib,"import_module",return_value=fake):
        return r.catalog_entry(m["account"],module,dt.datetime(2027,1,2,12,tzinfo=r.UTC),verified,"fixture-source-review")

class Scenes(unittest.TestCase):
    def test_four_actual_manifests_enter_director_with_native_bindings(self):
        for module,(_,intent,_,_,_) in ROUTES.items():
            with self.subTest(module=module):
                c=candidate(module);m=c.manifest;d=c.receipt["scene_director"]
                self.assertEqual(d["director"]["intent"],intent)
                self.assertEqual(d["director"]["adapter"]["candidate_module"],module.removesuffix(".candidate"))
                self.assertEqual(d["native_scene_plan_sha256"],m["scene_plan_sha256"])
                self.assertEqual(verify_catalog_direction(m,c.receipt),list(range(len(m["sections"]))))
                self.assertFalse(d["dynamic_scene_rendered"]);self.assertFalse(d["publication_authorized"])
                self.assertEqual([x["narration"] for x in d["director"]["shots"]],[s["script"] for s in m["sections"]])
                self.assertTrue(all(c.frame(i,.5).size==(720,1280) for i in verify_catalog_direction(m,c.receipt)))
    def test_catalog_bad_source_is_held_before_planner(self):
        module=next(iter(ROUTES));m=manifest(module)
        v={k:m[k] for k in ("identity","source_reviewed","normalized_content_sha256","official_url")};v["identity"]="changed"
        fake=types.SimpleNamespace(frame_source=lambda width:(m,lambda i,t:None,None))
        with patch.object(r.importlib,"import_module",return_value=fake),patch.object(r,"build_catalog_direction") as director:
            with self.assertRaisesRegex(r.Held,"SOURCE_RESULT_NOT_EXACT"):
                r.catalog_entry(m["account"],module,dt.datetime(2027,1,2,12,tzinfo=r.UTC),v,"fixture")
            director.assert_not_called()
    def test_native_index_redirect_rejected_even_when_rehashed(self):
        c=candidate(next(iter(ROUTES)));m=c.manifest;receipt=copy.deepcopy(c.receipt)
        d=receipt["scene_director"];d["native_scenes"][0]["section_index"]=1
        d["receipt_sha256"]=sha({k:v for k,v in d.items() if k!="receipt_sha256"})
        with self.assertRaisesRegex(SceneAdmissionError,"SECTION_DRIFT"):
            verify_catalog_direction(m,receipt)
    def test_missing_plan_for_real_catalog_rejected(self):
        c=candidate(next(iter(ROUTES)));receipt=copy.deepcopy(c.receipt);receipt.pop("scene_director")
        with self.assertRaisesRegex(SceneAdmissionError,"RECEIPT_DRIFT"):
            verify_catalog_direction(c.manifest,receipt)
    def test_changed_reference_scope_rejected_even_when_rehashed(self):
        c=candidate(next(iter(ROUTES)));receipt=copy.deepcopy(c.receipt);d=receipt["scene_director"]
        p=d["director"];p["shots"][0]["fact_ids"]=["moment2"]
        p["plan_sha256"]=sha({k:v for k,v in p.items() if k!="plan_sha256"})
        d["receipt_sha256"]=sha({k:v for k,v in d.items() if k!="receipt_sha256"})
        with self.assertRaisesRegex(SceneAdmissionError,"SECTION_DRIFT"):
            verify_catalog_direction(c.manifest,receipt)

if __name__=="__main__":unittest.main()
