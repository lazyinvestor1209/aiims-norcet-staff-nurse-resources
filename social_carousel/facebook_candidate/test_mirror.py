import mirror_proof as mod
from mirror_proof import *
import copy
from datetime import datetime
from pathlib import Path
from unittest import TestCase,main
from unittest.mock import patch,Mock
from zoneinfo import ZoneInfo

P = Path
NOW=datetime(2026,12,29,18,4,tzinfo=TZ)
CFG=Config(True,True,"123","SarkariPe Nursing","456","2026-12-29")
CAPTION="Original educational revision post about care. Save this lesson for later."
LINK="https://www.instagram.com/p/example/"
HASH="a"*64
def ig():
    return {"slots":{"2026-12-29-18":{"status":"published","permalink_verified":True,
         "media_id":"789","permalink":LINK,"caption":CAPTION,"asset_sha256":{n:HASH for n in PHOTO_FILES}}}}
def media(proof):
    paths=tuple(P("/private")/n for n in PHOTO_FILES)
    return PreparedMedia("carousel",paths,proof.hashes,proof.hashes)

class TestMirror(TestCase):
    def setUp(self):
        self.proof=prove_instagram_slot(CFG,ig(),"2026-12-29-18",NOW)
        self.state={"version":1,"slots":{}}
        self.saved=[]
        self.adapter=Mock()
        self.adapter.me.return_value={"id":"123","name":"SarkariPe Nursing"}
        self.adapter.page.return_value={"id":"123","name":"SarkariPe Nursing","instagram_business_account":{"id":"456","username":"sarkaripe.nursing"}}
        self.adapter.recent.return_value={"complete":True,"items":[],"count_24h":0}
        self.adapter.upload_photo_unpublished.side_effect=iter(str(i) for i in range(1001,1007))
        self.adapter.publish_photo_post.return_value="123_999"
        self.adapter.verify_publication.return_value={"id":"123_999","page_id":"123","published":True,"kind":"carousel","permalink":"https://www.facebook.com/123/posts/999","photo_ids":[str(i) for i in range(1001,1007)]}
    def save(self,state):self.saved.append(copy.deepcopy(state))
    def run_mirror(self,adapter=None,cfg=CFG):
        with patch.object(mod,"digest",return_value=HASH):
            return mirror_candidate_only(cfg,self.proof,media(self.proof),self.state,self.save,adapter or self.adapter,NOW,lambda:self.proof)
    def test_default_off_wrong_native_and_unverified_ig(self):
        for cfg in (Config(),Config(True,False,"123","SarkariPe Nursing","456","2026-12-29"),Config("false",True,"123","SarkariPe Nursing","456","2026-12-29")):
            with self.assertRaises(MirrorBlocked):self.run_mirror(cfg=cfg)
        self.adapter.me.assert_not_called()
        for key,value in (("permalink_verified",False),("status","publishing"),("asset_sha256",{})):
            ledger=ig();ledger["slots"]["2026-12-29-18"][key]=value
            with self.assertRaises(MirrorBlocked):prove_instagram_slot(CFG,ledger,"2026-12-29-18",NOW)
    def test_historical_or_wrong_media_type_rejected(self):
        with self.assertRaises(MirrorBlocked):prove_instagram_slot(CFG,ig(),"2026-12-28-18",NOW)
        ledger=ig();ledger["slots"]["2026-12-29-18"]["permalink"]="https://www.instagram.com/reel/example/"
        with self.assertRaises(MirrorBlocked):prove_instagram_slot(CFG,ledger,"2026-12-29-18",NOW)
    def test_wrong_identity_cancelled_before_writes(self):
        self.adapter.page.return_value={"id":"123","name":"SarkariPe Nursing","instagram_business_account":{"id":"999","username":"wrong"}}
        with self.assertRaises(MirrorBlocked):self.run_mirror()
        self.adapter.upload_photo_unpublished.assert_not_called();self.assertEqual(self.saved,[])
    def test_native_or_manual_copy_and_incomplete_review_blocked(self):
        for items in ([{"message":CAPTION}],[{"message":"changed text","within_nominal_window":True}]):
            self.adapter.recent.return_value={"complete":True,"items":items}
            with self.assertRaises(MirrorBlocked):self.run_mirror()
        self.adapter.recent.return_value={"complete":False}
        with self.assertRaises(MirrorBlocked):self.run_mirror()
        self.adapter.upload_photo_unpublished.assert_not_called()
    def test_ordered_carousel_and_write_ahead_one_publish(self):
        def check(page,ids,caption):
            self.assertEqual(self.saved[-1]["slots"]["123:2026-12-29-18"]["status"],"publishing")
            self.assertEqual(tuple(ids),tuple(str(i) for i in range(1001,1007)))
            return "123_999"
        self.adapter.publish_photo_post.side_effect=check
        self.assertEqual(self.run_mirror(),"https://www.facebook.com/123/posts/999")
        self.assertEqual(self.saved[0]["slots"]["123:2026-12-29-18"]["status"],"reserved")
        self.assertEqual(self.saved[-1]["slots"]["123:2026-12-29-18"]["status"],"published")
        with self.assertRaises(MirrorBlocked):self.run_mirror()
        self.adapter.publish_photo_post.assert_called_once()
    def test_lost_publish_ack_never_retries(self):
        self.adapter.publish_photo_post.side_effect=TimeoutError("simulated")
        with self.assertRaises(TimeoutError):self.run_mirror()
        self.assertEqual(self.state["slots"]["123:2026-12-29-18"]["status"],"publishing")
        with self.assertRaises(MirrorBlocked):self.run_mirror()
        self.adapter.publish_photo_post.assert_called_once()
    def test_unverified_permalink_retains_blocker(self):
        self.adapter.verify_publication.return_value={"id":"wrong"}
        with self.assertRaises(MirrorBlocked):self.run_mirror()
        self.assertEqual(self.state["slots"]["123:2026-12-29-18"]["status"],"published_unverified")
        self.adapter.publish_photo_post.assert_called_once()
    def test_preintent_failure_occupied_no_automatic_retry(self):
        self.adapter.upload_photo_unpublished.side_effect=RuntimeError("simulated")
        with self.assertRaises(RuntimeError):self.run_mirror()
        self.assertEqual(self.state["slots"]["123:2026-12-29-18"]["status"],"failed_before_publish")
        with self.assertRaises(MirrorBlocked):self.run_mirror()
        self.adapter.publish_photo_post.assert_not_called()

class ReelTest(TestCase):
    def setUp(self):
        TestMirror.setUp(self)
        self.save=TestMirror.save.__get__(self,ReelTest)
        self.proof=Proof("reel-2026-12-29-22","reel","789","https://www.instagram.com/reel/example/",CAPTION,{"reel.mp4":HASH,"cover.jpg":HASH},NOW)
        self.adapter.create_reel_session.return_value={"video_id":"666","upload_url":"https://rupload.facebook.com/video-upload/v27.0/666"}
        self.adapter.verify_publication.return_value={"id":"666","page_id":"123","published":True,"kind":"reel","permalink":"https://www.facebook.com/reel/666"}
    def run_reel(self):
        prepared=PreparedMedia("reel",(Path("/private/facebook-reel.mp4"),),self.proof.hashes,{"facebook-reel.mp4":HASH},50)
        with patch.object(mod,"digest",return_value=HASH):
            return mirror_candidate_only(CFG,self.proof,prepared,self.state,self.save,self.adapter,NOW,lambda:self.proof)
    def test_reel_exact_one_publication(self):
        def check(page,vid,caption):
            self.assertEqual(self.saved[-1]["slots"]["123:reel-2026-12-29-22"]["status"],"publishing")
        self.adapter.publish_reel_once.side_effect=check
        self.assertEqual(self.run_reel(),"https://www.facebook.com/reel/666")
        with self.assertRaises(MirrorBlocked):self.run_reel()
        self.adapter.publish_reel_once.assert_called_once()
    def test_reel_host_and_quota_gate(self):
        self.adapter.create_reel_session.return_value={"video_id":"666","upload_url":"https://example.invalid/video-upload/v27.0/666"}
        with self.assertRaises(MirrorBlocked):self.run_reel()
        self.adapter.upload_reel_bytes.assert_not_called()
        self.state={"version":1,"slots":{}}
        self.adapter.recent.return_value={"complete":True,"items":[],"count_24h":30}
        with self.assertRaises(MirrorBlocked):self.run_reel()
        self.adapter.publish_reel_once.assert_not_called()

if __name__ == '__main__': main(verbosity=2)
