import hashlib,copy,tempfile,unittest
from pathlib import Path
from cinematic_effects import VILLAGE,CLINICAL
from cinematic_materials import LocalImage,Surface,AB_EFFECTS,validate_surface,local_asset,validate_size,validate_ab_pair,validate_ab_review,apply_surface

class TestMaterials(unittest.TestCase):
    def test_role_specific_pbr_clinical_guard(self):
        self.assertEqual(validate_surface(VILLAGE,Surface("water",.08,0,1.333,1)).role,"water")
        self.assertEqual(validate_surface(VILLAGE,Surface("cloth",.75,0,translucency=.12)).role,"cloth")
        self.assertEqual(validate_surface(CLINICAL,Surface("neutral_prop",.6,0,normal_strength=.15)).role,"neutral_prop")
        for spec in (Surface("water",.5,0,1.333,1),Surface("water",.08,1,1.333,1),
                     Surface("wood",.6,1),Surface("stone",.6,0,translucency=.2),Surface("cloth",.6,0,translucency=.7)):
            with self.assertRaises(ValueError):validate_surface(VILLAGE,spec)
        for spec in (Surface("water",.08,0,1.333,1),Surface("cloth",.75,0,translucency=.12)):
            with self.assertRaises(ValueError):validate_surface(CLINICAL,spec)
    def test_local_only_rights_digest_and_path(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"own.png";p.write_bytes(b"synthetic placeholder only")
            digest=hashlib.sha256(p.read_bytes()).hexdigest()
            valid=LocalImage("own.png",digest,"original-owned","synthetic local test",True,"OpenGL-tangent-positive-Y")
            self.assertEqual(local_asset(d,valid,"normal"),p.resolve())
            for a in (LocalImage("own.png","0"*64,"original-owned","test",True,"OpenGL-tangent-positive-Y"),
                      LocalImage("../own.png",digest,"original-owned","test",True,"OpenGL-tangent-positive-Y"),
                      LocalImage("https://example.org/map.png",digest,"cc0-verified","test",True,"OpenGL-tangent-positive-Y"),
                      LocalImage("own.png",digest,"unknown","test",True,"OpenGL-tangent-positive-Y"),
                      LocalImage("own.png",digest,"original-owned","test",False,"OpenGL-tangent-positive-Y"),
                      LocalImage("own.png",digest,"original-owned","test",True,"DirectX")):
                with self.assertRaises(ValueError):local_asset(d,a,"normal")
    def test_native_pixel_dimensions(self):
        self.assertTrue(validate_size("normal",2048,2048));self.assertTrue(validate_size("hdri",2048,1024))
        for args in (("normal",1024,1024),("normal",2048,1024),("hdri",2048,2048),("normal",8192,8192),("other",2048,2048)):
            with self.assertRaises(ValueError):validate_size(*args)
    def test_exact_one_effect_ab_and_no_false_ACES(self):
        base={"source_sha256":"a"*64,"camera_sha256":"b"*64,"frame":1,"native_size":[640,360],"seed":7,"settings":{k:False for k in AB_EFFECTS}}
        base["settings"]["tone_mapping"]="AgX"
        v=copy.deepcopy(base);v["settings"]["normal_maps"]=True
        self.assertTrue(validate_ab_pair("normal_maps",base,v))
        review={"effect":"normal_maps","same_native_size":True,"same_pose_and_source":True,"visual_reviewed":True,"factual_geometry_unchanged":True,"labels_clear":True,"no_new_artifacts":True,"original_or_licensed_assets":True,"baseline_frame_sha256":"0"*64,"variant_frame_sha256":"1"*64,"baseline_seconds":1.0,"variant_seconds":1.2}
        self.assertTrue(validate_ab_review("normal_maps",base,v,review))
        with self.assertRaises(ValueError):validate_ab_review("normal_maps",base,v,dict(review,labels_clear=False))
        v["settings"]["contact_shadows"]="fake"
        with self.assertRaises(ValueError):validate_ab_pair("normal_maps",base,v)
        v=copy.deepcopy(base);v["settings"]["tone_mapping"]="ACES"
        with self.assertRaises(ValueError):validate_ab_pair("tone_mapping",base,v)
    def test_no_approved_scene_material_mutation(self):
        with self.assertRaises(ValueError):apply_surface({},VILLAGE,None,0,Surface("wood",.6,0))

if __name__=="__main__":unittest.main()
