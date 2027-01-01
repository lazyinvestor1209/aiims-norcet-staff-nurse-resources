"""Offline gate/render QA. Synthetic technical tone only, never a publishable video."""
import datetime as dt
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import wave
from social_previews import nursing_heart_preview as p

def fixture():
    owner={"id":p.OWNER_ID,"login":p.OWNER}
    stamp="2027-01-01T16:00:00Z"
    payload={"action":"created","repository":{"id":p.REPOSITORY_ID,"full_name":p.REPOSITORY,
         "default_branch":"main","owner":owner},"issue":{"number":p.ISSUE,"locked":True,"state":"open"},
         "sender":owner,"comment":{"id":p.PRIOR_COMMENT+1,"user":owner,"author_association":"OWNER","body":p.COMMAND,
            "created_at":stamp,"updated_at":stamp}}
    env={"GITHUB_EVENT_NAME":"issue_comment","GITHUB_REF":"refs/heads/main",
         "GITHUB_REPOSITORY":p.REPOSITORY,"GITHUB_REPOSITORY_ID":str(p.REPOSITORY_ID),
         "GITHUB_RUN_ATTEMPT":"1","GITHUB_ACTOR_ID":str(p.OWNER_ID),
         "GITHUB_WORKFLOW_REF":f"{p.REPOSITORY}/.github/workflows/{p.WORKFLOW}@refs/heads/main","GITHUB_RUN_ID":"99"}
    return payload,dt.datetime.fromisoformat("2027-01-01T16:05:00+00:00"),env

class Gate(unittest.TestCase):
    def test_exact_owner_and_date(self):
        payload,now,env=fixture()
        self.assertEqual(p.validate_event(payload,now,env),(p.PRIOR_COMMENT+1,"99","2027-01-01T16:00:00Z"))
        for bad in ("reel","approved-heart-preview-2027-01-01",p.COMMAND+" retry",p.PRIOR_COMMAND):
            with self.assertRaises(p.PreviewError):
                p.validate_event({**payload,"comment":{**payload["comment"],"body":bad}},now,env)
        with self.assertRaises(p.PreviewError):p.validate_event(payload,now+dt.timedelta(days=1),env)
        with self.assertRaises(p.PreviewError):p.validate_event(payload,now,{**env,"GITHUB_RUN_ATTEMPT":"2"})
    def test_live_gate_and_match(self):
        payload,now,env=fixture();event=p.validate_event(payload,now,env)
        comment={**payload["comment"],"issue_url":f"https://api.github.com/repos/{p.REPOSITORY}/issues/{p.ISSUE}"}
        p.validate_live(event,comment,payload["issue"])
        with self.assertRaises(p.PreviewError):p.validate_live(event,{**comment,"body":"reel"},payload["issue"])
        # Only fake key material; verify hash matching mechanism with injected synthetic suffix.
        import hashlib
        with patch.object(p,"PROJECT_BINDINGS",{hashlib.sha256(b"TEST").hexdigest():"test-only"}):
            self.assertEqual(p.match_project("synthetic-not-real-key-TEST"),"test-only")
        with self.assertRaises(p.PreviewError):p.match_project("synthetic-not-real-key-XXXX")
    def test_prior_failure_identity_and_zero_artifacts(self):
        prev={"id":p.PRIOR_RUN,"head_sha":p.PRIOR_HEAD,"event":"issue_comment","run_attempt":1,
              "status":"completed","conclusion":"failure","workflow_id":476880830,
              "display_title":f"Owner heart review command {p.PRIOR_COMMENT}","repository":{"id":p.REPOSITORY_ID}}
        job={"id":p.PRIOR_JOB,"run_id":p.PRIOR_RUN,"head_sha":p.PRIOR_HEAD,"run_attempt":1,
             "name":"preview","status":"completed","conclusion":"failure",
             "steps":[{"number":4,"conclusion":"success"},{"number":5,"conclusion":"failure",
             "name":"Owner authorized ONE Free Kore TTS and source-specific review render"},{"number":6,"conclusion":"success"}]}
        old={"id":p.PRIOR_COMMENT,"body":p.PRIOR_COMMAND,
             "issue_url":f"https://api.github.com/repos/{p.REPOSITORY}/issues/{p.ISSUE}",
             "created_at":"2027-01-01T16:00:00Z","updated_at":"2027-01-01T16:00:00Z",
             "user":{"id":p.OWNER_ID},"author_association":"OWNER"}
        endpoints={f"/actions/runs/{p.PRIOR_RUN}":prev,f"/actions/jobs/{p.PRIOR_JOB}":job,
                   f"/issues/comments/{p.PRIOR_COMMENT}":old,
                   f"/actions/runs/{p.PRIOR_RUN}/artifacts":{"total_count":0,"artifacts":[]}}
        def read(path,token):return endpoints[path]
        p.validate_prior_failure(read,"synthetic")
        for obj,k,new in ((prev,"run_attempt",2),(job,"head_sha","wrong"),(old,"body","reel"),
                          (endpoints[f"/actions/runs/{p.PRIOR_RUN}/artifacts"],"total_count",1)):
            original=obj[k];obj[k]=new
            with self.assertRaisesRegex(p.PreviewError,"PRIOR_FAILURE"):p.validate_prior_failure(read,"synthetic")
            obj[k]=original
    def test_reservation_preflight_rejects_occupied(self):
        event=(p.PRIOR_COMMENT+1,"99","2027-01-01T16:00:00Z")
        with patch.object(p,"authorize",return_value=event),patch.object(p,"current_main",return_value="a"*40),patch.object(p,"git",return_value="existing"):
            with self.assertRaisesRegex(p.PreviewError,"OCCUPIED"):p.reserve_one(1,event,"default")
    def test_reservation_exact_create_only_and_no_retry(self):
        event=(p.PRIOR_COMMENT+1,"99","2027-01-01T16:00:00Z");calls=[]
        def fake(*args,stdin=None):
            calls.append(args)
            if args[0]=="ls-remote":
                return "" if len(calls)==1 else "d"*40+" "+p.RESERVATION_REF
            if args[0]=="hash-object":return "b"*40
            if args[0]=="mktree":return "c"*40
            if args[0]=="-c":return "d"*40
            if args[0]=="push":return ""
            raise AssertionError(args)
        with patch.object(p,"authorize",return_value=event),patch.object(p,"current_main",return_value="a"*40),patch.object(p,"git",side_effect=fake):
            self.assertTrue(p.reserve_one(1,event,"default"))
        pushes=[x for x in calls if x[0]=="push"]
        self.assertEqual(len(pushes),1)
        self.assertIn("--force-with-lease="+p.RESERVATION_REF+":",pushes[0])
    def test_duration_is_measured_not_fake_alignment(self):
        counts,hold=p.plan_duration(54.1)
        self.assertEqual(sum(counts),1623)
        self.assertEqual(hold,36)
        self.assertEqual(len(counts),5)
        self.assertRaises(p.PreviewError,p.plan_duration,40)
        self.assertRaises(p.PreviewError,p.plan_duration,59.9)

class Render(unittest.TestCase):
    def test_actual_hindi_motion_and_full_decoded_video(self):
        text,cards=p.preflight()
        self.assertEqual(len(cards),5)
        # 49.5 seconds of synthetic nonmusical test waveform. No provider, API
        # key or substitute narration; temp file only, never returned/published.
        buf=io.BytesIO()
        with wave.open(buf,"wb") as w:
            w.setnchannels(1);w.setsampwidth(2);w.setframerate(24000)
            pulse=(bytes((0,8))*30+bytes((0,248))*30)
            w.writeframes(pulse*(int(49.5*24000)//60))
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp);r=p.artifact_render(buf.getvalue(),cards,out)
            self.assertGreaterEqual(r["decoded_video_seconds"],50)
            self.assertLessEqual(r["decoded_video_seconds"],60)
            self.assertEqual(r["resolution"],[1080,1920])
            self.assertEqual(len(r["scene_intervals"]),5)
            self.assertEqual(r["status"],"REVIEW_ONLY_NOT_PUBLISHABLE_UNTIL_MANUAL_QA")
            self.assertTrue((out/"five-scenes-QA.jpg").exists())
