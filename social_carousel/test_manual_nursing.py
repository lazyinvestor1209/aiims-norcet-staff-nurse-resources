"""Offline-only regression coverage for owner manual Nursing formats."""
import datetime as dt
import unittest
from unittest.mock import Mock, patch
import sys
from zoneinfo import ZoneInfo

from publisher import (ROOT, fresh_state, load_bank, prepare_manual_carousel,
                       authorized_carousel, existing_slot)
from daily_reel_event import validate

TZ=ZoneInfo("Asia/Kolkata")
NOW=dt.datetime(2031,5,2,3,17,tzinfo=TZ)
REPO="lazyinvestor1209/aiims-norcet-staff-nurse-resources"
OWNER={"id":360935507,"login":"lazyinvestor1209"}

def context(workflow):
    return {"GITHUB_EVENT_NAME":"issue_comment","GITHUB_REF":"refs/heads/main",
            "GITHUB_REPOSITORY":REPO,"GITHUB_REPOSITORY_ID":"1471139370",
            "GITHUB_REPOSITORY_OWNER_ID":"360935507","GITHUB_ACTOR_ID":"360935507",
            "GITHUB_ACTOR":"lazyinvestor1209","GITHUB_TRIGGERING_ACTOR":"lazyinvestor1209",
            "GITHUB_WORKFLOW_REF":REPO+"/.github/workflows/"+workflow+"@refs/heads/main",
            "GITHUB_RUN_ID":"11112222","GITHUB_RUN_ATTEMPT":"1"}

def event(command,now=NOW):
    created=now.astimezone(dt.timezone.utc).isoformat().replace("+00:00","Z")
    return {"action":"created","repository":{"id":1471139370,"full_name":REPO,
            "owner":OWNER,"fork":False,"default_branch":"main"},
            "issue":{"number":800,"locked":True,"state":"open"},
            "sender":OWNER,"comment":{"id":12345,"user":OWNER,"author_association":"OWNER",
            "body":command,"created_at":created,"updated_at":created}}

class ManualNursing(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bank=load_bank(ROOT)

    def test_mcq_concept_visual_approved_six_card_formats(self):
        ledger=fresh_state()
        for cmd,mode in (("mcq","practice"),("concept","concept"),("visual","image_concept")):
            with self.subTest(command=cmd):
                questions,images,caption,metadata,_=prepare_manual_carousel(self.bank,ledger,cmd,NOW.date())
                self.assertEqual(mode,metadata["content_mode"])
                self.assertEqual(6,len(images))
                self.assertTrue(all(im.size==(1080,1350) for im in images))
                self.assertTrue(len(caption)<=2200)
                if cmd=="mcq":
                    self.assertEqual(["Easy","Medium","Easy"],[q.difficulty for q in questions])
                else:
                    self.assertEqual([],questions)
                    self.assertNotIn("paired_question_id",metadata)
                ledger["slots"]["manual-"+cmd]={"status":"published",**metadata}
        self.assertIsNone(existing_slot(ledger,NOW.date().isoformat()+"-06"))

    def test_real_gate_routes_all_three_carousels(self):
        from manual_publish_event import validate_manual
        env=context("sarkaripe-instagram-carousels.yml")
        for i,cmd in enumerate(("mcq","concept","visual"),1):
            payload=event(cmd); payload["comment"]["id"]+=i
            manual=validate_manual("nursing",payload,NOW,env)
            self.assertEqual("carousel",manual.kind)
            self.assertEqual(cmd,manual.command)
            with patch.dict("os.environ",env,clear=True),patch("publisher.manual_event",return_value=manual),patch("publisher.verify_live_manual") as check:
                # Authorized gate checks the current remote comment before proceeding.
                self.assertEqual((manual.key,cmd),authorized_carousel(NOW))
                check.assert_called_once_with(manual)
            self.assertNotEqual(NOW.date().isoformat()+"-06",manual.key)

    def test_real_gate_routes_both_reels(self):
        env=context("sarkaripe-instagram-daily-reels.yml")
        historical=dt.datetime(2027,1,1,12,0,tzinfo=TZ)
        for cmd,h in (("quiz",6),("reel",20)):
            with self.assertRaisesRegex(ValueError,"NURSING_GENERIC_MANUAL_REEL_HELD"):
                validate(event(cmd),NOW,env)
            trigger=validate(event(cmd,historical),historical,env)
            self.assertEqual("manual",trigger.mode)
            self.assertEqual(h,trigger.hour)
            self.assertEqual(cmd,trigger.manual_command)
            self.assertTrue(trigger.slot.startswith("reel-"))
            self.assertNotEqual(f"reel-{historical.date()}-{h:02d}",trigger.slot)
            # The media-host key validator must accept the manual namespace before any Git work.
            from daily_reel_publisher import TemporaryDailyReelMedia
            with patch("daily_reel_publisher.run_git",side_effect=RuntimeError("offline sentinel")) as git:
                with self.assertRaisesRegex(RuntimeError,"offline sentinel"):
                    TemporaryDailyReelMedia(ROOT,ROOT,trigger.slot)
                git.assert_called_once()

    def test_manual_replay_does_not_render_or_publish(self):
        import publisher as p
        import daily_reel_publisher as reels
        state=Mock()
        for command in ("mcq","concept","visual","quiz","reel"):
            if command in ("quiz","reel"):
                historical=dt.datetime(2027,1,1,12,0,tzinfo=TZ)
                trigger=validate(event(command,historical),historical,context("sarkaripe-instagram-daily-reels.yml"))
                state.data={"slots":{trigger.slot:{"status":"published","permalink_verified":True,
                                                   "permalink":"https://www.instagram.com/reel/preview/"}}}
                with patch.object(reels,"require_trigger",return_value=trigger),patch.object(reels,"paused",return_value=False),patch.object(reels,"connected_meta") as meta,patch.object(reels,"check_checkout"),patch.object(reels,"State",return_value=state),patch.object(reels,"reel_bootstrap_confirmed",return_value=True),patch.object(reels,"prepare_reel") as render:
                    reels.publish_daily(ROOT)
                    render.assert_not_called()
                    meta.return_value.publish.assert_not_called()
            else:
                from manual_publish_event import validate_manual
                manual=validate_manual("nursing",event(command),NOW,context("sarkaripe-instagram-carousels.yml"))
                state.data={"slots":{manual.key:{"status":"published","permalink_verified":True,
                                                  "permalink":"https://www.instagram.com/p/preview/"}}}
                with patch.dict("os.environ",context("sarkaripe-instagram-carousels.yml"),clear=True),patch.object(sys,"argv",["publisher.py"]),patch.object(p,"load_bank",return_value=[]),patch.object(p,"authorized_carousel",return_value=(manual.key,command)),patch.object(p,"connected_meta") as meta,patch.object(p,"check_carousel_checkout"),patch.object(p,"State",return_value=state),patch.object(p,"test_confirmed",return_value=True),patch.object(p,"unresolved_publication",return_value=False),patch.object(p,"prepare_manual_carousel") as render:
                    p.main()
                    render.assert_not_called()
                    meta.return_value.publish.assert_not_called()

    def test_known_manual_reservation_keeps_other_slots_eligible(self):
        from publisher import unresolved_publication
        state=fresh_state()
        manual="2031-05-02-manual-nursing-123"
        reel="reel-2031-05-02-manual-nursing-234"
        state["slots"][manual]={"status":"reserved"}
        state["slots"][reel]={"status":"failed_before_publish"}
        self.assertIsNotNone(existing_slot(state,manual))
        self.assertIsNotNone(existing_slot(state,reel))
        self.assertIsNone(existing_slot(state,"2031-05-02-06"))
        self.assertIsNone(existing_slot(state,"reel-2031-05-02-20"))
        self.assertFalse(unresolved_publication(state))
        state["slots"][manual]["status"]="publishing"
        self.assertTrue(unresolved_publication(state))

    def test_manual_carousel_edited_after_durable_intent_never_calls_meta(self):
        import publisher as p
        from manual_publish_event import validate_manual
        env=context("sarkaripe-instagram-carousels.yml")
        manual=validate_manual("nursing",event("concept"),NOW,env)
        selector=(manual.key,"concept")
        state=Mock();state.data=fresh_state()
        with patch.dict("os.environ",env,clear=True),patch.object(sys,"argv",["publisher.py"]),patch.object(p,"load_bank",return_value=[]),patch.object(p,"authorized_carousel",side_effect=[selector,selector,selector,ValueError("edited")]),patch.object(p,"manual_event",return_value=manual),patch.object(p,"connected_meta") as meta,patch.object(p,"check_carousel_checkout"),patch.object(p,"State",return_value=state),patch.object(p,"test_confirmed",return_value=True),patch.object(p,"verify_nursing_account",return_value="123"),patch.object(p,"prepare_manual_carousel",return_value=([],[],"caption",{},{})),patch.object(p,"TemporaryMedia") as hosted,patch.object(p,"validate_public_images"):
            hosted.return_value.ref="ref";hosted.return_value.commit="abc"
            meta.return_value.build.return_value="container"
            with self.assertRaisesRegex(ValueError,"edited"):
                p.main()
            self.assertEqual("publishing",state.data["slots"][manual.key]["status"])
            meta.return_value.publish.assert_not_called()

    def test_manual_bootstrap_and_date_effective_schedule(self):
        from publisher import CRONS,LEGACY_CRONS
        from daily_reel_event import CRONS as REELS,LEGACY_CRONS as OLD_REELS
        self.assertEqual({"30 0 * * *":6,"30 7 * * *":13,"30 12 * * *":18},LEGACY_CRONS)
        self.assertEqual({"30 1 * * *":7,"30 14 * * *":20,"30 16 * * *":22},OLD_REELS)
        self.assertEqual({"30 1 * * *":7,"30 7 * * *":13},CRONS)
        self.assertEqual({"30 0 * * *":6,"30 12 * * *":18,"30 14 * * *":20,"30 16 * * *":22},REELS)
        from publisher import THREE_REEL_CRONS
        from daily_reel_event import THREE_REEL_CRONS as CURRENT_REELS
        self.assertEqual({"30 4 * * *":10},THREE_REEL_CRONS)
        self.assertEqual({"30 0 * * *":6,"30 10 * * *":16,"30 14 * * *":20},CURRENT_REELS)
        for name in ("sarkaripe-instagram-carousels.yml","sarkaripe-instagram-daily-reels.yml"):
            workflow=(ROOT/".github/workflows"/name).read_text()
            self.assertIn("group: sarkaripe-instagram-publisher",workflow)
            self.assertIn("queue: max",workflow)
            self.assertIn("cancel-in-progress: false",workflow)

if __name__=="__main__": unittest.main()
