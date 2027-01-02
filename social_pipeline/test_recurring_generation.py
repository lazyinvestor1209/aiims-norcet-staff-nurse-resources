import datetime as dt,tempfile,unittest
from dataclasses import replace
from pathlib import Path
from PIL import Image
from social_pipeline import recurring_generation as r
from social_pipeline.stage_machine import Source,digest,Held as StageHeld
class Tests(unittest.TestCase):
 def setUp(self):
    self.day=dt.date(2027,1,3);self.now=dt.datetime(2027,1,3,13,45,tzinfo=r.UTC)
    self.rel=r.Release("nursing",dt.datetime(2027,1,3,12,tzinfo=r.UTC),"a"*40,"b"*64,"c"*64,"d"*64,123)
    self.intent=r.Intent("nursing",self.day,19,r.REPO_ID,r.OWNER_ID,"nursing-reel",820,123,"a"*40,"b"*64,"c"*64,"d"*64,"e"*32,r.stable_id("nursing",self.day,19,"b"*64,"d"*64))
    sections=[{"script":"original fixture concept"},{"script":"fixture ending"}];facts=["fictional fixture fact only"]
    m={"account":"nursing","identity":"fixture-original","source_id":"fixture-source","source_reviewed":True,"official_url":"https://www.who.int/",
       "facts":facts,"normalized_content_sha256":digest(facts),"sections":sections,"scene_plan_sha256":digest(sections),
       "transcript":"original fixture concept fixture ending","rights":"original fixture; no third-party assets"}
    m["transcript_sha256"]=r.g.sha_bytes(m["transcript"].encode());m["caption"]="Fixture only; original synthetic";m["caption_sha256"]=r.g.sha_bytes(m["caption"].encode())
    source=Source("nursing","nursing_concept",m["identity"],m["official_url"],self.now,None,tuple(facts),digest(facts),True)
    self.c=r.Candidate(source,m,lambda i,t:Image.new("RGB",(720,1280),(80+i,20,30)),{"account":"nursing","source_id":m["source_id"],"official_facts_verified":True,"rights_verified":True,"source_identity":m["identity"],"no_news_absence_claim":True,"normalized_content_sha256":m["normalized_content_sha256"],"transcript_sha256":m["transcript_sha256"]})
    self.ledger={"used_ids":[],"slots":{}}
 def test_prospective_19_only_and_exact_identity(self):
    key,legacy=r.checked_intent(self.intent,self.rel,self.now)
    self.assertEqual(key,"nursing:2027-01-03:1900:nominal")
    self.assertEqual(legacy,"1471139370:nursing-reel:reel-2027-01-03-19")
    for i in (replace(self.intent,hour=20),replace(self.intent,hour=10),replace(self.intent,account="exams"),replace(self.intent,request_id="not-hex"),replace(self.intent,idempotency_key="other"),replace(self.intent,owner_id=2)):
        with self.assertRaises(r.Held):r.checked_intent(i,self.rel,self.now)
    old=replace(self.intent,hour=6,idempotency_key=r.stable_id("nursing",self.day,6,"b"*64,"d"*64))
    with self.assertRaisesRegex(r.Held,"PRE_CUTOVER"):r.checked_intent(old,self.rel,self.now)
    with self.assertRaisesRegex(r.Held,"NOT_DUE"):r.checked_intent(self.intent,self.rel,self.now-dt.timedelta(minutes=10))
 def test_real_stage_preparation_fixture_no_provider(self):
    with tempfile.TemporaryDirectory() as d:
        p=Path(d);summary=r.prepare_nominal(self.intent,self.rel,self.now,[self.c],self.ledger,p)
        self.assertEqual(summary["stage"],"voice_reserve");self.assertFalse(summary["publish_authorized"])
        self.assertTrue((p/"scene-1.png").is_file());before=r.g.sha_file(p/"scene-1.png")
        # A second identical slot cannot create a fresh attempt from scratch.
        again=r.prepare_nominal(self.intent,self.rel,self.now,[self.c],self.ledger,p)
        self.assertEqual(again["stage"],"voice_reserve");self.assertEqual(before,r.g.sha_file(p/"scene-1.png"))
        with self.assertRaisesRegex(r.Held,"NOMINAL_ALREADY_OCCUPIED"):r.prepare_nominal(self.intent,self.rel,self.now,[self.c],{"used_ids":[],"slots":{"reel-2027-01-03-19":{"status":"published"}}},p)
 def test_source_dedup_no_replay_or_unresolved(self):
    with self.assertRaises(StageHeld):r.choose_reviewed("nursing",self.now,[self.c],{"used_ids":["fixture-original"],"slots":{}})
    with self.assertRaisesRegex(r.Held,"RECONCILIATION"):r.choose_reviewed("nursing",self.now,[self.c],{"used_ids":[],"slots":{"old":{"status":"publishing"}}})
    with self.assertRaisesRegex(r.Held,"REVIEWED_MANIFEST"):r.choose_reviewed("nursing",self.now,[replace(self.c,manifest={**self.c.manifest,"transcript":"changed"})],self.ledger)
 def test_project_day_cap_counts_existing_reservations(self):
    w=r.ProjectWindow("nursing","a"*64,True,self.now.astimezone(r.PT).date(),("one-off-earlier","nominal-earlier"),True,3,True)
    self.assertTrue(r.check_project(w,"nursing",self.now))
    for x in (replace(w,attempt_refs=(*w.attempt_refs,"third")),replace(w,verified_complete=False),replace(w,attempt_refs=("same","same")),replace(w,free_tier_confirmed=False)):
        with self.assertRaises(r.Held):r.check_project(x,"nursing",self.now)
 def test_quality_partial_warning_not_cosmetic_hold(self):
    source={"account":"nursing","official_facts_verified":True,"rights_verified":True,"transcript_sha256":"b"*64};v={"account":"nursing","actual_one_kore_call":True,"voice":"Kore","provider_response_validated_by_voice_client":True,"audio_sha256":"a"*64,"transcript_sha256":"b"*64}
    asr={"audio_sha256":"a"*64,"provider_transcript_sha256":"b"*64,"provider_receipt_sha256":"c"*64,"actual_asr_executed":True,"speech_presence_verified":True,"alignment_passed":False,"critical_fact_mismatch":False}
    media={"source_audio_sha256":"a"*64,"decoded_full":True,"video_sha256":"d"*64,"seconds":45,"native_dimensions":[720,1280],"quality_warnings":["ASR_PARTIAL","AESTHETIC_STYLE"]}
    q=r.reviewed_quality("nursing",source,v,"c"*64,asr,media)
    self.assertTrue(q["technical_review_passed"]);self.assertFalse(q["publication_authorized"]);self.assertIn("AESTHETIC_STYLE",q["warnings"])
    for bad in ({**asr,"critical_fact_mismatch":True},{**asr,"speech_presence_verified":False},{**asr,"provider_receipt_sha256":"f"*64}):
        with self.assertRaises(r.Held):r.reviewed_quality("nursing",source,v,"c"*64,bad,media)
 def test_end_to_end_fixture_and_safe_retry(self):
    window=r.ProjectWindow("nursing","a"*64,True,self.now.astimezone(r.PT).date(),(),True,3,True)
    ports=FakePorts(transient_align=True)
    with tempfile.TemporaryDirectory() as d:
        p=Path(d);s=r.run_nominal_fixture(self.intent,self.rel,self.now,self.c,ports,window,p)
        self.assertEqual(s["state"]["stage"],"actual_asr");self.assertEqual(s["state"]["status"],"retry")
        self.assertEqual(ports.voice_calls,1);self.assertEqual(ports.send_calls,0)
        early=r.run_nominal_fixture(self.intent,self.rel,self.now,self.c,ports,window,p)
        self.assertEqual(early["state"]["status"],"retry");self.assertEqual(ports.align_calls,1)
        next_at=dt.datetime.fromtimestamp(s["state"]["next_at"]+1,r.UTC)
        done=r.run_nominal_fixture(self.intent,self.rel,next_at,self.c,ports,window,p)
        self.assertEqual(done["state"]["status"],"complete");self.assertFalse(done["publication_authorized"])
        self.assertFalse(done["actual_provider_called"]);self.assertFalse(done["actual_meta_called"])
        self.assertEqual(ports.voice_calls,1);self.assertEqual(ports.align_calls,2);self.assertEqual(ports.send_calls,1)
        self.assertEqual(ports.ledger()["slots"]["reel-2027-01-03-19"]["status"],"published")
        again=r.run_nominal_fixture(self.intent,self.rel,next_at,self.c,ports,window,p)
        self.assertEqual(again["state"]["status"],"complete");self.assertEqual(ports.send_calls,1)
 def test_ambiguous_publish_readonly_reconcile_no_resend(self):
    window=r.ProjectWindow("nursing","a"*64,True,self.now.astimezone(r.PT).date(),(),True,3,True)
    ports=FakePorts(ambiguous=True)
    with tempfile.TemporaryDirectory() as d:
        p=Path(d);s=r.run_nominal_fixture(self.intent,self.rel,self.now,self.c,ports,window,p)
        self.assertEqual(s["state"]["stage"],"publish_send");self.assertEqual(s["state"]["reason"],"UNKNOWN_META_POST")
        again=r.run_nominal_fixture(self.intent,self.rel,self.now,self.c,ports,window,p)
        self.assertEqual(again["state"]["status"],"held");self.assertEqual(ports.send_calls,1)
        r.reconcile_publish_fixture(self.intent,self.rel,self.now,ports,p)
        done=r.run_nominal_fixture(self.intent,self.rel,self.now,self.c,ports,window,p)
        self.assertEqual(done["state"]["status"],"complete");self.assertEqual(ports.send_calls,1);self.assertEqual(ports.voice_calls,1)
 def test_verified_id_mismatch(self):
    window=r.ProjectWindow("nursing","a"*64,True,self.now.astimezone(r.PT).date(),(),True,3,True)
    ports=FakePorts();old=ports.verify
    ports.verify=lambda plan,pr: old(plan,pr)|{"media_id":"5678"}
    with tempfile.TemporaryDirectory() as d:
        s=r.run_nominal_fixture(self.intent,self.rel,self.now,self.c,ports,window,Path(d))
        self.assertEqual(s["state"]["reason"],"VERIFIED_MEDIA_ID_MISMATCH");self.assertEqual(ports.send_calls,1);self.assertEqual(ports.ledger()["slots"],{})
 def test_after_send_malformed_or_transient_reconciles(self):
    window=r.ProjectWindow("nursing","a"*64,True,self.now.astimezone(r.PT).date(),(),True,3,True)
    for mode in ("malformed","transient"):
        ports=FakePorts();old=ports.publish
        def send(plan,p):
            accepted=old(plan,p)
            if mode=="transient":raise r.TransientRead()
            return {**accepted,"media_id":""}
        ports.publish=send
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);s=r.run_nominal_fixture(self.intent,self.rel,self.now,self.c,ports,window,p)
            self.assertEqual(s["state"]["reason"],"UNKNOWN_META_POST")
            r.reconcile_publish_fixture(self.intent,self.rel,self.now,ports,p)
            self.assertEqual(r.run_nominal_fixture(self.intent,self.rel,self.now,self.c,ports,window,p)["state"]["status"],"complete")
            self.assertEqual(ports.send_calls,1)
 def test_crash_after_acceptance_write_preserves_exact_effect(self):
    from unittest.mock import patch
    class RunnerLost(BaseException):pass
    window=r.ProjectWindow("nursing","a"*64,True,self.now.astimezone(r.PT).date(),(),True,3,True)
    ports=FakePorts();complete0=r.Store.complete
    def stop(store,claim,*args,**kwargs):
        if claim.stage=="publish_send":raise RunnerLost()
        return complete0(store,claim,*args,**kwargs)
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)
        with patch.object(r.Store,"complete",stop):
            with self.assertRaises(RunnerLost):
                r.run_nominal_fixture(self.intent,self.rel,self.now,self.c,ports,window,p)
        accepted=r.g.sha_file(p/"published-effect.json")
        later=self.now+dt.timedelta(minutes=3)
        s=r.run_nominal_fixture(self.intent,self.rel,later,self.c,ports,window,p)
        self.assertEqual(s["state"]["reason"],"UNKNOWN_PREVIOUS_EFFECT")
        r.reconcile_publish_fixture(self.intent,self.rel,later,ports,p)
        self.assertEqual(r.g.sha_file(p/"published-effect.json"),accepted)
        self.assertTrue((p/"reconciled-publish-confirmation.json").exists())
        self.assertEqual(r.run_nominal_fixture(self.intent,self.rel,later,self.c,ports,window,p)["state"]["status"],"complete")
        self.assertEqual(ports.send_calls,1)
 def test_reserved_project_day_rollover_no_voice(self):
    # Simulate crash immediately after a completed durable reservation by
    # interrupting claim for the next stage, then resume next Pacific day.
    from unittest.mock import patch
    window=r.ProjectWindow("nursing","a"*64,True,self.now.astimezone(r.PT).date(),(),True,3,True)
    ports=FakePorts();claim0=r.Store.claim
    def stop(store,key,owner,now,**kw):
        if store.summary(key)["stage"]=="voice_generate":raise RuntimeError("fixture runner stopped")
        return claim0(store,key,owner,now,**kw)
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)
        with patch.object(r.Store,"claim",stop):
            with self.assertRaisesRegex(RuntimeError,"fixture runner stopped"):
                r.run_nominal_fixture(self.intent,self.rel,self.now,self.c,ports,window,p)
        tomorrow=self.now+dt.timedelta(days=1);fresh=replace(window,provider_day=tomorrow.astimezone(r.PT).date())
        s=r.run_nominal_fixture(self.intent,self.rel,tomorrow,self.c,ports,fresh,p)
        self.assertEqual(s["state"]["reason"],"VOICE_RESERVED_PROJECT_DAY_DRIFT");self.assertEqual(ports.voice_calls,0)
class FakePorts:
    mode="offline-fixture"
    def __init__(self,transient_align=False,ambiguous=False):
        self.voice_calls=0;self.align_calls=0;self.send_calls=0;self.transient_align=transient_align;self.ambiguous=ambiguous;self.accepted=None;self._ledger={"used_ids":[],"slots":{}}
    def ledger(self):return self._ledger
    def reserve_voice(self,intent,m,window):
        return {"account":intent.account,"slot":r.slot(intent.account,intent.day,intent.hour),"contract_sha256":intent.contract_sha256,"transcript_sha256":m["transcript_sha256"],"project_sha256":window.project_sha256,"provider_day":window.provider_day.isoformat(),"calls":1,"status":"reserved-do-not-replay"}
    def voice(self,intent,m,v):
        self.voice_calls+=1
        return {"account":intent.account,"voice":"Kore","actual_one_kore_call":True,"provider_response_validated_by_voice_client":True,"audio_sha256":"a"*64,"transcript_sha256":m["transcript_sha256"]}
    def align(self,intent,m,vr,vh):
        self.align_calls+=1
        if self.transient_align and self.align_calls==1:raise r.TransientRead()
        return {"audio_sha256":vr["audio_sha256"],"provider_transcript_sha256":m["transcript_sha256"],"provider_receipt_sha256":vh,"actual_asr_executed":True,"speech_presence_verified":True,"alignment_passed":False,"critical_fact_mismatch":False}
    def render(self,intent,candidate,vr,a):
        return {"source_audio_sha256":vr["audio_sha256"],"mixed_audio_sha256":"b"*64,"decoded_full":True,"video_sha256":"d"*64,"seconds":45,"native_dimensions":[720,1280],"quality_warnings":["ASR_PARTIAL"]}
    def _base(self,plan):
        return {k:plan[k] for k in ("account","slot","contract_sha256","content_id","video_sha256","ai_disclosure")}|{"account_id":plan["expected_account_id"]}
    def reserve_publish(self,plan):
        return self._base(plan)|{"status":"reserved-do-not-replay","quota_verified":True,"account_verified":True,"plan_sha256":r.g.sha_bytes(r.g.json_bytes(plan))}
    def check_publish(self,plan):return True
    def publish(self,plan,p):
        self.send_calls+=1;self.accepted=self._base(plan)|{"status":"accepted","media_id":"1234"}
        if self.ambiguous:raise r.EffectUnknown()
        return self.accepted
    def verify(self,plan,pr):
        return pr|{"status":"published","verified_read_only":True,"permalink":"https://www.instagram.com/reel/fixture_only/"}
    def record_posted(self,plan,receipt):
        old=self._ledger["slots"].get(plan["ledger_key"])
        if old is not None and old!=receipt:raise r.Held("LEDGER_WRITE_DRIFT")
        self._ledger["slots"][plan["ledger_key"]]=receipt
        if plan["source_id"] not in self._ledger["used_ids"]:self._ledger["used_ids"].append(plan["source_id"])
    def reconcile_publish(self,plan):return self.verify(plan,self.accepted)
if __name__=="__main__":unittest.main()
