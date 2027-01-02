"""Offline digest/inventory gate for the second text-only upstream skill batch."""
import hashlib
import json
import unittest
from pathlib import Path, PurePosixPath
ROOT = Path(__file__).resolve().parents[3]
BATCH = Path(__file__).parent

def git_blob(path):
    raw = path.read_bytes()
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\x00" + raw).hexdigest()

class ManifestTest(unittest.TestCase):
    def test_exact_original_text_and_no_executable(self):
        data=json.loads((BATCH/"install_manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(data["schema"],1)
        self.assertIs(data["provider_calls"],False)
        self.assertIs(data["runtime_activation"],False)
        seen=set()
        active=set()
        held=set()
        for pkg in data["packages"]:
            self.assertEqual(pkg["license"],"MIT")
            self.assertRegex(pkg["commit"],r"^[0-9a-f]{40}$")
            for f in pkg["files"]:
                rel=PurePosixPath(f["path"])
                self.assertFalse(rel.is_absolute() or ".." in rel.parts)
                self.assertNotIn(rel,seen)
                seen.add(rel)
                self.assertTrue(rel.name=="LICENSE" or rel.suffix==".md")
                p=ROOT.joinpath(*rel.parts)
                self.assertTrue(p.is_file() and not p.is_symlink())
                self.assertEqual(p.stat().st_mode & 0o111,0)
                self.assertEqual(git_blob(p),f["git_blob_sha"],str(rel))
                self.assertTrue(p.read_text(encoding="utf-8"))
                if rel.parts[:2]==(".agents","skills"):
                    active.add(rel)
                else:
                    self.assertEqual(rel.parts[:3],("social_motion","vendor_skills","batch2"))
                    held.add(rel)
        self.assertEqual(len(active),14)
        self.assertEqual(len(held),19)
        names=("animation-principles","motion-art-direction","shot-composition","beat-sync-editing")
        for name in names:
            folder=ROOT/".agents"/"skills"/name
            self.assertTrue((folder/"SKILL.md").exists())
            self.assertIn("MIT License",(folder/"LICENSE").read_text(encoding="utf-8"))
            self.assertEqual({PurePosixPath(p.relative_to(ROOT).as_posix()) for p in folder.rglob("*") if p.is_file()},{p for p in active if p.parts[2]==name})
        for name in ("claude-motion","iart-map-animation","manim"):
            folder=BATCH/name
            self.assertIn("MIT License",(folder/"LICENSE").read_text(encoding="utf-8"))
            self.assertEqual({PurePosixPath(p.relative_to(ROOT).as_posix()) for p in folder.rglob("*") if p.is_file()},{p for p in held if p.parts[3]==name})

if __name__=="__main__":
    unittest.main()
