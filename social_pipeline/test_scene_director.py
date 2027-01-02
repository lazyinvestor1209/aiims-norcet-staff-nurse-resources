import hashlib
import unittest
from pathlib import Path
from social_pipeline.scene_director import make_plan, PlanError, canonical

def fixture(channel,topic,intent=None):
    # Synthetic source-bound fixture exercises the contract, not factual review.
    beats=[{"text":"क्या आपने ये सोचा है?", "fact_ids":[]},
           {"text":"Now look at this example.", "fact_ids":["f1"]},
           {"text":"ध्यान से देखिए, यही फर्क है।", "fact_ids":["f1"]},
           {"text":"याद रखना, दोस्तों को भेजो।", "fact_ids":[]}]
    return {"channel":channel,"topic":topic,"intent":intent,"source_id":"fixture-only",
            "duration_seconds":55,"facts":[{"id":"f1","text":"Synthetic verified detail for test only","url":"https://example.test/reference"}],
            "beats":beats,"approved_transcript_sha256":hashlib.sha256(" ".join(b["text"] for b in beats).encode()).hexdigest()}

class Scenes(unittest.TestCase):
    def test_distinct_contexts_and_scope(self):
        inputs=[("nursing","hand hygiene","clinical"),("nursing","heart blood flow","anatomy"),
                ("exams","Narmada river","map"),("exams","history empire","history"),
                ("exams","recruitment notice","recruitment"),("exams","profit percentage","quant"),
                ("space","moon","space"),("software","data pipeline","software"),("story","village horror","story"),
                ("exams","mechanism","science"),("exams","quiz question","quiz")]
        plans=[make_plan(fixture(c,t)) for c,t,i in inputs]
        self.assertEqual([p["intent"] for p in plans],[i for c,t,i in inputs])
        self.assertEqual(len({p["composition"]["setting"] for p in plans}),len(plans))
        self.assertTrue(all(p["adapter"]["status"]=="planning_only" for p in plans))
        self.assertTrue(all(p["shots"][2]["role"]=="reveal" for p in plans))
        self.assertIn("nurse and patient",plans[0]["shots"][0]["action"])
        self.assertIn("map",plans[2]["composition"]["setting"])
        self.assertNotIn("nurse",plans[2]["composition"]["setting"])
        self.assertIn("cutaway",plans[1]["composition"]["setting"])
        self.assertEqual(plans[-1]["shots"][1]["cue"]["kind"],"tick")
        self.assertTrue(any(x["usage"]=="planning-reference-only" for x in plans[2]["skill_evidence"]))
    def test_channel_specific_auto_routing(self):
        cases = [
            ("nursing","Identify this ECG image","quiz"),
            ("nursing","Heart anatomy MCQ","quiz"),
            ("nursing","इस उपकरण को पहचानो","quiz"),
            ("nursing","नर्सिंग प्रश्न","quiz"),
            ("nursing","Recruitment question: new vacancy","recruitment"),
            ("nursing","हृदय का रक्त संचार","anatomy"),
            ("software","Probability maths","quant"),
            ("software","गणित और औसत","quant"),
            ("software","Software architecture","software"),
            ("software","Everyday science: friction","science"),
            ("space","Everyday science: why a zipper works","science"),
            ("space","वाष्पीकरण कैसे होता है","science"),
            ("space","Solar system mechanism","space"),
            ("space","चंद्रमा की कक्षा","space"),
            ("space","Unknown specialized astronomy topic","space"),
        ]
        for channel, topic, expected in cases:
            with self.subTest(channel=channel,topic=topic):
                self.assertEqual(make_plan(fixture(channel,topic))["intent"],expected)
        plan=make_plan(fixture("nursing","Identify this ECG image"))
        self.assertEqual(plan["shots"][1]["cue"]["kind"],"tick")
        self.assertIn("identification view",plan["composition"]["setting"])
        self.assertIn("landmark",plan["shots"][2]["action"])
        self.assertEqual(make_plan(fixture("nursing","Heart quiz","anatomy"))["intent"],"anatomy")
    def test_exact_timing_unicode_deterministic(self):
        b=fixture("nursing","heart");p=make_plan(b)
        self.assertEqual(p,make_plan(b))
        self.assertEqual(" ".join(x["narration"] for x in p["shots"])," ".join(x["text"] for x in b["beats"]))
        self.assertEqual(p["shots"][0]["estimated_frame_start"],0)
        self.assertEqual(p["shots"][-1]["estimated_frame_end"],1650)
        for a,z in zip(p["shots"],p["shots"][1:]):
            self.assertEqual(a["estimated_frame_end"],z["estimated_frame_start"])
        self.assertEqual(len(p["plan_sha256"]),64)
        self.assertTrue(all(x["estimated_frame_end"]-x["estimated_frame_start"]>=60 for x in p["shots"]))
    def test_mismatched_pin_fact_scope(self):
        b=fixture("nursing","heart")
        b["beats"][0]["text"]="different"
        with self.assertRaises(PlanError):make_plan(b)
        b=fixture("nursing","heart");b["beats"][0]["fact_ids"]=["missing"]
        with self.assertRaises(PlanError):make_plan(b)
        with self.assertRaises(PlanError):make_plan(fixture("nursing","history","history"))
    def test_no_claimed_renderer_for_similar_topic(self):
        b=fixture("nursing","heart")
        b["source_id"]="nursing.gloves.hand-hygiene.moment2.v1"
        b["intent"]="clinical"
        self.assertEqual(make_plan(b)["adapter"]["status"],"planning_only")
    def test_pinned_candidate_uses_original_renderer_only(self):
        import json
        manifest=Path(__file__).resolve().parents[1]/"social_previews/nursing_glove_hygiene_evergreen/manifest.json"
        m=json.loads(manifest.read_text(encoding="utf-8"))
        refs=[["gloves"],["moment2","gloves"],["gloves","transition"],["transition"],["before_after","visible_soiling"]]
        b={"channel":"nursing","topic":"Hand hygiene","intent":"clinical","duration_seconds":55,
           "source_id":m["source_id"],"approved_transcript_sha256":m["transcript_sha256"],
           "facts":[{"id":k,"text":v,"url":m["official_url"]} for k,v in m["facts"].items()],
           "beats":[{"text":x["script"],"fact_ids":r} for x,r in zip(m["sections"],refs)]}
        p=make_plan(b)
        self.assertEqual(p["adapter"]["status"],"source_specific_candidate")
        self.assertEqual(p["adapter"]["candidate_module"],"social_previews.nursing_glove_hygiene_evergreen")
        self.assertIn("pinned scene/manifest",p["adapter"]["reason"])
    def test_skill_evidence(self):
        p=make_plan(fixture("exams","Narmada river"))
        self.assertTrue(all(x["verified"] for x in p["skill_evidence"]),p["warnings"])
        self.assertIsNotNone(p["render_brief"]["facts_only"])
    def test_missing_skill_is_warning_not_aesthetic_gate(self):
        p=make_plan(fixture("exams","Narmada river"),root=Path("/does-not-exist"))
        self.assertTrue(p["warnings"])
        self.assertEqual(len(p["shots"]),4)

if __name__=="__main__":
    unittest.main()
