"""Offline contract tests for the not-yet-activated native route builder."""
import importlib.util
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("native_study", HERE/"build-nursing-study-routes.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


class NativeStudyRoutes(unittest.TestCase):
    def test_python_javascript_exact_route_parity(self):
        samples = ["Chapters/", "Chapters/Nursing-Foundations/",
                   "Chapters/Nursing-Foundations/MCQs/",
                   "Chapters/Nursing-Foundations/MCQs/04B-Patient-Identification-and-Procedure-Safety-28-MCQs.md",
                   "Chapters/Example/Concepts/Éxample — हिन्दी.md",
                   "Chapters/Example/Concepts/example.md"]
        result = subprocess.check_output(["node","-e",
            "const r=require(process.argv[1]);console.log(JSON.stringify(JSON.parse(process.argv[2]).map(r.nativePath)))",
            str(HERE/"study-routes.js"), json.dumps(samples)],text=True)
        self.assertEqual(json.loads(result),[mod.native_path(path) for path in samples])
        self.assertEqual(len(set(json.loads(result))),len(samples))
        for bad in ("Chapters/../Evidence/", "Chapters/A//B.md", "Chapters/A/%2e", "Mock-Tests/B.md"):
            with self.assertRaises(ValueError): mod.native_path(bad)

    def test_short_mock_pilot_preserves_hash_and_source(self):
        sources = sorted(mod.SHORT_MOCK_ROUTES)
        result = subprocess.check_output(["node","-e",
            "const r=require(process.argv[1]);console.log(JSON.stringify(JSON.parse(process.argv[2]).map(r.preferredPath)))",
            str(HERE/"study-routes.js"), json.dumps(sources)],text=True)
        self.assertEqual(json.loads(result), [mod.preferred_path(source) for source in sources])
        self.assertEqual(len(set(json.loads(result))),5)
        with tempfile.TemporaryDirectory() as tmp:
            site=Path(tmp)
            source=sources[0]; old=source.replace("-v2.md",".md")
            for item in (source,old):
                target=site/"source-cache"/item
                target.parent.mkdir(parents=True,exist_ok=True)
                target.write_text("synthetic")
            catalog={"directories":{"Chapters/Anatomy-and-Physiology/Mock-Tests":[{"type":"file","path":item} for item in (source,old)]}}
            metrics={"chapters":[{"id":"Anatomy-and-Physiology","records":[{"path":source,"category":"mock","slots":120}]}],
                     "resources":{source:{"type":"Mock test"}}}
            (site/"study-metrics.json").write_text(json.dumps(metrics))
            routes=mod.plan_routes(site,catalog)
            self.assertEqual(routes[mod.native_path(source)],source)
            self.assertEqual(routes[mod.preferred_path(source)],source)
            self.assertEqual(routes[mod.native_path(old)],old)
            self.assertEqual(mod.preferred_path(old),mod.native_path(old))
            self.assertFalse(mod.exact_native_binding(mod.preferred_path(source),old))
            self.assertFalse(mod.exact_native_binding(mod.preferred_path(source),sources[1]))
            shell='<html><head><script src="study-routes.js"></script><script>SarkariPeStudyRoutes.nativeSourceFromDocument(new URL(location.href),document)</script></head><body></body></html>'
            for route in (mod.native_path(source),mod.preferred_path(source)):
                rendered=mod.render_shell(shell,route,source,mod.ORIGIN+"/nursing/anatomy-and-physiology/")
                self.assertIn('<meta name="nursing-native-source" content="'+source+'">',rendered)
                self.assertIn('<meta name="robots" content="noindex, follow">',rendered)
                self.assertIn('<base href="'+ "../"*len(route.strip("/").split("/")) +'">',rendered)
            metrics["resources"][source]["historical"]=True
            (site/"study-metrics.json").write_text(json.dumps(metrics))
            with self.assertRaisesRegex(ValueError,"not an exact active bank"):
                mod.plan_routes(site,catalog)
            with self.assertRaisesRegex(ValueError,"Held source"):
                mod.plan_routes(site,catalog,{source})

    def test_exact_catalog_inventory_and_held_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            site=Path(tmp)
            name="Chapters/Example/MCQs/Item.md"
            source=site/"source-cache"/name
            source.parent.mkdir(parents=True)
            source.write_text("synthetic")
            catalog={"directories":{
                "Chapters":[{"type":"dir","path":"Chapters/Example"}],
                "Chapters/Example":[{"type":"dir","path":"Chapters/Example/MCQs"}],
                "Chapters/Example/MCQs":[{"type":"file","path":name}],
            }}
            routes=mod.plan_routes(site,catalog)
            self.assertEqual(set(routes.values()),{"Chapters/","Chapters/Example/","Chapters/Example/MCQs/",name})
            with self.assertRaisesRegex(ValueError,"Held source"): mod.plan_routes(site,catalog,{name})
            (source.parent/"Unexpected.md").write_text("not in catalog")
            with self.assertRaisesRegex(ValueError,"snapshot diverge"): mod.plan_routes(site,catalog)
            (source.parent/"Unexpected.md").unlink()
            route=mod.native_path(name)
            shell='<html><head><script src="study-routes.js"></script><script>SarkariPeStudyRoutes.nativeSourceFromDocument(new URL(location.href),document)</script></head><body><a href="#main">Skip</a></body></html>'
            rendered=mod.render_shell(shell,route,name,mod.ORIGIN+"/nursing/example/")
            self.assertIn('<meta name="nursing-native-source" content="'+name+'">',rendered)
            self.assertIn('<meta name="robots" content="noindex, follow">',rendered)
            self.assertIn('href=".'+route+'#main"',rendered)
            self.assertIn('<base href="../../../../../">',rendered)
            self.assertIn('href="'+mod.ORIGIN+'/nursing/example/"',rendered)
            with self.assertRaisesRegex(ValueError,"does not support"): mod.render_shell("<html><head></head></html>",route,name,mod.ORIGIN+"/study-directory")
            with self.assertRaisesRegex(ValueError,"Unbound"): mod.render_shell(shell,route,"Chapters/Other/README.md",mod.ORIGIN+"/study-directory")


if __name__=="__main__": unittest.main()
