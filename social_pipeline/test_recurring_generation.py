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
    m["transcript_sha256"]=r.g.sha_bytes(m["transcript"].encode())
    source=Source("nursing","nursing_concept",m["identity"],m["official_url"],self.now,None,tuple(facts),digest(facts),True)
    self.c=r.Candidate(source,m,lambda i,t:Image.new("RGB",(720,1280),(80+i,20,30)),{"official_facts_verified":True,"rights_verified":True,"source_identity":m["identity"],"no_news_absence_claim":True,"normalized_content_sha256":m["normalized_content_sha256"]})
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
    source={"account":"nursing","official_facts_verified":True,"rights_verified":True};v={"account":"nursing","actual_one_kore_call":True,"voice":"Kore","provider_response_validated_by_voice_client":True,"audio_sha256":"a"*64,"transcript_sha256":"b"*64}
    asr={"audio_sha256":"a"*64,"provider_transcript_sha256":"b"*64,"provider_receipt_sha256":"c"*64,"actual_asr_executed":True,"speech_presence_verified":True,"alignment_passed":False,"critical_fact_mismatch":False}
    media={"source_audio_sha256":"a"*64,"decoded_full":True,"video_sha256":"d"*64,"seconds":45,"native_dimensions":[720,1280],"quality_warnings":["ASR_PARTIAL","AESTHETIC_STYLE"]}
    q=r.reviewed_quality("nursing",source,v,"c"*64,asr,media)
    self.assertTrue(q["technical_review_passed"]);self.assertFalse(q["publication_authorized"]);self.assertIn("AESTHETIC_STYLE",q["warnings"])
    for bad in ({**asr,"critical_fact_mismatch":True},{**asr,"speech_presence_verified":False},{**asr,"provider_receipt_sha256":"f"*64}):
        with self.assertRaises(r.Held):r.reviewed_quality("nursing",source,v,"c"*64,bad,media)
if __name__=="__main__":unittest.main()
