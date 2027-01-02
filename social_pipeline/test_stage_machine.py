import datetime as dt
from dataclasses import replace
import tempfile,unittest
from pathlib import Path
from stage_machine import *

class Tests(unittest.TestCase):
 def setUp(self):
    self.tmp=tempfile.TemporaryDirectory();self.path=Path(self.tmp.name)/"state.db"
    self.db=Store(self.path);self.now=dt.datetime(2027,1,2,4,0,tzinfo=UTC)
    self.key=slot("exams",dt.date(2027,1,2),6);self.db.start(self.key,self.now,contract_sha256="c"*64)
    facts=("official reviewed source fact",);self.source=Source("exams","banking","IBPS-original","https://www.ibps.in/index.php/rural-bank-xiv/",
        self.now,self.now-dt.timedelta(hours=22),facts,digest(list(facts)),True,True,80)
 def tearDown(self):self.db.close();self.tmp.cleanup()
 def route(self,db,key,mode="provider"):
    row=db.summary(key)
    if row["stage"] not in ("script_reserve","script"):return {}
    return {"script_admission":ScriptAdmission(key,"c"*64,self.source.identity,self.source.normalized_content_sha256,
        row["outputs"]["source_review"]["artifact_sha256"],mode,
        "f"*64 if mode=="local_template" else None,"e"*64 if mode=="local_template" else None,
        "1"*64 if mode=="provider" else None,"2"*64 if mode=="provider" else None,"a"*64 if mode=="provider" else None)}
 def claim(self,key=None,t=None,**kw):
    key=key or self.key
    if "script_admission" not in kw:kw.update(self.route(self.db,key))
    return self.db.claim(key,"runner",t or self.now,expected_contract_sha256="c"*64,**kw)
 def fill(self,until=None,key=None):
    key=key or self.key
    while True:
        stage=self.db.summary(key)["stage"]
        if stage==until or stage is None:return
        c=self.claim(key,side_effect_authorized=True)
        self.db.complete(c,self.now,"a"*64,source=self.source if stage=="source_review" else None,
            actual_review=True,effect_receipt="b"*64 if stage in SIDE_EFFECTS else None)
 def test_fresh_official_news_priority_and_dedup(self):
    c=replace(self.source,category="exam_concept",identity="earth",official_url="https://ncert.nic.in",published_at=None,
              facts=("new fact",),normalized_content_sha256=digest(["new fact"]),priority=100)
    self.assertIs(choose_source("exams",self.now,(c,self.source)),self.source)
    date_only=replace(self.source,published_at=None,published_date_ist=dt.date(2026,12,31))
    self.assertIs(choose_source("exams",self.now,(date_only,c)),date_only)
    with self.assertRaises(Held):choose_source("exams",self.now,(replace(date_only,published_date_ist=dt.date(2026,12,30)),))
    self.assertIs(choose_source("exams",self.now,(c,self.source),used_ids=(self.source.identity,)),c)
    for s in (replace(self.source,official_url="https://ibps.in.example.com"),replace(self.source,published_at=self.now-dt.timedelta(days=3)),
              replace(self.source,account="nursing"),replace(self.source,source_reviewed=False)):
        with self.assertRaises(Held):choose_source("exams",self.now,(s,))
 def test_exact_nominal_and_test_isolated(self):
    t=slot("exams",dt.date(2027,1,2),9,20,test=True)
    with self.assertRaises(Held):self.db.start(t,self.now,contract_sha256="c"*64)
    self.assertTrue(self.db.start(t,self.now,contract_sha256="c"*64,owner_authorized_test=True)["key"].endswith(":test"))
    self.assertEqual(self.db.start(self.key,self.now,contract_sha256="c"*64)["revision"],0)
    with self.assertRaisesRegex(Held,"CONTRACT_DRIFT"):self.db.start(self.key,self.now,contract_sha256="d"*64)
    with self.assertRaises(Held):self.db.start(slot("exams",dt.date(2027,1,2),16),self.now,contract_sha256="c"*64)
 def test_atomic_lease_and_stale_completion(self):
    c=self.claim(lease_seconds=10);other=Store(self.path)
    for forged in (replace(c,attempt=2),replace(c,content_id="forged"),replace(c,contract_sha256="d"*64)):
        with self.assertRaises(Held):self.db.complete(forged,self.now,"a"*64)
    try:
        with self.assertRaises(Held):other.claim(self.key,"second",self.now,expected_contract_sha256="c"*64)
        before=other.summary(self.key)
        with self.assertRaisesRegex(Held,"CONTRACT_DRIFT"):other.claim(self.key,"second",self.now+dt.timedelta(seconds=11),expected_contract_sha256="d"*64)
        self.assertEqual(other.summary(self.key),before)
        now=self.now+dt.timedelta(seconds=11)
        c2=other.claim(self.key,"second",now,expected_contract_sha256="c"*64)
        with self.assertRaises(Held):self.db.complete(c,now,"a"*64)
        self.assertEqual(other.complete(c2,now,"a"*64)["stage"],"source_review")
    finally:other.close()
 def test_read_safe_retry_and_dead_letter(self):
    c=self.claim()
    row=self.db.fail(c,self.now,"HTTP_503",transient=True,retry_after=17,quota_available=True)
    self.assertEqual(row["status"],"retry");self.assertEqual(row["next_at"],self.now.timestamp()+17)
    with self.assertRaises(Held):self.claim()
    now=self.now+dt.timedelta(seconds=18)
    c=self.claim(t=now)
    r=self.db.fail(c,now,"HTTP_429",transient=True,quota_available=False)
    self.assertTrue(r["notify"]);self.assertEqual(r["status"],"held")
 def test_crash_script_or_reservation_no_replay(self):
    for stage in ("script_reserve","script","voice_reserve","voice_generate","publish_reserve","publish_send"):
        path=Path(self.tmp.name)/(stage+".db");db=Store(path)
        try:
            db.start(self.key,self.now,contract_sha256="c"*64)
            while db.summary(self.key)["stage"]!=stage:
                c=db.claim(self.key,"runner",self.now,expected_contract_sha256="c"*64,side_effect_authorized=True,**self.route(db,self.key))
                db.complete(c,self.now,"a"*64,source=self.source if c.stage=="source_review" else None,
                            actual_review=True,effect_receipt="e"*64 if c.stage in SIDE_EFFECTS else None)
            c=db.claim(self.key,"runner",self.now,expected_contract_sha256="c"*64,lease_seconds=1,side_effect_authorized=True,**self.route(db,self.key))
            now=self.now+dt.timedelta(seconds=2)
            self.assertIsNone(db.claim(self.key,"restarted",now,expected_contract_sha256="c"*64,side_effect_authorized=True,**self.route(db,self.key)))
            r=db.summary(self.key);self.assertEqual(r["reason"],"UNKNOWN_PREVIOUS_EFFECT")
            with self.assertRaises(Held):db.claim(self.key,"again",now,expected_contract_sha256="c"*64,side_effect_authorized=True,**self.route(db,self.key))
            if stage in SIDE_EFFECTS:
                e=EffectReconciliation(self.key,"c"*64,stage,r["revision"],c.inputs_sha256,"a"*64,"e"*64,True,"confirmed_success")
                with self.assertRaises(Held):db.reconcile_effect(replace(e,outcome="unverified"),now)
                adopted=db.reconcile_effect(e,now)
                self.assertNotEqual(adopted["stage"],stage);self.assertTrue(adopted["outputs"][stage]["reconciled_read_only"])
                with self.assertRaises(Held):db.reconcile_effect(e,now)
        finally:db.close()
 def test_restart_after_completed_persistence(self):
    self.fill("voice_generate")
    c=self.claim(side_effect_authorized=True)
    self.db.complete(c,self.now,"a"*64,effect_receipt="b"*64)
    self.db.close();self.db=Store(self.path)
    self.assertEqual(self.db.summary(self.key)["stage"],"actual_asr")
    with self.assertRaises(Held):self.db.complete(c,self.now,"a"*64,effect_receipt="b"*64)
    c=self.claim()
    with self.assertRaises(Held):self.db.complete(c,self.now,"a"*64,actual_review=False)
    self.db.complete(c,self.now,"d"*64,actual_review=True)
    final=self.claim()
    self.assertEqual(final.stage,"render_final")
    row=self.db.summary(self.key)
    self.assertEqual(row["outputs"]["actual_asr"]["artifact_sha256"],"d"*64)
    self.assertEqual(row["outputs"]["voice_generate"]["effect_receipt_sha256"],"b"*64)
    self.assertEqual(final.inputs_sha256,digest({"key":self.key,"stage":"render_final","outputs":row["outputs"],"content_id":row["content_id"],"contract":"c"*64,"test_admission":None,"script_admission":row["script_admission_sha256"],"script_mode":row["script_mode"]}))
    with self.assertRaises(Held):self.db.complete(final,self.now,"a"*64,actual_review=False)
    self.db.complete(final,self.now,"e"*64,actual_review=True)
    mix=self.claim();self.assertEqual(mix.stage,"sound_mix");self.db.complete(mix,self.now,"a"*64)
    self.fill()
    self.assertEqual(self.db.summary(self.key)["status"],"complete")
    self.assertFalse(self.db.summary(self.key)["publish_authorized"])
 def test_duplicate_source_and_independent_accounts(self):
    self.fill("script")
    test_key=slot("exams",dt.date(2027,1,2),9,20,test=True)
    self.db.start(test_key,self.now,contract_sha256="c"*64,owner_authorized_test=True)
    c=self.claim(test_key);self.db.complete(c,self.now,"a"*64)
    c=self.claim(test_key);self.assertIsNone(self.db.complete(c,self.now,"a"*64,source=self.source))
    self.assertEqual(self.db.summary(test_key)["reason"],"SOURCE_DUPLICATE")
    nurse=slot("nursing",dt.date(2027,1,2),6);self.db.start(nurse,self.now,contract_sha256="c"*64)
    c=self.claim(nurse);self.db.complete(c,self.now,"a"*64)
    self.assertEqual(self.db.summary(nurse)["stage"],"source_review")
    self.assertEqual(self.db.summary(test_key)["status"],"held")
 def test_effect_never_retry_on_429_or_ambiguous_post(self):
    self.fill("voice_reserve")
    with self.assertRaises(Held):self.claim()
    c=self.claim(side_effect_authorized=True);self.db.complete(c,self.now,"a"*64)
    c=self.claim(side_effect_authorized=True)
    r=self.db.fail(c,self.now,"HTTP_429",transient=True,retry_after=20,quota_available=True)
    self.assertEqual(r["status"],"held");self.assertTrue(r["notify"])
    e=EffectReconciliation(self.key,"c"*64,"voice_generate",r["revision"],c.inputs_sha256,"a"*64,"b"*64,True,"confirmed_success")
    with self.assertRaises(Held):self.db.reconcile_effect(e,self.now)
 def test_test_publication_exact_admission(self):
    key=slot("exams",dt.date(2027,1,2),9,20,test=True)
    self.db.start(key,self.now,contract_sha256="c"*64,owner_authorized_test=True)
    self.fill("publish_reserve",key)
    self.assertEqual(self.db.summary(key)["status"],"review_ready")
    with self.assertRaisesRegex(Held,"EXACT_TEST_PUBLISH"):self.claim(key,side_effect_authorized=True)
    a=TestPublishAdmission(key,"c"*64,"a"*64,"e"*64,self.now,self.now+dt.timedelta(minutes=30))
    with self.assertRaises(Held):self.claim(key,side_effect_authorized=True,test_publish_admission=replace(a,quality_receipt_sha256="b"*64))
    c=self.claim(key,side_effect_authorized=True,test_publish_admission=a)
    self.db.complete(c,self.now,"a"*64)
    with self.assertRaises(Held):self.claim(key,side_effect_authorized=True,test_publish_admission=replace(a,owner_approval_sha256="d"*64))
    c=self.claim(key,side_effect_authorized=True,test_publish_admission=a)
    self.db.complete(c,self.now,"a"*64,effect_receipt="b"*64)
    self.assertEqual(self.db.summary(key)["stage"],"verify_permalink")
 def test_local_script_route_no_fake_provider_receipt(self):
    self.fill("script_reserve")
    r=self.db.summary(self.key);a=self.route(self.db,self.key,"local_template")["script_admission"]
    with self.assertRaises(Held):self.db.claim(self.key,"runner",self.now,expected_contract_sha256="c"*64)
    c=self.claim(script_admission=a)
    pinned=self.db.summary(self.key)["script_admission_sha256"]
    with self.assertRaises(Held):self.db.complete(c,self.now,"a"*64)
    self.db.complete(c,self.now,pinned)
    with self.assertRaises(Held):self.claim(script_admission=replace(a,source_id="different"))
    c=self.claim(script_admission=a)
    with self.assertRaises(Held):self.db.complete(c,self.now,"e"*64,effect_receipt="a"*64)
    self.db.complete(c,self.now,"e"*64)
    self.assertEqual(self.db.summary(self.key)["stage"],"scene_plan")
 def test_timeout_fault_at_every_pure_stage(self):
    for stage in set(STAGES)-NO_REPLAY:
        db=Store(Path(self.tmp.name)/(stage+"-pure.db"))
        try:
            db.start(self.key,self.now,contract_sha256="c"*64)
            while db.summary(self.key)["stage"]!=stage:
                c=db.claim(self.key,"runner",self.now,expected_contract_sha256="c"*64,side_effect_authorized=True,**self.route(db,self.key))
                db.complete(c,self.now,"a"*64,source=self.source if c.stage=="source_review" else None,
                            actual_review=True,effect_receipt="e"*64 if c.stage in SIDE_EFFECTS else None)
            first=db.claim(self.key,"runner",self.now,expected_contract_sha256="c"*64,lease_seconds=1)
            now=self.now+dt.timedelta(seconds=2)
            second=db.claim(self.key,"restart",now,expected_contract_sha256="c"*64)
            self.assertEqual((first.stage,second.stage,second.attempt),(stage,stage,2))
            with self.assertRaises(Held):db.complete(first,now,"a"*64,actual_review=True)
        finally:db.close()
if __name__=="__main__":unittest.main()
