import math
import unittest
from dataclasses import replace
from cinematic_effects import VILLAGE, CLINICAL
from cinematic_shots import RECIPES,plan_shot,sequence_continuity,create_blender_camera

class TestShotGrammar(unittest.TestCase):
    def test_all_original_recipes_continuous(self):
        self.assertEqual(len(RECIPES),10)
        for k,r in RECIPES.items():
            kw={"focus_pair":(.6,4.0)} if k=="rack_focus" else {}
            keys=plan_shot(VILLAGE,k,(0,0,1.4),**kw)
            self.assertEqual(keys,plan_shot(VILLAGE,k,(0,0,1.4),**kw))
            self.assertEqual(len(keys),round(r.duration_s*24)+1)
            self.assertEqual(keys[0].lens_mm,keys[-1].lens_mm)
            self.assertAlmostEqual(keys[-1].t,r.duration_s)
            self.assertTrue(all(math.dist(a.pos,b.pos)*24<=VILLAGE.camera_max_m_s for a,b in zip(keys,keys[1:])))
    def test_camera_clearance_guard(self):
        with self.assertRaises(ValueError):plan_shot(VILLAGE,"low_establish",(0,0,.1))
        with self.assertRaises(ValueError):plan_shot(VILLAGE,"slow_reveal",(0,0,1.4),obstacles=[((.1,-2.5,1.0),(1.0,-1.5,2.5))])
        with self.assertRaises(ValueError):plan_shot(VILLAGE,"low_establish",(0,0,1.4),duration_s=.5)
    def test_focus_and_clinical_clear(self):
        with self.assertRaises(ValueError):plan_shot(VILLAGE,"rack_focus",(0,0,1.4))
        with self.assertRaises(ValueError):plan_shot(CLINICAL,"rack_focus",(0,0,1.4),focus_pair=(.6,4.))
        a=plan_shot(VILLAGE,"rack_focus",(0,0,1.4),focus_pair=(.6,4.))
        self.assertAlmostEqual(a[0].focus_m,.6);self.assertAlmostEqual(a[-1].focus_m,4.)
        self.assertEqual(a[0].pos,a[-1].pos)
    def test_action_axis_bridge_and_colour(self):
        def row(recipe,side,action="scene",warm=True):return {"recipe":recipe,"screen_side":side,"action_id":action,"motivated_cut":True,"warm_key_cool_fill":warm,"foreground_middle_background":True}
        a=row("over_shoulder",1);b=row("reaction_close",-1);c=row("macro_insert",0)
        with self.assertRaises(ValueError):sequence_continuity(VILLAGE,[a,b])
        self.assertTrue(sequence_continuity(VILLAGE,[a,c,b]))
        with self.assertRaises(ValueError):sequence_continuity(VILLAGE,[dict(a,foreground_middle_background=False)])
        with self.assertRaises(ValueError):sequence_continuity(CLINICAL,[a])
        self.assertTrue(sequence_continuity(CLINICAL,[row("reaction_close",1,warm=False)]))
    def test_no_unapproved_scene(self):
        with self.assertRaises(ValueError):create_blender_camera({},VILLAGE,[],disposable_preview=False)
    def test_compiler_rejects_raw_or_forged_samples_before_blender(self):
        class Disposable(dict):pass
        scene=Disposable(justmockai_effects_disposable_preview=True)
        path=plan_shot(VILLAGE,"slow_reveal",(0,0,1.4))
        with self.assertRaises(ValueError):create_blender_camera(scene,VILLAGE,path.samples,disposable_preview=True)
        forged=replace(path,samples=(replace(path[0],pos=(99.,99.,99.)),*path.samples[1:]))
        with self.assertRaises(ValueError):create_blender_camera(scene,VILLAGE,forged,disposable_preview=True)
        forged_floor=replace(path,min_z=10.)
        with self.assertRaises(ValueError):create_blender_camera(scene,VILLAGE,forged_floor,disposable_preview=True)
        forged_box=replace(path,obstacles=(((.1,-2.5,1.0),(1.,-1.5,2.5)),))
        with self.assertRaises(ValueError):create_blender_camera(scene,VILLAGE,forged_box,disposable_preview=True)

if __name__=="__main__":unittest.main()
