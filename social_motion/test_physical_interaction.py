import unittest
from dataclasses import replace
from physical_interaction import *

class Tests(unittest.TestCase):
    ground=Scope("fictional_village","decorative_snow",True,True)
    lantern=Scope("fictional_horror","lantern",True,True)
    def test_protected_fail_closed(self):
        for s in (replace(self.ground,scene="clinical"),replace(self.ground,target="geographic_dem"),
                  replace(self.ground,factual_geometry=True),replace(self.ground,protected_overlay=True),
                  replace(self.ground,disposable_preview=False),replace(self.ground,original_noncritical=False)):
            with self.assertRaises(ValueError):surface_height(s,Surface())
        with self.assertRaises(ValueError):swing_keys(replace(self.lantern,target="official_map"),Swing(8,1,.5))
    def test_ground_same_except_local_contact(self):
        b=surface_height(self.ground,Surface(roughness_m=.01))
        s=Surface(roughness_m=.01,traces=(Trace(0,0,0),))
        a=surface_height(self.ground,s)
        self.assertEqual(a,surface_height(self.ground,s))
        self.assertEqual(b[0][0],a[0][0])
        self.assertAlmostEqual(b[20][20]-a[20][20],.016,places=7)
        self.assertTrue(all(-.04<=x<=.01 for row in a for x in row))
        self.assertTrue(all(x<=y+1e-9 for ar,br in zip(a,b) for x,y in zip(ar,br)))
    def test_bounded_swing(self):
        s=Swing(12,.8,1.1,.4);k=swing_keys(self.lantern,s)
        self.assertEqual(k,swing_keys(self.lantern,s))
        self.assertEqual(len(k),151)
        self.assertEqual(k[12].angle_deg,0)
        self.assertTrue(all(abs(x.angle_deg)<=12 for x in k))
        self.assertGreater(max(abs(x.angle_deg) for x in k[15:60]),max(abs(x.angle_deg) for x in k[90:]))
        self.assertTrue(all(a.frame+1==b.frame and abs(b.angle_deg-a.angle_deg)<5 for a,b in zip(k,k[1:])))
    def test_budget_and_extent(self):
        for s in (Surface(points=82),Surface(traces=(Trace(.99,0,0),)),Surface(traces=(Trace(0,0,0),)*13),Surface(roughness_m=float("nan"))):
            with self.assertRaises(ValueError):surface_height(self.ground,s)
        with self.assertRaises(ValueError):swing_keys(self.lantern,Swing(40,1,1))
        with self.assertRaises(ValueError):swing_keys(self.lantern,Swing(8,1,1),Budget(seconds=8,sample_limit=100))
    def test_receipt_requires_real_review(self):
        kw=dict(baseline_seconds=2,variant_seconds=2.5,native_frames=3,changed_effects=("contact_traces",),
                verified_same_source=True,overlays_readable=True,actual_frame_reviewed=True)
        self.assertFalse(profile_receipt(**kw)["publish_authorized"])
        self.assertTrue(profile_receipt(**kw)["within_1_5x_preview_budget"])
        self.assertFalse(profile_receipt(**dict(kw,variant_seconds=4))["within_1_5x_preview_budget"])
        for changed in (dict(kw,actual_frame_reviewed=False),dict(kw,changed_effects=("contact_traces","surface_detail"))):
            with self.assertRaises(ValueError):profile_receipt(**changed)
if __name__=="__main__": unittest.main()
