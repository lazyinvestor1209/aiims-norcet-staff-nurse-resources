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
 def test_outage_only_evergreen_choice(self):
    from types import SimpleNamespace
    from unittest.mock import Mock
    now=dt.datetime(2027,1,2,4,tzinfo=UTC)
    class CandidateError(RuntimeError):pass
    primary=SimpleNamespace(CandidateError=CandidateError,current_eligible=Mock(side_effect=CandidateError("IBPS_SOURCE_HTTP_403")))
    evergreen=SimpleNamespace(current_eligible=Mock(return_value={"category":"exam_concept"}))
    with patch("social_pipeline.generation_preview.importlib.import_module",side_effect=[primary,evergreen]):
        mod,source,attempts=select_runtime_candidate("exams",now,{"prior"})
        self.assertIs(mod,evergreen);self.assertEqual(attempts[0]["result"],"source_unavailable")
        self.assertEqual(attempts[1]["result"],"evergreen_due_to_unavailable");self.assertTrue(attempts[1]["no_news_absence_claim"])
        evergreen.current_eligible.assert_called_once_with(now,("prior",),correction_review_passed=True)
    for reason in ("IBPS_NEW_OFFICE_ASSISTANTS_NOTICE_REVIEW","IBPS_ALREADY_POSTED","IBPS_SOURCE_ROWS_MISSING_OR_CHANGED","IBPS_DATE_ONLY_NEWS_NOT_FRESH"):
        primary.current_eligible.side_effect=CandidateError(reason)
        with patch("social_pipeline.generation_preview.importlib.import_module",return_value=primary) as imp:
            with self.assertRaisesRegex(RuntimeError,reason):select_runtime_candidate("exams",now,set())
            imp.assert_called_once()
    primary.current_eligible.side_effect=RuntimeError("IBPS_SOURCE_HTTP_403")
    with patch("social_pipeline.generation_preview.importlib.import_module",return_value=primary) as imp:
        with self.assertRaisesRegex(RuntimeError,"IBPS_SOURCE_HTTP_403"):select_runtime_candidate("exams",now,set())
        imp.assert_called_once()
 def test_nursing_outage_exact_enum_handoff(self):
    from types import SimpleNamespace
    from unittest.mock import Mock
    class CandidateError(RuntimeError):pass
    reason="CRPF_LISTING_HTTP_503"
    primary=SimpleNamespace(CandidateError=CandidateError,current_eligible=Mock(side_effect=CandidateError(reason)))
    evergreen=SimpleNamespace(FRESH_UNAVAILABLE={reason},current_eligible=Mock(return_value={"category":"nursing_concept"}))
    now=dt.datetime(2027,1,2,4,tzinfo=UTC)
    with patch("social_pipeline.generation_preview.importlib.import_module",side_effect=[primary,evergreen]):
        select_runtime_candidate("nursing",now,set())
    evergreen.current_eligible.assert_called_once_with(now,(),correction_review_passed=True,fresh_research_failure=reason)
    evergreen.FRESH_UNAVAILABLE=set()
    with patch("social_pipeline.generation_preview.importlib.import_module",side_effect=[primary,evergreen]):
        with self.assertRaisesRegex(Held,"EVERGREEN_OUTAGE_REASON_NOT_ADMITTED"):select_runtime_candidate("nursing",now,set())
 def test_topic_alias_holds_and_known_distinct_geography(self):
    m={"identity":"rain","source_id":"r1","canonical_topic":"western-ghats-rain-shadow","topic_aliases":["western ghats rain shadow"]}
    with self.assertRaisesRegex(Held,"TOPIC_ALREADY_USED"):
        assert_topic_unused(m,{"slots":{"old":{"title":"Western Ghats rain shadow explained"}}},set())
    with self.assertRaisesRegex(Held,"HISTORICAL_TOPIC_ALIAS_REVIEW_REQUIRED"):
        assert_topic_unused(m,{"slots":{"old":{"topics":["Indian geography"]}}},set())
    assert_topic_unused(m,{"slots":{"2026-12-29-0001":{"topics":["Indian geography"],"questions":["gk-geography-7","gk-geography-8","gk-geography-9"]}}},set())
if __name__=="__main__":unittest.main()
