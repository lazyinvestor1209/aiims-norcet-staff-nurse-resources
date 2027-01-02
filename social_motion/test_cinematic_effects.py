"""Pure Python offline tests. The Blender smoke is separate and never publishes."""
import dataclasses
import unittest
from cinematic_effects import (VERSION,EFFECTS,VILLAGE,CLINICAL,configurable,fingerprint,
    particle_positions,validate_camera_shot,verify_native_receipt,apply_blender)

class TestProfiles(unittest.TestCase):
    def test_presets_nine_labels_and_determinism(self):
        self.assertEqual(len(EFFECTS),9);self.assertEqual(len(set(EFFECTS)),9)
        self.assertEqual(fingerprint(configurable("village_horror")),fingerprint(VILLAGE))
        self.assertNotEqual(fingerprint(VILLAGE),fingerprint(CLINICAL))
    def test_clinical_readability_protected(self):
        for k,v in (("fog_density_m",.01),("particle_count",1),("shutter_fraction",.1),
                    ("glow_mix",.1),("depth_of_field",True),("view_transform","AgX"),
                    ("bump_strength",.3),("exposure",.4),("subdivision_levels",1)):
            with self.subTest(k=k),self.assertRaises(ValueError):configurable("clinical_exam",{k:v})
    def test_bounds_and_no_fake_overlay(self):
        for k,v in (("cycles_samples",100),("particle_count",1000),("glow_mix",.8),
                    ("shutter_fraction",1),("overlay_after_effects",False),("bevel_segments",True),
                    ("noise_scale",float("nan")),("unknown",1),("name","clinical_exam")):
            with self.subTest(k=k),self.assertRaises(ValueError):configurable("village_horror",{k:v})
    def test_particles_reproducible_continuous(self):
        bounds=((-2,-3,.5),(2,3,4))
        a=particle_positions(VILLAGE,bounds,2027,0)
        b=particle_positions(VILLAGE,bounds,2027,1/24)
        self.assertEqual(a,particle_positions(VILLAGE,bounds,2027,0))
        self.assertNotEqual(a,particle_positions(VILLAGE,bounds,2028,0))
        self.assertNotEqual(a,b);self.assertEqual(len(a),48)
        for l,r in zip(a,b):self.assertLess(sum((x-y)**2 for x,y in zip(l,r))**.5,.005)
        self.assertEqual(particle_positions(CLINICAL,bounds,1,0),())
        with self.assertRaises(ValueError):particle_positions(VILLAGE,bounds,-1,0)
        with self.assertRaises(ValueError):particle_positions(VILLAGE,((0,0,0),(0,1,1)),1,0)
    def test_camera_speed_hold_no_jump(self):
        self.assertTrue(validate_camera_shot(VILLAGE,[(0,(0,0,0),(0,0,0)),(2,(.2,0,0),(0,0,10))]))
        for keys in ([(0,(0,0,0),(0,0,0)),(2,(3,0,0),(0,0,0))],
                     [(0,(0,0,0),(0,0,0)),(2,(0,0,0),(0,0,90))],
                     [(0,(0,0,0),(0,0,0)),(.3,(0,0,0),(0,0,0))]):
            with self.assertRaises(ValueError):validate_camera_shot(VILLAGE,keys)
    def test_native_receipt_must_not_fake_quality(self):
        proof={"native_frames":120,"decoded_frames":120,"native_size":[1280,720],"decoded_size":[1280,720],
            "frame_interpolation":False,"upscaled":False,"overlay_after_effects":True,"full_decode_pass":True,"no_black_segments":True}
        self.assertTrue(verify_native_receipt(VILLAGE,proof,expected_frames=120,expected_size=(1280,720)))
        for key,value in (("native_frames",60),("decoded_frames",119),("upscaled",True),
                          ("frame_interpolation",True),("no_black_segments",False),("overlay_after_effects",False)):
            with self.assertRaises(ValueError):verify_native_receipt(VILLAGE,dict(proof,**{key:value}),expected_frames=120,expected_size=(1280,720))
    def test_explicit_disposable_scene(self):
        class Scene(dict):pass
        with self.assertRaises(ValueError):apply_blender(Scene(),VILLAGE,disposable_preview=True)
        with self.assertRaises(ValueError):apply_blender(Scene(justmockai_effects_disposable_preview=True),VILLAGE)
        with self.assertRaises(ValueError):apply_blender(Scene(justmockai_effects_disposable_preview=True,justmockai_effects_applied="complete"),VILLAGE,disposable_preview=True)

if __name__=="__main__":unittest.main()
