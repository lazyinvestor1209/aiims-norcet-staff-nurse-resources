"""Offline license/provenance and storyboard policy checks; no Blender/network."""
import hashlib,json,tempfile,unittest,zipfile
from pathlib import Path
from unittest.mock import patch
from . import prepare_assets as p
ROOT=Path(__file__).resolve().parent
class Tests(unittest.TestCase):
 def test_source_story(self):
  m=json.loads((ROOT/"storyboard.json").read_text())
  self.assertIs(m["publication_allowed"],False);self.assertIs(m["do_not_republish_existing"],True)
  self.assertEqual(m["voice"]["name"],"Kore");self.assertEqual(len(m["sections"]),5)
  self.assertEqual(" ".join(s["script"] for s in m["sections"]),m["transcript"])
  self.assertTrue(100<=len(m["transcript"].split())<=140)
  self.assertEqual(len(m["source_urls"]),2)
  self.assertIn("nurse",m["sections"][0]["visual"].lower());self.assertIn("patient",m["sections"][0]["visual"].lower())
  self.assertIn("सेव",m["sections"][-1]["script"])
  for s in m["sections"]:self.assertTrue(s["cue"].get("marker") and s["cue"].get("purpose"))
 def test_pinned_asset_pack_fixture_no_download(self):
  with tempfile.TemporaryDirectory() as td:
   d=Path(td);z=d/"fixture.zip";a=d/"assets"
   with zipfile.ZipFile(z,"w") as f:
    f.writestr("packs/makehuman_system_assets.json",json.dumps({"fixture":{"license":"CC0","author":"makehuman_system"}}))
    f.writestr("clothes/fixture/fixture.obj","fixture bytes only")
   with patch.object(p,"PACK_BYTES",z.stat().st_size),patch.object(p,"PACK_SHA",p.sha_file(z)),patch.object(p,"ASSET_IDS",("fixture",)),patch.object(p,"FOLDERS",("clothes/fixture/",)):
    receipt=p.pack_receipt(z,a,extract=True)
    self.assertEqual(receipt,p.pack_receipt(z,a));self.assertIs(receipt["publication_allowed"],False)
    (a/"clothes/fixture/fixture.obj").write_text("changed")
    with self.assertRaisesRegex(RuntimeError,"BYTES_MISMATCH"):p.pack_receipt(z,a)
 def test_artifact_provenance_not_self_declared(self):
  with tempfile.TemporaryDirectory() as td:
   z=Path(td)/"fixture.zip";z.write_bytes(b"unverified")
   with self.assertRaisesRegex(RuntimeError,"PACK_PIN"):p.verify_pack(z)
 def test_scene_code_compiles_and_no_provider(self):
  for name in ("room.py","prepare_assets.py","render_local.py","gltf_egl.py","pressure_injury_proof.py"):compile((ROOT/name).read_text(),name,"exec")
  r=(ROOT/"room.py").read_text()
  self.assertIn('HumanService.add_builtin_rig(body,"game_engine")',r)
  self.assertIn("pose_patient",r);self.assertIn("scene_pose",r)
  self.assertNotIn("generate_many",r)
  self.assertIn('if mode=="gltf-bench":',r)
  self.assertIn('keyframe_insert(data_path="rotation_quaternion"',r)
  self.assertIn('export_animations=True',r)
  egl=(ROOT/"gltf_egl.py").read_text()
  self.assertIn("external assets prohibited",egl)
  self.assertIn("inverseBindMatrices",egl)
  self.assertIn("bounded offline proof settings",egl)
  self.assertIn("unique_frames",egl)
  pressure=(ROOT/"pressure_injury_proof.py").read_text()
  self.assertIn("pose_reclining",pressure);self.assertIn("Qualitative continuous vessel",pressure)
  self.assertIn("sc.frame_end=360",pressure);self.assertIn("No exposed wounds",pressure)
  self.assertIn("Unsupported held proof topic",(ROOT/"render_local.py").read_text())
 def test_pressure_art_direction_removes_unrelated_props_and_preserves_hold(self):
  pressure=(ROOT/"pressure_injury_proof.py").read_text()
  for unwanted in ('box("Room ceiling"', 'box("Used closed tray"', 'box("Sealed clean dressing"', 'box("Generic nurse badge"'):
   self.assertNotIn(unwanted,pressure)
  self.assertIn('Risk assessment clipboard',pressure)
  self.assertIn('def soften_hand',pressure);self.assertIn('current*(1-amount)+hand*amount',pressure)
  self.assertIn('u=t*t*(3-2*t)',pressure)
  self.assertIn('CLINICAL_SHOTS',pressure)
  self.assertIn('"publication_allowed":False',pressure)
  launcher=(ROOT/"render_local.py").read_text()
  self.assertIn('48*len(shots)',launcher)
  self.assertIn('Hand hygiene GLB benchmark supports its pinned hook shot only',launcher)
 def test_exact_pressure_timeline_not_guessed(self):
  from .compose_pressure_preview import sample_baked_seconds,validate_timing,verified_caption_ass,EXPECTED_SOURCE,EXPECTED_SCRIPT
  actual={"actual_asr_executed":True,"speech_presence_verified":True,"critical_fact_mismatch":False,"script_sha256":EXPECTED_SCRIPT,"audio_sha256":"example","word_timestamps_measured":True,"verified_phrases":[{"start":.5,"end":1.5,"text":"याद रखो"}]}
  m={"source_identity":EXPECTED_SOURCE,"transcript_sha256":EXPECTED_SCRIPT,"audio_sha256":"example","timing_reviewed":True,"section_starts":[.1,10,20,30,40]}
  bounds=validate_timing(m,actual,50,"example")
  self.assertAlmostEqual(sample_baked_seconds(0,bounds),1/24)
  self.assertAlmostEqual(sample_baked_seconds(10,bounds),49/24)
  self.assertAlmostEqual(sample_baked_seconds(50,bounds),240/24)
  self.assertIn("याद रखो",verified_caption_ass(actual,50)[0])
  self.assertEqual(verified_caption_ass(actual,50)[1],1)
  with self.assertRaises(ValueError):validate_timing(m,actual,50,"wrong_hash")
  with self.assertRaises(ValueError):validate_timing({**m,"timing_reviewed":False},actual,50,"example")
 def test_hosted_exact_native_track_bounds(self):
  from .hosted_visual_stage import sample_time,COUNT,FPS,SHOT_SECONDS
  self.assertEqual((COUNT,FPS,SHOT_SECONDS),(240,24,10))
  self.assertAlmostEqual(sample_time(0,0),1/24)
  self.assertAlmostEqual(sample_time(0,239),48/24)
  self.assertAlmostEqual(sample_time(1,0),49/24)
  self.assertAlmostEqual(sample_time(4,239),240/24)
  with self.assertRaises(ValueError):sample_time(5,0)
  with self.assertRaises(ValueError):sample_time(0,240)
if __name__=="__main__":unittest.main()

