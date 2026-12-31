"""Offline tests for the fixed one-off recruitment carousel; never publish."""
import copy
import datetime as dt
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, Mock
from zoneinfo import ZoneInfo

import publisher as p
import nursing_brand as nursing
from dsssb_notice import prepare_notice, CAPTION, NOTICE, PDF, APPLY
from manual_publish_event import (DSSSB_NOTICE_COMMAND as COMMAND, DSSSB_NOTICE_KEY as KEY,
    manual_candidate, validate_manual, verify_live_manual, _API_ROOT)
from test_manual_publish_event import fixture

TZ=ZoneInfo("Asia/Kolkata")
NOW=dt.datetime(2026,12,31,8,35,tzinfo=TZ)

def oneoff(comment_id=777):
    payload,env=fixture("nursing","mcq",comment_id)
    stamp=(NOW-dt.timedelta(minutes=1)).astimezone(dt.timezone.utc).isoformat().replace("+00:00","Z")
    payload["comment"].update(body=COMMAND,created_at=stamp,updated_at=stamp)
    return payload,env

class DSSSBNoticeTest(unittest.TestCase):
    def test_fixed_oneoff_key_and_date_immutable(self):
        payload,env=oneoff()
        event=validate_manual("nursing",payload,NOW,env)
        self.assertEqual((event.key,event.command,event.kind),(KEY,COMMAND,"carousel"))
        second,env2=oneoff(778)
        self.assertEqual(validate_manual("nursing",second,NOW,env2).key,KEY)
        self.assertFalse(manual_candidate("exams",payload))
        invalid=copy.deepcopy(payload);invalid["issue"]["number"]=886
        self.assertFalse(manual_candidate("exams",invalid))
        for changed in (dict(env,GITHUB_RUN_ATTEMPT="2"),dict(env,GITHUB_REF="refs/heads/other"),dict(env,GITHUB_ACTOR_ID="1")):
            with self.assertRaises(ValueError): validate_manual("nursing",payload,NOW,changed)
        wrong=copy.deepcopy(payload);wrong["comment"]["body"]=COMMAND+" "
        self.assertFalse(manual_candidate("nursing",wrong))
        with self.assertRaises(ValueError): validate_manual("nursing",payload,NOW+dt.timedelta(minutes=31),env)
        nextday=copy.deepcopy(payload)
        stamp=(NOW+dt.timedelta(days=1)).astimezone(dt.timezone.utc).isoformat().replace("+00:00","Z")
        nextday["comment"].update(created_at=stamp,updated_at=stamp)
        with self.assertRaisesRegex(ValueError,"expired"):validate_manual("nursing",nextday,NOW+dt.timedelta(days=1),env)

    def test_current_live_comment_readback(self):
        payload,env=oneoff();event=validate_manual("nursing",payload,NOW,env)
        comment=dict(payload["comment"],issue_url=_API_ROOT+"/issues/800")
        with patch("manual_publish_event._read_manual_json",side_effect=[comment,payload["issue"]]):
            verify_live_manual(event,{"MANUAL_READ_TOKEN":"offline-fixture"})
        with patch("manual_publish_event._read_manual_json",side_effect=[dict(comment,body="mcq"),payload["issue"]]):
            with self.assertRaises(ValueError): verify_live_manual(event,{"MANUAL_READ_TOKEN":"offline-fixture"})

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
        ledger=p.fresh_state();ledger["slots"][KEY]={"status":"reserved",**meta}
        self.assertEqual(p.existing_slot(ledger,KEY),KEY)
        self.assertIsNone(p.existing_slot(ledger,"2026-12-31-07"))
        self.assertIsNone(p.existing_slot(ledger,"reel-2026-12-31-06"))
        self.assertFalse(p.unresolved_publication(ledger))
        ledger["slots"][KEY]["status"]="publishing"
        self.assertTrue(p.unresolved_publication(ledger))
        with self.assertRaises(ValueError):p.prepare_manual_carousel([],ledger,COMMAND,dt.date(2027,1,1))

    def test_repeat_comment_cannot_render_or_make_meta_call(self):
        payload,env=oneoff();event=validate_manual("nursing",payload,NOW,env)
        state=Mock();state.data=p.fresh_state()
        state.data["slots"][KEY]={"status":"published","media_id":"123","permalink_verified":True,
                                 "permalink":"https://www.instagram.com/p/example/"}
        with patch.dict("os.environ",env,clear=True),patch("sys.argv",["publisher.py"]),patch.object(p,"load_bank",return_value=[]),patch.object(p,"authorized_carousel",return_value=(KEY,COMMAND)),patch.object(p,"connected_meta") as meta,patch.object(p,"check_carousel_checkout"),patch.object(p,"State",return_value=state),patch.object(p,"test_confirmed",return_value=True),patch.object(p,"prepare_manual_carousel") as render:
            p.main()
            render.assert_not_called();meta.return_value.publish.assert_not_called()
        # Existing reserved or ambiguous key stays fail-closed, never retries.
        for status in ("reserved","publishing"):
            state.data["slots"][KEY]["status"]=status
            with patch.dict("os.environ",env,clear=True),patch("sys.argv",["publisher.py"]),patch.object(p,"load_bank",return_value=[]),patch.object(p,"authorized_carousel",return_value=(KEY,COMMAND)),patch.object(p,"connected_meta") as meta,patch.object(p,"check_carousel_checkout"),patch.object(p,"State",return_value=state),patch.object(p,"test_confirmed",return_value=True),patch.object(p,"prepare_manual_carousel") as render:
                with self.assertRaises(RuntimeError):p.main()
                render.assert_not_called();meta.return_value.publish.assert_not_called()

    def test_old_handle_never_renders_or_reserves(self):
        payload,env=oneoff();state=Mock();state.data=p.fresh_state()
        with patch.dict("os.environ",env,clear=True),patch("sys.argv",["publisher.py"]),patch.object(p,"load_bank",return_value=[]),patch.object(p,"authorized_carousel",return_value=(KEY,COMMAND)),patch.object(p,"connected_meta") as meta,patch.object(p,"check_carousel_checkout"),patch.object(p,"State",return_value=state),patch.object(p,"test_confirmed",return_value=True),patch.object(p,"verify_nursing_account",return_value="123"),patch.object(nursing,"current_username",return_value=nursing.LEGACY_USERNAME),patch.object(p,"prepare_manual_carousel") as render:
            with self.assertRaisesRegex(RuntimeError,"exact current Nursing handle"):p.main()
            render.assert_not_called();state.save.assert_not_called();meta.return_value.publish.assert_not_called()

if __name__=="__main__":unittest.main()
