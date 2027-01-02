import tempfile,unittest,json,datetime as dt
from pathlib import Path
from unittest.mock import patch
from social_pipeline.generation_preview import *
class RuntimeTests(unittest.TestCase):
 def test_separate_synthetic_chain(self):
    with tempfile.TemporaryDirectory() as d:
        out=Path(d)
        dry_run(out);p=json.loads((out/"fixture.json").read_text())
        self.assertEqual(p["simulated_stage_count"],len(STAGES))
        self.assertTrue(p["synthetic_fixture_only"])
        self.assertFalse(p["actual_voice"]);self.assertFalse(p["actual_asr"]);self.assertFalse(p["publish_authorized"])
 def test_provider_disabled_before_any_call(self):
    with patch("social_pipeline.generation_preview.VoiceClient") as client:
        with self.assertRaisesRegex(Held,"LIVE_PREVIEW_NOT_ADMITTED"):
            preview_one_call("exams",{},None,Path("."),api_key="synthetic",proof=None,reserve_calls=None,asr_model_dir="missing")
        client.assert_not_called()
 def test_ledger_read_ref_drift(self):
    token="synthetic"
    def obj(sha):return {"ref":"refs/heads/sarkaripe-exams-publisher-state","object":{"sha":sha}}
    data={"slots":{"published":{"content_id":"new-id"}},"used_ids":["old-id"]}
    with patch("social_pipeline.generation_preview.gh_get",side_effect=(obj("a"*40),data,obj("a"*40))):
        commit,used,_=read_ledger("exams",token);self.assertEqual(used,{"old-id","new-id"})
    with patch("social_pipeline.generation_preview.gh_get",side_effect=(obj("a"*40),data,obj("b"*40))):
        with self.assertRaisesRegex(Held,"ACCOUNT_LEDGER_DRIFT"):read_ledger("exams",token)
 def test_unreviewed_source_holds_before_fetch(self):
    with tempfile.TemporaryDirectory() as d,patch("social_pipeline.generation_preview.read_ledger") as ledger:
        with self.assertRaisesRegex(Held,"CORRECTION_REVIEW_REQUIRED"):
            source_preview("exams",dt.datetime.now(UTC),Path(d),"synthetic")
        ledger.assert_not_called()
 def test_pre_due_holds_before_import_or_fetch(self):
    now=dt.datetime(2027,1,2,3,49,59,tzinfo=UTC)
    with tempfile.TemporaryDirectory() as d,patch("social_pipeline.generation_preview.importlib.import_module") as imp,patch("social_pipeline.generation_preview.read_ledger") as ledger:
        # patch resolution itself imports modules before this assertion.
        imp.reset_mock()
        with self.assertRaisesRegex(Held,"SOURCE_PREVIEW_NOT_DUE_OR_EXPIRED"):
            source_preview("exams",now,Path(d),"synthetic",correction_review_passed=True)
        imp.assert_not_called();ledger.assert_not_called()
        self.assertFalse(list(Path(d).iterdir()))
    require_test_due(now+dt.timedelta(seconds=1))
    with self.assertRaisesRegex(Held,"SOURCE_PREVIEW_NOT_DUE_OR_EXPIRED"):
        require_test_due(now+dt.timedelta(days=1))
 def test_post_render_ledger_drift_holds(self):
    with patch("social_pipeline.generation_preview.read_ledger",return_value=("a"*40,{"x"},{})):
        require_unchanged_ledger("exams","t","a"*40,{"x"})
        with self.assertRaisesRegex(Held,"ACCOUNT_LEDGER_DRIFT_AFTER_RENDER"):
            require_unchanged_ledger("exams","t","b"*40,{"x"})
        with self.assertRaisesRegex(Held,"ACCOUNT_LEDGER_DRIFT_AFTER_RENDER"):
            require_unchanged_ledger("exams","t","a"*40,{"other"})
if __name__=="__main__":unittest.main()
