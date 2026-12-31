"""Offline tests for the fixed one-off recruitment carousel; never publish."""
import copy
import datetime as dt
import tempfile
import unittest
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch,Mock
from zoneinfo import ZoneInfo
import publisher as p
import nursing_brand as nursing
import dsssb_notice_publish as one
from dsssb_notice import prepare_notice,CAPTION,NOTICE,PDF,APPLY
from manual_publish_event import _API_ROOT,manual_candidate
from test_manual_publish_event import fixture

TZ=ZoneInfo("Asia/Kolkata")
NOW=dt.datetime(2026,12,31,8,35,tzinfo=TZ)

def oneoff(comment_id=777):
    payload,env=fixture("nursing","mcq",comment_id)
    stamp=(NOW-dt.timedelta(minutes=1)).astimezone(dt.timezone.utc).isoformat().replace("+00:00","Z")
    payload["comment"].update(body=one.COMMAND,created_at=stamp,updated_at=stamp)
    env["GITHUB_WORKFLOW_REF"]=f"{one.REPOSITORY}/.github/workflows/{one.WORKFLOW}@refs/heads/main"
    return payload,env

class DSSSBNoticeTest(unittest.TestCase):
    def test_read_only_gate_imports_under_stdlib_only_python(self):
        # -S disables site packages; the actual gate must not import renderers.
        script = "import sys;sys.path.insert(0, 'social_carousel');import dsssb_notice_publish;assert all(x not in sys.modules for x in ('PIL','publisher','dsssb_notice','nursing_brand'))"
        subprocess.run([sys.executable, '-S', '-c', script],cwd=p.ROOT,check=True,timeout=20)

    def test_exact_workflow_owner_date_no_general_command(self):
        payload,env=oneoff()
        event=one.validate_event(payload,NOW,env)
        self.assertEqual(event.comment_id,777)
        second,env2=oneoff(778)
        self.assertEqual(one.validate_event(second,NOW,env2).comment_id,778)
        self.assertFalse(manual_candidate("nursing",payload))
        self.assertFalse(manual_candidate("exams",payload))
        for changed in (dict(env,GITHUB_RUN_ATTEMPT="2"),dict(env,GITHUB_REF="refs/heads/other"),
                        dict(env,GITHUB_ACTOR_ID="1"),dict(env,GITHUB_WORKFLOW_REF=fixture("nursing","mcq")[1]["GITHUB_WORKFLOW_REF"])):
            with self.assertRaises(ValueError):one.validate_event(payload,NOW,changed)
        for key,value in (("body",one.COMMAND+" "),("updated_at","2026-12-31T00:00:00Z")):
            wrong=copy.deepcopy(payload);wrong["comment"][key]=value
            with self.assertRaises(ValueError):one.validate_event(wrong,NOW,env)
        wrong=copy.deepcopy(payload);wrong["issue"]["number"]=886
        with self.assertRaises(ValueError):one.validate_event(wrong,NOW,env)
        with self.assertRaises(ValueError):one.validate_event(payload,NOW+dt.timedelta(minutes=31),env)
        nextday=copy.deepcopy(payload)
        stamp=(NOW+dt.timedelta(days=1)).astimezone(dt.timezone.utc).isoformat().replace("+00:00","Z")
        nextday["comment"].update(created_at=stamp,updated_at=stamp)
        with self.assertRaisesRegex(ValueError,"expired"):one.validate_event(nextday,NOW+dt.timedelta(days=1),env)

    def test_current_live_comment_readback(self):
        payload,env=oneoff();event=one.validate_event(payload,NOW,env)
        comment=dict(payload["comment"],issue_url=_API_ROOT+"/issues/800")
        with patch.object(one,"_read_manual_json",side_effect=[comment,payload["issue"]]):
            one.verify_live(event,{"DSSSB_READ_TOKEN":"offline-fixture"})
        with patch.object(one,"_read_manual_json",side_effect=[dict(comment,body="mcq"),payload["issue"]]):
            with self.assertRaises(ValueError):one.verify_live(event,{"DSSSB_READ_TOKEN":"offline-fixture"})

    def test_exact_render_preview_source_and_no_nominal_slot(self):
        chosen,images,caption,meta,evidence=prepare_notice()
        self.assertEqual(chosen,[]); self.assertEqual(len(images),6)
        self.assertTrue(all(x.size==(1080,1350) and x.mode=="RGB" for x in images))
        self.assertEqual(meta["source_url"],NOTICE);self.assertEqual(meta["source_pdf"],PDF)
        self.assertFalse(meta["nominal_slot"]);self.assertEqual(caption,CAPTION)
        self.assertLessEqual(len(caption),2200);self.assertIn(APPLY,caption)
        for fact in ("1,355","UR 551","OBC 365","SC 203","ST 101","EWS 135","70/26",
                     "₹44,900","₹1,42,400","5 Feb 2027","7 Jan 2027","50 beds","200 MCQs","0.25"):
            self.assertIn(fact,caption)
        with tempfile.TemporaryDirectory() as tmp:
            paths=p.write_media(images,Path(tmp));self.assertEqual(len(paths),6)
        ledger=p.fresh_state();ledger["slots"][one.KEY]={"status":"reserved",**meta}
        self.assertEqual(p.existing_slot(ledger,one.KEY),one.KEY)
        self.assertIsNone(p.existing_slot(ledger,"2026-12-31-07"))
        self.assertIsNone(p.existing_slot(ledger,"reel-2026-12-31-06"))
        self.assertFalse(p.unresolved_publication(ledger))
        ledger["slots"][one.KEY]["status"]="publishing"
        self.assertTrue(p.unresolved_publication(ledger))

    def test_repeat_comment_cannot_render_or_make_meta_call(self):
        payload,env=oneoff();event=one.validate_event(payload,NOW,env)
        state=Mock();state.data=p.fresh_state()
        state.data["slots"][one.KEY]={"status":"published","media_id":"123","permalink_verified":True,
                                 "permalink":"https://www.instagram.com/p/example/"}
        with patch.object(one,"authorize",return_value=event),patch.object(p,"connected_meta") as meta,patch.object(p,"check_carousel_checkout"),patch.object(p,"State",return_value=state),patch.object(p,"test_confirmed",return_value=True),patch.object(one,"prepare_notice") as render:
            one.publish();render.assert_not_called();meta.return_value.publish.assert_not_called()
        for status in ("reserved","publishing"):
            state.data["slots"][one.KEY]["status"]=status
            with patch.object(one,"authorize",return_value=event),patch.object(p,"connected_meta") as meta,patch.object(p,"check_carousel_checkout"),patch.object(p,"State",return_value=state),patch.object(p,"test_confirmed",return_value=True),patch.object(one,"prepare_notice") as render:
                with self.assertRaises(RuntimeError):one.publish()
                render.assert_not_called();meta.return_value.publish.assert_not_called()

    def test_old_handle_never_renders_or_reserves(self):
        payload,env=oneoff();event=one.validate_event(payload,NOW,env);state=Mock();state.data=p.fresh_state()
        with patch.object(one,"authorize",return_value=event),patch.object(p,"connected_meta") as meta,patch.object(p,"check_carousel_checkout"),patch.object(p,"State",return_value=state),patch.object(p,"test_confirmed",return_value=True),patch.object(p,"verify_nursing_account",return_value="123"),patch.object(nursing,"current_username",return_value=nursing.LEGACY_USERNAME),patch.object(one,"prepare_notice") as render:
            with self.assertRaisesRegex(RuntimeError,"exact current Nursing handle"):one.publish()
            render.assert_not_called();state.save.assert_not_called();meta.return_value.publish.assert_not_called()

    def test_durable_intent_before_only_publish_and_edited_after_intent_blocks(self):
        payload,env=oneoff();event=one.validate_event(payload,NOW,env);state=Mock();state.data=p.fresh_state()
        with patch.object(one,"authorize",side_effect=[event,event,event,ValueError("changed")]),patch.object(p,"connected_meta") as meta,patch.object(p,"check_carousel_checkout"),patch.object(p,"State",return_value=state),patch.object(p,"test_confirmed",return_value=True),patch.object(one,"verify_account",return_value="123"),patch.object(one,"prepare_notice",return_value=([],[],"caption",{},{})),patch.object(p,"TemporaryMedia") as hosted,patch.object(p,"validate_public_images"):
            hosted.return_value.ref="ref";hosted.return_value.commit="abc"
            meta.return_value.build.return_value="container"
            with self.assertRaisesRegex(ValueError,"changed"):one.publish()
            self.assertEqual(state.data["slots"][one.KEY]["status"],"publishing")
            meta.return_value.publish.assert_not_called()

if __name__=="__main__":unittest.main()
