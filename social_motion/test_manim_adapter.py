import hashlib
import json
import unittest
import importlib.metadata
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import manim_adapter as a

SOURCE=hashlib.sha256(b"Original synthetic ratio fixture; no third-party media.").hexdigest()

def fixture(template="ratio_percent",profile="review_smoke",params=None):
    return {"schema":1,"scene_id":"ratio-smoke","template":template,"profile":profile,
            "source":{"kind":"original_template","rights":"original_no_external_asset","receipt_sha256":SOURCE},
            "params":({"a":3,"b":2} if params is None else params)}

def checked(o,**kwargs):
    raw=a.canonical(o)
    return a.validate(raw,expected_source_receipt_sha256=kwargs.get("source",SOURCE),
                    expected_manifest_sha256=kwargs.get("sha",a.digest(raw)),allow_smoke=kwargs.get("smoke",True))

class Tests(unittest.TestCase):
    def test_valid_exact(self):
        p=checked(fixture());self.assertEqual(a.answer(p),"60%");self.assertEqual(p.dimensions,(360,640,24,3))
        self.assertEqual(p.cue_frames,(("establish",0),("demonstrate",24),("reveal",48)))
    def test_other_profiles_and_templates(self):
        p=checked(fixture("speed_distance_time","native",{"metres":24,"seconds":6}),smoke=False)
        self.assertEqual(a.answer(p),"4 m/s");self.assertEqual(p.cue_frames[-1],("reveal",96))
        p=checked(fixture("client_api_db","native",{}),smoke=False);self.assertEqual(p.params,())
    def test_smoke_not_enabled(self):
        with self.assertRaises(a.Rejected):checked(fixture(),smoke=False)
    def test_extra_code_rejected(self):
        for field,val in [("python","exec('x')"),("font","/tmp/x"),("assets",["https://example.com"]),("width",9000),("command",["rm"])]:
            o=fixture();o[field]=val
            with self.assertRaises(a.Rejected):checked(o)
    def test_arbitrary_template_and_params_rejected(self):
        o=fixture("exec","native",{});self.assertRaises(a.Rejected,checked,o)
        for params in [{"a":True,"b":2},{"a":3,"b":2,"formula":"eval()"},{"a":1,"b":2},{"a":100,"b":2},{"a":12,"b":12}]:
            self.assertRaises(a.Rejected,checked,fixture(params=params))
    def test_source_and_manifest_pin(self):
        self.assertRaises(a.Rejected,checked,fixture(),source="0"*64)
        self.assertRaises(a.Rejected,checked,fixture(),sha="0"*64)
        o=fixture();o["source"]["rights"]="cc0" ;self.assertRaises(a.Rejected,checked,o)
    def test_paths_nonfinite_duplicate_and_bounded(self):
        o=fixture();o["scene_id"]="../../etc";self.assertRaises(a.Rejected,checked,o)
        for raw in [b'{"a":1,"a":2}',b'{"a":NaN}',b'x'*9000,b'{"a":{'+b'"x":{'*2000+b'}}']:
            self.assertRaises(a.Rejected,a.parse_json,raw)
    def test_missing_dependency_fail_closed(self):
        o=fixture();raw=a.canonical(o)
        with TemporaryDirectory() as d,patch("manim_adapter.importlib.metadata.version",side_effect=importlib.metadata.PackageNotFoundError):
            with self.assertRaisesRegex(a.Rejected,"not installed"):
                a.render_checked(raw,expected_source_receipt_sha256=SOURCE,expected_manifest_sha256=a.digest(raw),
                                 output_directory=Path(d),allow_smoke=True)
            self.assertEqual(list(Path(d).iterdir()),[])
    def test_unreviewed_version_fail_closed(self):
        o=fixture();raw=a.canonical(o)
        with TemporaryDirectory() as d,patch("manim_adapter.importlib.metadata.version",return_value="9.99"):
            with self.assertRaisesRegex(a.Rejected,"unreviewed"):
                a.render_checked(raw,expected_source_receipt_sha256=SOURCE,expected_manifest_sha256=a.digest(raw),
                                 output_directory=Path(d),allow_smoke=True)
    def test_canonical_order(self):
        o=fixture();p=checked(o);raw=json.dumps(o,indent=2).encode()
        self.assertEqual(a.validate(raw,expected_source_receipt_sha256=SOURCE,
                      expected_manifest_sha256=p.manifest_sha256,allow_smoke=True),p)
    def test_environment_secret_allowlist(self):
        o=fixture();p=checked(o)
        env=a.safe_env(Path("/tmp/example"),Path("/tmp/example/scene.json"),p)
        self.assertNotIn("GEMINI_API_KEY",env);self.assertNotIn("PYTHONPATH",env)
        self.assertEqual(env["JUSTMOCK_MANIM_SOURCE_SHA"],SOURCE)

if __name__=="__main__":unittest.main()
