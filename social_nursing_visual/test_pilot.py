"""Credential-free offline tests. No calls to a publisher or external site."""
import copy
import io
import json
from pathlib import Path
import shutil
import subprocess
import unittest
from PIL import Image
from validate_pilot import (ROOT,validate,validate_preview,svg_guard,record_digest,
                            read_preview_payload)

class PilotTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest=json.loads((ROOT/"pilot.json").read_text(encoding="utf-8"))
        cls.assets={r["asset"]:(ROOT/r["asset"]).read_bytes() for r in cls.manifest["records"]}
        cls.preview=(ROOT/"preview.html").read_text(encoding="utf-8")
    def test_verified_source_key_asset_and_preview_pins(self):
        self.assertEqual(validate(self.manifest,self.assets.__getitem__),4)
        self.assertTrue(validate_preview(self.manifest,self.assets.__getitem__,self.preview))
        self.assertEqual({r["key"] for r in self.manifest["records"]},set("ABCD"))
    def test_recomputed_wrong_key_or_clinical_qualifier_cannot_bypass_review(self):
        wrong=copy.deepcopy(self.manifest);r=wrong["records"][0]
        r["key"]="A";r["answer"]=r["options"][0];r["record_sha256"]=record_digest(r)
        with self.assertRaises(ValueError):validate(wrong,self.assets.__getitem__)
        changed=copy.deepcopy(self.manifest);r=changed["records"][3]
        r["cue_hi"]=r["cue_hi"].replace("ventricles","atria");r["record_sha256"]=record_digest(r)
        with self.assertRaises(ValueError):validate(changed,self.assets.__getitem__)
    def test_graphic_mutation_and_active_or_hidden_content_rejected(self):
        for asset in self.assets:
            changed=dict(self.assets);changed[asset]+=b" "
            with self.assertRaises(ValueError):validate(self.manifest,changed.__getitem__)
        for addition in (b'<script>alert(1)</script>',b'<text x="10" y="10">Answer</text>',
                         b'<image href="https://example.invalid/x"/>',b'<!-- correct answer -->'):
            original=next(iter(self.assets.values()))
            with self.assertRaises(ValueError):svg_guard(original.replace(b"</svg>",addition+b"</svg>"))
    def test_visible_preview_data_cannot_drift_from_pinned_manifest(self):
        payload=read_preview_payload(self.preview)
        self.assertEqual(payload["manifest"],self.manifest)
        changed=self.preview.replace("Incentive spirometer","Incorrect instrument",1)
        with self.assertRaises(ValueError):validate_preview(self.manifest,self.assets.__getitem__,changed)
        with self.assertRaises(ValueError):validate_preview(self.manifest,self.assets.__getitem__,self.preview.replace('class="answer" hidden','class="answer"'))
    @unittest.skipUnless(shutil.which("inkscape"),"local offline rasterizer unavailable")
    def test_each_svg_rasterizes_exact_dimensions_and_nonblank_visual(self):
        for asset,svg in self.assets.items():
            p=subprocess.run(["inkscape","--pipe","--export-type=png","--export-filename=-","--export-width=800"],
                             input=svg,capture_output=True,check=True,timeout=25)
            with Image.open(io.BytesIO(p.stdout)) as im:
                self.assertEqual(im.size,(800,420),asset)
                # Diverse colors establish non-blank content, not medical accuracy.
                palette=im.convert("RGB").getcolors(maxcolors=800*420)
                self.assertGreater(len(palette),20,asset)

if __name__=="__main__":unittest.main()
