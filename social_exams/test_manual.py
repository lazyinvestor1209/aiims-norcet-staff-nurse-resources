"""Manual publishing regression tests; never access Meta or live credentials."""
import datetime as dt
from pathlib import Path
from types import SimpleNamespace
import os
import unittest
from unittest.mock import Mock,patch
import publish as p
import manual_content as m
from bank import history_dates
from priority import eligible

def event(command,comment=123):
    return SimpleNamespace(command=command,key=f"2031-03-04-manual-exams-{comment}",
                           comment_id=comment,run_id="98765")

class ManualExamsTests(unittest.TestCase):
    def test_each_command_uses_fresh_reviewed_content_and_correct_format(self):
        used=[];stems=[]
        with patch.dict(os.environ,{"EXAMS_GEMINI_ENABLED":"false"},clear=True):
            for i,command in enumerate(m.COUNTS):
                with self.subTest(command=command):
                    e=event(command,i+1)
                    questions,media,caption,source=p.build_manual(e,used,stems)
                    self.assertEqual(len(questions),m.COUNTS[command])
                    self.assertTrue(all(eligible(q) and not q.revision_of for q in questions))
                    self.assertTrue(all(q.id not in used and q.fingerprint not in stems for q in questions))
                    self.assertEqual(len({q.id for q in questions}),len(questions))
                    if m.KINDS[command]=="carousel":
                        self.assertEqual(len(media),6)
                        self.assertTrue(all(im.size==(1080,1350) for im in media))
                    else:
                        self.assertEqual(media.kind,m.KINDS[command])
                        self.assertIn(media.seconds,(56,53))
                        if command=="quiz":
                            self.assertEqual(media.durations,[1]*15+[15]+[1]*15+[8])
                            self.assertNotEqual(questions[0].topic,questions[1].topic)
                            self.assertNotIn(questions[1].explanation,caption)
                            self.assertIn("Save this for your next revision",caption)
                        self.assertTrue(all(im.size==(1080,1920) for im in media.frames))
                    self.assertIn("@sarkaripe.exams",caption)
                    self.assertIn("www.justmockai.com",caption)
                    self.assertIn("#JustMockAI",caption)
                    if command=="visual":self.assertIn(questions[0].topic,m.DIAGRAMS)
                    used.extend(q.id for q in questions);stems.extend(q.fingerprint for q in questions)

    def test_manual_all_five_publish_paths_are_single_idempotent_and_independent(self):
        for i,command in enumerate(m.COUNTS):
            with self.subTest(command=command):
                data=p.fresh()
                data["slots"]["2031-03-04-0600"]={"status":"published"}
                state=Mock(data=data)
                api=Mock(verified_username=p.ACCOUNT);api.publish.return_value="12345";api.build.return_value="99"
                api.verified_permalink.return_value="https://www.instagram.com/p/Example/"
                hosted=Mock(ref="refs/heads/temporary",commit="f"*40)
                e=event(command,i+1)
                questions=m.select(command,e.key,[],[])
                with patch("bank.THREE_REELS_CUTOVER",dt.date(2099,1,1)),patch.object(p,"authorize_manual",return_value=e),patch.object(p,"configured_exams_user_id"),patch.object(p,"current_main"),patch.object(p,"State",return_value=state),patch.object(p.tempfile,"TemporaryDirectory",return_value=SimpleNamespace(name="/tmp/exams-manual-test",cleanup=lambda:None)),patch.object(p,"meta",return_value=api),patch.object(p,"verify_account",return_value="17841476010893269"),patch.object(p,"build_manual",return_value=(questions,[],"caption","reviewed_bank")),patch.object(p,"build") as scheduled,patch.object(p,"encode",return_value={"reel.mp4":"x","cover.jpg":"y"}),patch.object(p,"TemporaryMedia",return_value=hosted),patch.object(p,"TemporaryReelMedia",return_value=hosted),patch.object(p,"validate_public_images"),patch.object(p,"validate_public_reel"),patch.object(p,"build_reel",return_value="99"),patch.object(p,"verified_reel_permalink",return_value="https://www.instagram.com/reel/Example/"):
                    p.live(trigger="owner_manual",manual=True)
                    p.live(trigger="owner_manual",manual=True)
                    scheduled.assert_not_called()
                    api.publish.assert_called_once_with("17841476010893269","99")
                self.assertEqual(len(data["slots"]),2)
                self.assertEqual(data["slots"]["2031-03-04-0600"],{"status":"published"})
                entry=data["slots"][e.key]
                self.assertEqual((entry["status"],entry["trigger"],entry["content_type"],entry["comment_id"],entry["workflow_run"],entry["media_id"]),
                                 ("published","owner_manual",command,i+1,"98765","12345"))
                self.assertTrue(entry["permalink_verified"])
                self.assertEqual(entry["kind"],m.KINDS[command])
                self.assertEqual(len(data["used_ids"]),len(questions))
                self.assertEqual(history_dates({e.key:entry})[questions[0].id],dt.date(2031,3,4))

    def test_comment_changed_before_reservation_never_publishes(self):
        e=event("mcq");data=p.fresh();state=Mock(data=data)
        questions=m.select(e.command,e.key,[],[])
        with patch.object(p,"authorize_manual",side_effect=[e,ValueError("edited")]),patch.object(p,"configured_exams_user_id"),patch.object(p,"current_main"),patch.object(p,"State",return_value=state),patch.object(p.tempfile,"TemporaryDirectory",return_value=SimpleNamespace(name="/tmp/exams-manual-test",cleanup=lambda:None)),patch.object(p,"meta",return_value=Mock(verified_username=p.ACCOUNT)) as meta,patch.object(p,"verify_account",return_value="17841476010893269"),patch.object(p,"build_manual",return_value=(questions,[],"caption","reviewed_bank")),patch.object(p,"TemporaryMedia") as host:
            with self.assertRaisesRegex(ValueError,"edited"):p.live(trigger="owner_manual",manual=True)
            host.assert_not_called();state.save.assert_not_called();meta.return_value.publish.assert_not_called()
            self.assertEqual(data["slots"],{})

    def test_pre_intent_manual_failure_does_not_block_nominal_but_replay_stays_closed(self):
        e=event("mcq");data=p.fresh();state=Mock(data=data)
        questions=m.select(e.command,e.key,[],[])
        api=Mock(verified_username=p.ACCOUNT); hosted=Mock(ref="refs/heads/temporary",commit="f"*40)
        with patch.object(p,"authorize_manual",side_effect=[e,e,ValueError("edited"),e]),patch.object(p,"configured_exams_user_id"),patch.object(p,"current_main"),patch.object(p,"State",return_value=state),patch.object(p.tempfile,"TemporaryDirectory",return_value=SimpleNamespace(name="/tmp/exams-manual-test",cleanup=lambda:None)),patch.object(p,"meta",return_value=api),patch.object(p,"verify_account",return_value="17841476010893269"),patch.object(p,"build_manual",return_value=(questions,[],"caption","reviewed_bank")),patch.object(p,"TemporaryMedia",return_value=hosted),patch.object(p,"validate_public_images"):
            with self.assertRaisesRegex(ValueError,"edited"):p.live(trigger="owner_manual",manual=True)
            p.validate_state(data)
            entry=data["slots"][e.key]
            self.assertEqual(entry["status"],"failed_before_publish")
            self.assertNotIn("creation_id",entry)
            self.assertEqual(len(data["used_ids"]),len(questions))
            p.live(trigger="owner_manual",manual=True)
            api.publish.assert_not_called()
        # A subsequent nominal slot can progress to account verification,
        # and state validation permits only this exact type of safe failure.
        with patch.object(p,"authorize",return_value=("2031-03-04-0600",6)),patch.object(p,"configured_exams_user_id"),patch.object(p,"current_main"),patch.object(p,"State",return_value=state),patch.object(p.tempfile,"TemporaryDirectory",return_value=SimpleNamespace(name="/tmp/exams-manual-test",cleanup=lambda:None)),patch.object(p,"meta",side_effect=RuntimeError("nominal reached")) as meta:
            with self.assertRaisesRegex(RuntimeError,"nominal reached"):p.live()
            meta.assert_called_once()
        for change in ({"trigger":"schedule"},{"failure_stage":"unknown"},{"content_type":"other"},{"comment_id":999},{"workflow_run":"bad"},{"creation_id":"99"},{"media_id":"99"},{"permalink":"https://instagram.com/p/x/"},{"status":"publishing"}):
            with self.subTest(change=change):
                invalid=p.fresh();invalid["slots"][e.key]=dict(entry,**change)
                with self.assertRaises(RuntimeError):p.validate_state(invalid)
        scheduled=p.fresh();scheduled["slots"]["2031-03-04-0600"]=dict(entry)
        with self.assertRaises(RuntimeError):p.validate_state(scheduled)

    def test_ambiguous_after_durable_intent_stays_blocked(self):
        e=event("mcq");data=p.fresh();state=Mock(data=data)
        questions=m.select(e.command,e.key,[],[])
        api=Mock(verified_username=p.ACCOUNT);api.build.return_value="99"
        hosted=Mock(ref="refs/heads/temporary",commit="f"*40)
        with patch.object(p,"authorize_manual",side_effect=[e,e,e,ValueError("edited after intent")]),patch.object(p,"configured_exams_user_id"),patch.object(p,"current_main"),patch.object(p,"State",return_value=state),patch.object(p.tempfile,"TemporaryDirectory",return_value=SimpleNamespace(name="/tmp/exams-manual-test",cleanup=lambda:None)),patch.object(p,"meta",return_value=api),patch.object(p,"verify_account",return_value="17841476010893269"),patch.object(p,"build_manual",return_value=(questions,[],"caption","reviewed_bank")),patch.object(p,"TemporaryMedia",return_value=hosted),patch.object(p,"validate_public_images"):
            with self.assertRaisesRegex(ValueError,"edited after intent"):p.live(trigger="owner_manual",manual=True)
            api.publish.assert_not_called()
            self.assertEqual(data["slots"][e.key]["status"],"publishing")
            with self.assertRaises(RuntimeError):p.validate_state(data)

    def test_different_comment_id_does_not_alias_manual_key_ending_in_00(self):
        e=event("mcq",100)
        data=p.fresh();data["slots"][event("mcq",130).key]={"status":"published"}
        with patch.object(p,"authorize_manual",return_value=e),patch.object(p,"configured_exams_user_id"),patch.object(p,"current_main"),patch.object(p,"State",return_value=Mock(data=data)),patch.object(p.tempfile,"TemporaryDirectory",return_value=SimpleNamespace(name="/tmp/exams-manual-test",cleanup=lambda:None)),patch.object(p,"meta",side_effect=RuntimeError("expected")) as meta:
            with self.assertRaisesRegex(RuntimeError,"expected"):p.live(manual=True)
            meta.assert_called_once()

    def test_generic_manual_reels_held_before_live_verification_provider_or_state(self):
        before=dt.datetime(2027,1,1,23,59,tzinfo=p.TZ)
        after=before+dt.timedelta(minutes=2)
        for command in ("quiz","reel","mcq","concept","visual"):
            e=event(command)
            with patch.object(p,"main_context"),patch.dict(os.environ,{"EXAMS_IG_PUBLISH_ENABLED":"true","EXAMS_IG_TOKEN_SOURCE":"dedicated"},clear=True),patch.object(p,"manual_event",return_value=e),patch.object(p,"verify_live_manual") as verify,patch.object(p,"meta") as meta,patch.object(p,"State") as state:
                self.assertEqual(p.authorize_manual(before),e)
                verify.reset_mock()
                if command in ("quiz","reel"):
                    with self.assertRaisesRegex(ValueError,"EXAMS_GENERIC_MANUAL_REEL_HELD"):p.authorize_manual(after,initial=False)
                    verify.assert_not_called()
                    with self.assertRaisesRegex(ValueError,"EXAMS_GENERIC_MANUAL_REEL_HELD"):
                        p.authorize_manual(after)
                else:
                    self.assertEqual(p.authorize_manual(after),e)
                    verify.assert_called_once_with(e)
                meta.assert_not_called();state.assert_not_called()
    def test_manual_disabled_or_wrong_mode_before_meta(self):
        with patch.object(p,"main_context"),patch.object(p,"manual_event",return_value=None) as gate:
            with patch.dict(os.environ,{},clear=True),self.assertRaises(RuntimeError):p.authorize_manual(dt.datetime(2027,1,1,12,0,tzinfo=p.TZ))
            gate.assert_not_called()
            with patch.dict(os.environ,{"EXAMS_IG_PUBLISH_ENABLED":"true","EXAMS_IG_TOKEN_SOURCE":"dedicated"},clear=True),self.assertRaises(RuntimeError):p.authorize_manual(dt.datetime.now(p.TZ))

    def test_manual_live_comment_verification_is_required(self):
        e=event("concept")
        with patch.object(p,"main_context"),patch.dict(os.environ,{"EXAMS_IG_PUBLISH_ENABLED":"true","EXAMS_IG_TOKEN_SOURCE":"dedicated"},clear=True),patch.object(p,"manual_event",return_value=e),patch.object(p,"verify_live_manual",side_effect=ValueError("edited")) as live:
            with self.assertRaisesRegex(ValueError,"edited"):p.authorize_manual(dt.datetime.now(p.TZ))
            live.assert_called_once_with(e)

    def test_workflow_serializes_existing_and_manual_paths(self):
        workflow=(p.ROOT/".github/workflows/sarkaripe-exams-instagram.yml").read_text()
        self.assertIn("group: sarkaripe-exams-instagram-publisher",workflow)
        self.assertIn("queue: max",workflow)
        self.assertIn("cancel-in-progress: false",workflow)
        self.assertIn("social_exams/publish.py manual",workflow)
        self.assertIn("MANUAL_READ_TOKEN:",workflow)
        self.assertIn("issues: read",workflow)
        # Native crons cover exactly the date-effective future schedule; the historical\n        # cron map remains available to validate delayed recovery by nominal date.\n        import re\n        actual=re.findall(r"^\s*- cron: '([^']+)'\s*$",workflow,re.M)\n        expected=[cron for cron,hour in p.CRONS.items() if hour in p.THREE_REEL_SLOTS]\n        self.assertEqual(actual,expected)

if __name__=="__main__":unittest.main()
