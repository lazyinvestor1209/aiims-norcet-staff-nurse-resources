"""Offline identity/completeness check for reviewed text-only upstream skill installation."""
import hashlib
import json
import unittest
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = Path(__file__).with_name("install_manifest.json")

def git_blob_sha(path):
    raw = path.read_bytes()
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\x00" + raw).hexdigest()

class InstallManifestTest(unittest.TestCase):
    def test_exact_upstream_blobs_and_no_runtime(self):
        obj = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(obj["schema"], 1)
        self.assertIs(obj["runtime_activation"], False)
        self.assertIs(obj["provider_calls"], False)
        seen = set()
        active = set()
        vendor = set()
        for pkg in obj["packages"]:
            self.assertRegex(pkg["commit"], r"^[0-9a-f]{40}$")
            self.assertEqual(pkg["license"], "MIT")
            for f in pkg["files"]:
                rel = PurePosixPath(f["path"])
                self.assertFalse(rel.is_absolute() or ".." in rel.parts)
                self.assertNotIn(rel, seen)
                seen.add(rel)
                self.assertTrue(rel.name in {"SKILL.md", "LICENSE"} or rel.suffix == ".md")
                path = ROOT.joinpath(*rel.parts)
                self.assertTrue(path.is_file() and not path.is_symlink())
                self.assertEqual(path.stat().st_mode & 0o111, 0)
                self.assertEqual(git_blob_sha(path), f["git_blob_sha"], f["path"])
                self.assertTrue(path.read_text(encoding="utf-8"))
                if rel.parts[:2] == (".agents", "skills"):
                    active.add(rel)
                else:
                    self.assertEqual(rel.parts[:3], ("social_motion", "vendor_skills", "lottiefiles-motion-design"))
                    vendor.add(rel)
        self.assertEqual(len(active), 16)
        self.assertEqual(len(vendor), 19)
        for name in ("art-director", "modeling", "materials", "lighting", "composition", "rendering", "review", "export"):
            folder = ROOT / ".agents" / "skills" / ("3d-" + name)
            self.assertEqual({p.name for p in folder.iterdir()}, {"SKILL.md", "LICENSE"})
            self.assertIn("MIT License", (folder / "LICENSE").read_text(encoding="utf-8"))
        vendor_dir = Path(__file__).with_name("lottiefiles-motion-design")
        self.assertEqual({PurePosixPath(p.relative_to(ROOT).as_posix()) for p in vendor_dir.rglob("*") if p.is_file()}, vendor)
        self.assertIn("MIT License", (vendor_dir / "LICENSE").read_text(encoding="utf-8"))

if __name__ == "__main__":
    unittest.main()
