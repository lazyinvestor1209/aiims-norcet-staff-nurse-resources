"""Unit regression for immutable, byte-addressed assets (no live requests)."""
import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from asset_fingerprints import ALLOWED, AssetTags, ENTRIES, fingerprint_assets, verify_movable, native_ssc_entries

class AssetTests(unittest.TestCase):
    def fixture(self, root, payload=b"body { color: blue }"):
        root = Path(root)
        (root / "a.css").write_bytes(payload)
        (root / "a.js").write_bytes(b"window.ready = true;")
        (root / "media.js").write_text("import('./vendor/demo.mjs')")
        (root / "study-metrics.json").write_text('{"fresh":true}')
        for version, entry in enumerate(ENTRIES,1):
            (root / entry).write_text(f"""<!doctype html><html><head>
<link rel="stylesheet" href="./a.css?v={version}"><script defer src="a.js?v={version}"></script>
<script defer src="./media.js?v=3"></script><link rel="stylesheet" href="./vendor/unchanged.css">
</head><body><a href="./exams.html?exam=ssc&amp;progress=1">Continue</a></body></html>""")
        return root

    def test_same_bytes_shared_and_order_preserved(self):
        with TemporaryDirectory() as temp:
            root=self.fixture(temp)
            allowed=frozenset({"a.css","a.js"})
            original={e:(root/e).read_text() for e in ENTRIES}
            inventory=fingerprint_assets(root,allowed)
            self.assertEqual(len(inventory),2)
            for path,size in inventory.items():
                dest=root/path
                self.assertEqual(dest.stat().st_size,size)
                self.assertEqual(dest.read_bytes(),(root/dest.name).read_bytes())
                self.assertEqual(dest.parent.name,hashlib.sha256(dest.read_bytes()).hexdigest())
            declarations=[]
            for entry in ENTRIES:
                html=(root/entry).read_text()
                before=original[entry]
                a=AssetTags(before).refs
                b=AssetTags(html).refs
                self.assertEqual(len(a),len(b))
                for (_,_,prev),(_,_,new) in zip(a,b):
                    self.assertEqual(prev.split("?")[0].removeprefix("./").split("/")[-1],new.split("/")[-1].split("?")[0])
                self.assertEqual(a[2][2],b[2][2])
                self.assertEqual(a[3][2],b[3][2])
                # Reverse only generated refs and require byte-for-byte original markup.
                actual=html
                for (start,end,_),(_,_,prev) in reversed(list(zip(b,a))):
                    actual=actual[:start]+prev+actual[end:]
                self.assertEqual(actual,before)
                declarations.append([value for _,_,value in b[:2]])
            self.assertTrue(all(d==declarations[0] for d in declarations))
            self.assertEqual((root/"study-metrics.json").read_text(),'{"fresh":true}')
            self.assertEqual(fingerprint_assets(root,allowed),inventory)
            self.assertEqual((root/"media.js").read_text(),"import('./vendor/demo.mjs')")

    def test_exact_named_ssc_special_cache_routes_only(self):
        import json
        with TemporaryDirectory() as temp:
            root=Path(temp)
            mocks=[{"id":"mts-2025-cbe-new-year-2027","profileId":"mts-2025-cbe","seriesId":"mts-2025-cbe"},{"id":"cpo-2026-paper1-new-year-2027","profileId":"cpo-2026-paper1","seriesId":"cpo-2026-paper1"}]
            catalog={"schema":1,"exam":"ssc","chapters":[],"mocks":mocks}
            source=root/"ssc-catalog.json";source.write_text(json.dumps(catalog))
            paths=["ssc/index.html","ssc/mock-tests/index.html","ssc/mock-tests/saved/index.html"]
            for row in mocks:
                paths.extend(["ssc/mock-tests/"+row["profileId"]+"/index.html","ssc/mock-tests/"+row["id"]+"/index.html","ssc/mock-tests/"+row["id"]+"/result/index.html"])
            for entry in paths:
                target=root/entry;target.parent.mkdir(parents=True,exist_ok=True)
                base="../"*(len(Path(entry).parts)-1)
                robots='<meta name="robots" content="noindex, follow">' if entry.startswith("ssc/mock-tests/") and entry!="ssc/mock-tests/index.html" else ""
                target.write_text(f'<html><head><base href="{base}">{robots}</head></html>')
            self.assertEqual(set(native_ssc_entries(root)),set(paths))
            for wrong in [{"id":"mts-2025-cbe-new-year-2028"}, {"profileId":"cpo-2026-paper1","seriesId":"cpo-2026-paper1"}, {"id":"mts-2025-cbe-arbitrary"}]:
                catalog["mocks"][0]={**mocks[0],**wrong};source.write_text(json.dumps(catalog))
                with self.assertRaisesRegex(ValueError,"Invalid SSC private mock identity"):
                    native_ssc_entries(root)
                catalog["mocks"][0]={"id":"mts-2025-cbe-new-year-2027","profileId":"mts-2025-cbe","seriesId":"mts-2025-cbe"}
            source.write_text(json.dumps(catalog))
            bad=root/"ssc/mock-tests/mts-2025-cbe-new-year-2027/result/index.html"
            bad.write_text(bad.read_text().replace('<meta name="robots" content="noindex, follow">',''))
            with self.assertRaisesRegex(ValueError,"private mock route must remain noindex"):
                native_ssc_entries(root)

    def test_native_ssc_shell_reuses_exact_content_addressed_assets(self):
        with TemporaryDirectory() as temp:
            root=self.fixture(temp)
            (root/"ssc-catalog.json").write_text('{"schema":1,"exam":"ssc","chapters":[{"id":"quant-geometry"}],"mocks":[{"id":"cgl-2026-tier1-mock-01","profileId":"cgl-2026-tier1","seriesId":"cgl-2026-tier1"}]}')
            (root/"public-study.css").write_text("article { color: inherit }")
            shell=(root/"exams.html").read_text()
            entries=("ssc/index.html","ssc/mock-tests/index.html","ssc/mock-tests/saved/index.html","ssc/mock-tests/cgl-2026-tier1/index.html","ssc/mock-tests/cgl-2026-tier1-mock-01/index.html","ssc/mock-tests/cgl-2026-tier1-mock-01/result/index.html","ssc/chapters/quant-geometry/index.html")
            for entry in entries:
                dest=root/entry
                dest.parent.mkdir(parents=True,exist_ok=True)
                base="../"*(len(Path(entry).parts)-1)
                robots='<meta name="robots" content="noindex, follow">' if entry.startswith('ssc/mock-tests/') and entry!='ssc/mock-tests/index.html' else ''
                dest.write_text(shell.replace("<head>",f'<head><base href="{base}">').replace("</head>",robots+'<link rel="stylesheet" href="./public-study.css?v=2"></head>'))
            (root/"study-metrics.json").write_text('{"masterSeries":{"records":[{"profile":"norcet-mains-practice","number":4}]}}')
            norcet_entries=("norcet/mock-tests/index.html","norcet/mock-tests/mock-004/index.html","norcet/mock-tests/mock-004/result/index.html")
            master=(root/"master-series.html").read_text()
            for entry in norcet_entries:
                dest=root/entry;dest.parent.mkdir(parents=True,exist_ok=True)
                robots='<meta name="robots" content="noindex, follow">' if entry!='norcet/mock-tests/index.html' else ''
                dest.write_text(master.replace("<head>",'<head><base href="'+"../"*(len(Path(entry).parts)-1)+'">').replace("</head>",robots+'<link rel="stylesheet" href="./public-study.css?v=2"></head>'))
            native_route="/nursing/example/study/mcqs/bank-0123456789abcdef/"
            reader_entry=native_route.lstrip("/")+"index.html"
            reader=root/reader_entry;reader.parent.mkdir(parents=True)
            reader.write_text((root/"index.html").read_text().replace("<head>",'<head><base href="../../../../../"><meta name="nursing-native-source" content="Chapters/Example/MCQs/Bank.md"><meta name="robots" content="noindex, follow">'))
            (root/"native-nursing-study-routes.json").write_text('{"schema":1,"routes":{"'+native_route+'":"Chapters/Example/MCQs/Bank.md"}}')
            result=fingerprint_assets(root,frozenset({"a.css","a.js"}))
            self.assertEqual(len(result),3)
            shared=[v for _,_,v in AssetTags((root/"exams.html").read_text()).refs[:2]]
            for entry in entries:
                parsed=AssetTags((root/entry).read_text())
                self.assertEqual([v for _,_,v in parsed.refs[:2]],shared)
                self.assertTrue(parsed.refs[-1][2].startswith("./_static/"))
            for entry in norcet_entries:
                parsed=AssetTags((root/entry).read_text())
                self.assertEqual([v for _,_,v in parsed.refs[:2]],shared)
                self.assertTrue(parsed.refs[-1][2].startswith("./_static/"))
            rendered_reader=AssetTags(reader.read_text())
            self.assertEqual(rendered_reader.bases,["../../../../../"])
            self.assertEqual([value for _,_,value in rendered_reader.refs[:2]],shared)
            self.assertIn('name="nursing-native-source"',reader.read_text())
            self.assertIn('content="noindex, follow"',reader.read_text())
            self.assertEqual(fingerprint_assets(root,frozenset({"a.css","a.js"})),result)
            unowned=reader.parent.parent/"unowned-0123456789abcdef"/"index.html"
            unowned.parent.mkdir();unowned.write_text(reader.read_text())
            with self.assertRaisesRegex(ValueError,"Unexpected Nursing reader cache entries"):
                fingerprint_assets(root,frozenset({"a.css","a.js"}))
            unowned.unlink()
            broken=root/entries[-1]
            broken.write_text(broken.read_text().replace('<base href="../../../">','<base href="../">'))
            with self.assertRaisesRegex(ValueError,"Unexpected SSC cache entry base"):
                fingerprint_assets(root,frozenset({"a.css","a.js"}))

    def test_changed_release_has_different_url(self):
        with TemporaryDirectory() as a, TemporaryDirectory() as b:
            R=self.fixture(a);S=self.fixture(b,b"body { color: red }")
            allowed=frozenset({"a.css","a.js"})
            before=fingerprint_assets(R,allowed);after=fingerprint_assets(S,allowed)
            self.assertEqual(len(set(before)&set(after)),1)
            self.assertIn("a.js",next(iter(set(before)&set(after))))

    def test_exact_checkout_entries_and_asset_bytes(self):
        source=Path(__file__).resolve().parents[2]/"website"
        with TemporaryDirectory() as temp:
            root=Path(temp)
            for name in (*ENTRIES,*ALLOWED):
                (root/name).write_bytes((source/name).read_bytes())
            (root/"study-metrics.json").write_text('{"keep":"fresh"}')
            before={name:(root/name).read_bytes() for name in ALLOWED}
            originals={name:AssetTags((source/name).read_text()).refs for name in ENTRIES}
            result=fingerprint_assets(root)
            self.assertEqual(len(result),len(ALLOWED))
            same_files=[]
            for entry in ENTRIES:
                html=(root/entry).read_text()
                refs=AssetTags(html).refs
                self.assertEqual(len(refs),len(originals[entry]))
                matched={value.rsplit("/",1)[-1]:value for _,_,value in refs if value.startswith("./_static/")}
                for name,ref in matched.items():
                    asset=root/ref.removeprefix("./")
                    self.assertEqual(asset.read_bytes(),before[name])
                    self.assertEqual(asset.parent.name,hashlib.sha256(before[name]).hexdigest())
                self.assertIn("brand.css",matched)
                same_files.append(matched)
                # Exact reverse transformation proves the only changed bytes
                # are the allowlisted asset URL attribute values.
                restored=html
                for (start,end,_),(_,_,original) in reversed(list(zip(refs,originals[entry]))):
                    restored=restored[:start]+original+restored[end:]
                self.assertEqual(restored,(source/entry).read_text())
            for name in set(same_files[0])&set(same_files[1])&set(same_files[2]):
                self.assertEqual(len({row[name] for row in same_files}),1)
            for name,data in before.items():
                self.assertEqual((root/name).read_bytes(),data)
            self.assertEqual((root/"study-metrics.json").read_text(),'{"keep":"fresh"}')
            self.assertEqual(fingerprint_assets(root),result)

    def test_reject_new_or_unsafe_assets_and_namespace(self):
        with TemporaryDirectory() as temp:
            root=self.fixture(temp)
            with self.assertRaises(ValueError):
                fingerprint_assets(root,frozenset({"a.css"}))
            for name,raw in [("a.css",b"body{background:url(./image.png)}"),("a.css",b'@import "another.css";'),("a.js",b"import('./x.js')"),("a.js",b"new URL('./x',import.meta.url)")]:
                with self.assertRaises(ValueError):
                    verify_movable(name,raw)
            (root/"_static").mkdir()
            (root/"_static"/"unexpected.json").write_text("{}")
            with self.assertRaises(ValueError):
                fingerprint_assets(root,frozenset({"a.css","a.js"}))

if __name__ == "__main__":
    unittest.main()
