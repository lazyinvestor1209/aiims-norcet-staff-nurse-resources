"""Unit-only authorization and write-ahead tests; no network or real posts."""
import copy
import datetime as dt
import json
import os
from pathlib import Path
import unittest
from unittest.mock import patch,Mock,MagicMock

from publisher import fresh_state
from reel_test_event import validate,REPOSITORY,REPO_ID,OWNER_ID,OWNER_LOGIN,ISSUE,SLOT,COMMAND,TZ
import reel_test_publisher as p

NOW=dt.datetime(2026,12,28,8,15,tzinfo=dt.timezone.utc)
CREATED=NOW.isoformat().replace("+00:00","Z")
ENV={"GITHUB_EVENT_NAME":"issue_comment","GITHUB_REF":"refs/heads/main",
     "GITHUB_REPOSITORY":REPOSITORY,"GITHUB_RUN_ATTEMPT":"1"}

def event():
    return {"action":"created","repository":{"full_name":REPOSITORY,"id":REPO_ID,"fork":False,
                 "default_branch":"main","owner":{"id":OWNER_ID}},
            "issue":{"number":ISSUE,"locked":True,"state":"open"},
            "sender":{"id":OWNER_ID,"login":OWNER_LOGIN},
            "comment":{"id":12345,"user":{"id":OWNER_ID,"login":OWNER_LOGIN},
                       "author_association":"OWNER","body":COMMAND,"created_at":CREATED,"updated_at":CREATED}}

class ReelEventTests(unittest.TestCase):
    def test_exact_owner_command_only(self):
        self.assertEqual(validate(event(),NOW,ENV),12345)
    def test_event_competing_routes_rejected(self):
        for key,val in (("GITHUB_EVENT_NAME","workflow_dispatch"),("GITHUB_EVENT_NAME","pull_request"),
                        ("GITHUB_EVENT_NAME","schedule"),("GITHUB_EVENT_NAME","push"),
                        ("GITHUB_REF","refs/heads/other"),("GITHUB_REPOSITORY","other/repo"),
                        ("GITHUB_RUN_ATTEMPT","2")):
            with self.subTest(key=key,val=val),self.assertRaises(ValueError):
                validate(event(),NOW,{**ENV,key:val})
    def test_wrong_issue_actor_repo_edit_and_command_rejected(self):
        changes=[("action","edited"),("repository.fork",True),("repository.id",0),
                 ("repository.default_branch","dev"),("issue.number",800),("issue.locked",False),
                 ("issue.state","closed"),("issue.pull_request",{}),("sender.id",2),("sender.login","other"),
                 ("comment.user.id",5),("comment.user.login","other"),("comment.author_association","MEMBER"),
                 ("comment.id",True),("comment.body",COMMAND+" "),("comment.body","reel-test 2026-12-29"),
                 ("comment.updated_at","changed")]
        for path,val in changes:
            payload=event(); target=payload; parts=path.split(".")
            for key in parts[:-1]: target=target[key]
            target[parts[-1]]=val
            with self.subTest(path=path,val=val),self.assertRaises(ValueError): validate(payload,NOW,ENV)
    def test_timing_rejected(self):
        for now in (NOW-dt.timedelta(seconds=1),NOW+dt.timedelta(seconds=601),NOW+dt.timedelta(days=1)):
            with self.assertRaises(ValueError): validate(event(),now,ENV)

class SourceAndMetaTests(unittest.TestCase):
    def test_reviewed_source_and_duplicate_guard(self):
        q=p.checked_question(p.ROOT)
        self.assertEqual(q.difficulty,"Easy");self.assertEqual(q.letter,"D")
        self.assertIn("antibiotics",q.options[3])
        ledger=fresh_state();p.guard_unused(q,ledger,[])
        for key,value in (("used_ids",q.id),("used_stems",q.stem_hash),("used_stem_texts",p.normalized_stem(q.stem))):
            data=fresh_state();data[key].append(value)
            with self.subTest(key=key),self.assertRaises(RuntimeError): p.guard_unused(q,data,[])
    def test_preview_rejects_old_countdown_and_duration(self):
        q=p.checked_question(p.ROOT)
        metadata={"id":q.id,"stem":q.stem,"stem_hash":q.stem_hash,"source":p.SOURCE,
                  "source_blob":p.SOURCE_BLOB,"source_locator":"Q011","options":list(q.options),
                  "letter":q.letter,"difficulty":"Easy","reference":p.REFERENCE,
                  "explanation":"Antibiotics can disturb the body's normal bacterial balance, allowing Candida yeast to grow excessively. Do not stop prescribed antibiotics without clinical advice.",
                  "answer_reveal_seconds":12,"question_seconds":12,"duration_seconds":24,"answer_seconds":7,
                  "audio":"Original programmed soft tonal mallet/piano harmony, crisp accelerating ticks, short bright reveal/outro; no sampled music, noise or rain"}
        for timing in ({"answer_reveal_seconds":6},{"duration_seconds":18},{"audio":"old rain-like bed"}):
            with patch.object(Path,"read_text",return_value=json.dumps({**metadata,**timing})),patch.object(p,"verify_assets") as verify:
                with self.assertRaisesRegex(RuntimeError,"Rendered Reel evidence"):
                    p.verify_preview(p.ROOT,Path("preview"))
                verify.assert_not_called()

    def test_create_reel_not_publish(self):
        meta=Mock();meta.call.side_effect=[{"id":"123"},{"status_code":"FINISHED"}]
        urls={"reel.mp4":"https://example.invalid/reel.mp4","cover.jpg":"https://example.invalid/cover.jpg"}
        self.assertEqual(p.build_reel(meta,"9",urls,"caption"),"123")
        self.assertEqual(meta.call.call_args_list[0].args,
             ("9/media",{"media_type":"REELS","video_url":urls["reel.mp4"],"cover_url":urls["cover.jpg"],
                          "caption":"caption","share_to_feed":"true"},True))
        self.assertEqual(meta.call.call_count,2)
        meta.publish.assert_not_called()
    def test_verified_reel_requires_exact_owner_id_media_type_and_permalink(self):
        good={"id":"123","media_type":"VIDEO","media_product_type":"REELS",
              "owner":{"id":"9"},"username":"sarkaripe.nursing","permalink":"https://www.instagram.com/reel/AB_c-9/"}
        meta=Mock();meta.call.return_value=good
        self.assertEqual(p.verified_reel_permalink(meta,"9","123"),good["permalink"])
        for changed in ({"id":"999"},{"media_type":"CAROUSEL_ALBUM"},{"media_product_type":"FEED"},
                        {"owner":{"id":"8"}},{"username":"other"},{"permalink":"https://www.instagram.com/p/abc/"},
                        {"permalink":"https://instagram.com.evil/reel/abc/"}):
            meta=Mock();meta.call.return_value={**good,**changed}
            with self.subTest(changed=changed),self.assertRaises(RuntimeError):
                p.verified_reel_permalink(meta,"9","123")
        meta=Mock();meta.call.side_effect=[RuntimeError("Optional field unavailable"),{k:v for k,v in good.items() if k!="media_product_type"}]
        self.assertEqual(p.verified_reel_permalink(meta,"9","123"),good["permalink"])
        self.assertEqual(meta.call.call_count,2)

    def test_verified_reel_accepts_renamed_same_account(self):
        import nursing_brand as nursing
        id=nursing.ACCOUNT_ID
        good={"id":"123","media_type":"VIDEO","media_product_type":"REELS",
              "owner":{"id":id},"username":nursing.NEW_USERNAME,
              "permalink":"https://www.instagram.com/reel/AB_c-9/"}
        with patch.object(nursing,"_verified_username",nursing.NEW_USERNAME):
            meta=Mock();meta.call.return_value=good
            self.assertEqual(p.verified_reel_permalink(meta,id,"123"),good["permalink"])
            for changed in ({"username":nursing.LEGACY_USERNAME},{"owner":{"id":"456"}}):
                meta.call.return_value={**good,**changed}
                with self.assertRaises(RuntimeError):
                    p.verified_reel_permalink(meta,id,"123")

class StateStub:
    def __init__(self):
        self.data=fresh_state()
        self.data["test_slot"]="existing-bootstrap"
        self.data["slots"]["existing-bootstrap"]={"status":"published","test_verified":True,"permalink":"https://www.instagram.com/p/old/"}
        self.data["slots"]["2026-12-28-06"]={"status":"published","media_id":"42"}
        self.saved=[]
    def save(self,msg): self.saved.append(copy.deepcopy(self.data))
    def close(self): pass

class ReelWriteAheadTests(unittest.TestCase):
    def setUp(self):
        self.state=StateStub()
        self.q=p.checked_question(p.ROOT)
        self.meta=Mock()
        self.meta.verify.return_value="9"
        self.meta.publish.return_value="123"
        self.hosted=Mock()
        self.hosted.ref="refs/heads/sarkaripe-social-media/"+SLOT
        self.hosted.commit="a"*40
        self.hosted.urls.return_value={"reel.mp4":"https://example.invalid/reel.mp4","cover.jpg":"https://example.invalid/cover.jpg"}
        self.old=copy.deepcopy(self.state.data["slots"])
        patches={
            "require_event":Mock(return_value=12345),"check_checkout":Mock(),"State":Mock(return_value=self.state),
            "load_bank":Mock(return_value=[]),"verify_preview":Mock(return_value=(self.q,"caption",{"reel.mp4":"aa","cover.jpg":"bb"})),
            "connected_meta":Mock(return_value=self.meta),"TemporaryReelMedia":Mock(return_value=self.hosted),
            "verify_public_media":Mock(),"build_reel":Mock(return_value="456"),
            "verified_reel_permalink":Mock(return_value="https://www.instagram.com/reel/abc/")
        }
        for k,v in patches.items():
            patcher=patch.object(p,k,v);patcher.start();self.addCleanup(patcher.stop)
        temp=MagicMock();temp.return_value.__enter__.return_value="/synthetic/preview"
        patcher=patch.object(p.tempfile,"TemporaryDirectory",temp);patcher.start();self.addCleanup(patcher.stop)
        renderer=patch("reel_preview.render_reel");self.render=renderer.start();self.addCleanup(renderer.stop)
        pa=patch.dict(os.environ,{"IG_PUBLISH_ENABLED":"true"});pa.start();self.addCleanup(pa.stop)

    def test_durable_intent_then_one_publish_preserves_carousel_test(self):
        def publish(user,container):
            self.assertEqual((user,container),("9","456"))
            durable=self.state.saved[-1];self.assertEqual(durable["slots"][SLOT]["status"],"publishing")
            self.assertIn(self.q.id,durable["used_ids"])
            return "123"
        self.meta.publish.side_effect=publish
        p.publish_once(p.ROOT)
        self.meta.publish.assert_called_once()
        self.hosted.remove_confirmed.assert_called_once()
        self.assertTrue(self.state.data["slots"][SLOT]["permalink_verified"])
        self.assertEqual(self.state.data["test_slot"],"existing-bootstrap")
        for key,value in self.old.items(): self.assertEqual(self.state.data["slots"][key],value)
        p.publish_once(p.ROOT)
        self.meta.publish.assert_called_once()
        self.render.assert_called_once()

    def test_ambiguous_publish_remains_reserved_and_never_retries(self):
        self.meta.publish.side_effect=RuntimeError("Uncertain API outcome")
        with self.assertRaises(RuntimeError): p.publish_once(p.ROOT)
        self.assertEqual(self.state.data["slots"][SLOT]["status"],"publishing")
        self.hosted.remove_confirmed.assert_not_called()
        with self.assertRaises(RuntimeError): p.publish_once(p.ROOT)
        self.meta.publish.assert_called_once()

    def test_unverified_permalink_retains_media_and_never_republishes(self):
        p.verified_reel_permalink.side_effect=RuntimeError("Readback unavailable")
        with self.assertRaises(RuntimeError): p.publish_once(p.ROOT)
        self.assertEqual(self.state.data["slots"][SLOT]["status"],"published")
        self.assertFalse(self.state.data["slots"][SLOT]["permalink_verified"])
        self.hosted.remove_confirmed.assert_not_called()
        with self.assertRaises(RuntimeError): p.publish_once(p.ROOT)
        self.meta.publish.assert_called_once()

    def test_expired_command_before_publish_never_calls_meta_publish(self):
        p.require_event.side_effect=[12345,12345,ValueError("Expired")]
        with self.assertRaises(ValueError): p.publish_once(p.ROOT)
        self.assertEqual(self.state.data["slots"][SLOT]["status"],"failed_before_publish")
        self.assertEqual(self.state.data["slots"][SLOT]["media_ref"],self.hosted.ref)
        self.meta.publish.assert_not_called();self.hosted.remove_confirmed.assert_not_called()

    def test_known_pre_intent_failure_remains_occupied_without_ambiguity(self):
        p.build_reel.side_effect=RuntimeError("Container failed before publish")
        with self.assertRaises(RuntimeError): p.publish_once(p.ROOT)
        self.assertEqual(self.state.saved[-1]["slots"][SLOT]["status"],"failed_before_publish")
        self.assertIn(self.q.id,self.state.data["used_ids"])
        with self.assertRaises(RuntimeError): p.publish_once(p.ROOT)
        self.meta.publish.assert_not_called()
        self.render.assert_called_once()

    def test_uncertain_intent_write_is_never_marked_failed_before_publish(self):
        real_save=self.state.save
        def fail_intent(msg):
            if msg=="Record one-time Reel publish intent": raise RuntimeError("Uncertain durable write")
            real_save(msg)
        self.state.save=fail_intent
        with self.assertRaises(RuntimeError): p.publish_once(p.ROOT)
        self.assertEqual(self.state.data["slots"][SLOT]["status"],"publishing")
        self.assertNotIn("failed_before_publish",[x["slots"][SLOT]["status"] for x in self.state.saved])
        self.meta.publish.assert_not_called();self.hosted.remove_confirmed.assert_not_called()

    def test_wrong_account_before_renderer_and_changed_account_before_intent(self):
        self.meta.verify.side_effect=RuntimeError("Token is not for Nursing account")
        with self.assertRaises(RuntimeError): p.publish_once(p.ROOT)
        self.render.assert_not_called()
        self.assertNotIn(SLOT,self.state.data["slots"])
        self.meta.publish.assert_not_called()
        self.meta.verify.side_effect=["9","9",RuntimeError("username changed mid-run")]
        with self.assertRaises(RuntimeError): p.publish_once(p.ROOT)
        self.assertEqual(self.state.data["slots"][SLOT]["status"],"failed_before_publish")
        self.meta.publish.assert_not_called()
        self.assertNotIn("publishing",[x["slots"][SLOT]["status"] for x in self.state.saved])

    def test_pause_and_ambiguous_daily_slot_stop_before_renderer(self):
        with patch.dict(os.environ,{"IG_PUBLISH_ENABLED":"false"}): p.publish_once(p.ROOT)
        self.render.assert_not_called()
        self.state.data["slots"]["old-ambiguous"]={"status":"publishing"}
        with self.assertRaises(RuntimeError): p.publish_once(p.ROOT)
        self.render.assert_not_called();self.meta.publish.assert_not_called()

if __name__=="__main__":unittest.main()
