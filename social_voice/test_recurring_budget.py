import datetime as dt
from dataclasses import replace
import unittest
from social_voice.recurring_budget import (UTC,IST,PT,MODEL,VOICE,ProjectEvidence,Reservation,Snapshot,SourceAdmission,OutputReview,Decision,Held,provider_day,plan,require_output_review)
class BudgetReviewTests(unittest.TestCase):
    def setUp(self):
        self.now=dt.datetime(2027,1,2,16,5,tzinfo=IST).astimezone(UTC)
        self.p=tuple(ProjectEvidence(a,c*64,h*64,MODEL,True,True,10,self.now-dt.timedelta(days=1),self.now+dt.timedelta(days=7),"synthetic only") for a,c,h in (("nursing","1","2"),("exams","3","4")))
        self.s=Snapshot("exams",self.now,"a"*40,"b"*40,True,True,(),(),())
        self.a=SourceAdmission("exams","original-new-source","5"*64,"6"*64,"concept",True,True,False,True)
    def check(self,**kw):
        return plan(**dict({"account":"exams","slot":"2027-01-02-16","now":self.now,"proofs":self.p,"key_hint_sha":"4"*64,"snapshot":self.s,"admission":self.a},**kw))
    def row(self,identity,when,slot=None,calls=1,source=None):
        return Reservation("exams",identity,when,provider_day(when),MODEL,VOICE,calls,slot,source,"c"*40)
    def test_january_pacific_quota_days(self):
        january2morning=dt.datetime(2027,1,2,6,0,tzinfo=IST).astimezone(UTC)
        january3morning=dt.datetime(2027,1,3,6,0,tzinfo=IST).astimezone(UTC)
        self.assertEqual(provider_day(january2morning),dt.date(2027,1,1))
        self.assertEqual(provider_day(self.now),dt.date(2027,1,2))
        self.assertEqual(provider_day(january3morning),dt.date(2027,1,2))
        old=self.row("prior-preview",january2morning,"2027-01-02-0600",source="prior-source")
        result=self.check(snapshot=replace(self.s,reservations=(old,),occupied_slots=("2027-01-02-0600",)))
        self.assertEqual((result.prior_calls,result.next_calls,result.cap),(0,1,3))
        self.assertIs(result.publish_authorized,False);self.assertIs(result.reservation_required,True)
    def test_dst_no_hardcoded_reset(self):
        before=dt.datetime(2027,7,5,12,29,tzinfo=IST).astimezone(UTC)
        after=dt.datetime(2027,7,5,12,31,tzinfo=IST).astimezone(UTC)
        self.assertEqual(provider_day(before),dt.date(2027,7,4))
        self.assertEqual(provider_day(after),dt.date(2027,7,5))
    def test_free_proof_and_current_key(self):
        for proofs,key in (((),"4"*64),((self.p[0],replace(self.p[1],project_sha256=self.p[0].project_sha256)),"4"*64"),(self.p,"2"*64),((self.p[0],replace(self.p[1],verified_free=False)),"4"*64)):
            with self.assertRaises(Held):self.check(proofs=proofs,key_hint_sha=key)
        with self.assertRaises(Held):self.check(proofs=(self.p[0],replace(self.p[1],expires_at=self.now)))
    def test_complete_fresh_lock_required(self):
        for s in (replace(self.s,complete_receipts=False),replace(self.s,same_account_queue=False),replace(self.s,checked_at=self.now-dt.timedelta(minutes=3)),replace(self.s,account="nursing")):
            with self.assertRaisesRegex(Held,"LIVE_SNAPSHOT_REQUIRED"):self.check(snapshot=s)
    def test_alias_source_and_legacy_count_dedup(self):
        for s in (replace(self.s,occupied_slots=("reel-2027-01-02-1630",)),replace(self.s,used_sources=(self.a.source_id,))):
            with self.assertRaises(Held):self.check(snapshot=s)
        row=self.row("reserved-preview",self.now-dt.timedelta(minutes=4),"2027-01-02-1600")
        with self.assertRaisesRegex(Held,"NOMINAL_ALREADY_RESERVED"):self.check(snapshot=replace(self.s,reservations=(row,)))
        row=self.row("old-heart",self.now-dt.timedelta(hours=1),None,calls=3)
        with self.assertRaisesRegex(Held,"FREE_PROJECT_CAP"):self.check(snapshot=replace(self.s,reservations=(row,)))
        row=replace(row,identity="external",calls=1)
        with self.assertRaisesRegex(Held,"RECEIPT_INVALID_OR_DUPLICATE"):self.check(snapshot=replace(self.s,reservations=(row,row)))
        with self.assertRaisesRegex(Held,"RECEIPT_INVALID_OR_DUPLICATE"):self.check(snapshot=replace(self.s,reservations=(replace(row,account="nursing"),)))
    def test_uncertain_spacing_and_reset(self):
        with self.assertRaisesRegex(Held,"PROVIDER_DAY_UNRESOLVED"):self.check(snapshot=replace(self.s,unresolved_provider_days=(provider_day(self.now),)))
        row=self.row("very-recent",self.now-dt.timedelta(seconds=30))
        with self.assertRaisesRegex(Held,"REQUEST_SPACING"):self.check(snapshot=replace(self.s,reservations=(row,)))
        boundary=dt.datetime(2027,1,3,13,29,tzinfo=IST).astimezone(UTC)
        with self.assertRaisesRegex(Held,"RESET_BOUNDARY"):self.check(now=boundary,slot="2027-01-03-06",snapshot=replace(self.s,checked_at=boundary))
    def test_16_19_next_06_one_call_plan(self):
        evening=dt.datetime(2027,1,2,19,5,tzinfo=IST).astimezone(UTC)
        tomorrow=dt.datetime(2027,1,3,6,5,tzinfo=IST).astimezone(UTC)
        first=self.row("16-preview",self.now,"2027-01-02-16",source="sixteen")
        a=replace(self.a,mode="mcq")
        with self.assertRaisesRegex(Held,"ONE_CALL_MCQ_ALIGNMENT"):self.check(slot="2027-01-02-19",now=evening,snapshot=replace(self.s,checked_at=evening,reservations=(first,)),admission=a)
        a=replace(a,one_call_alignment_method_reviewed=True)
        d=self.check(slot="2027-01-02-19",now=evening,snapshot=replace(self.s,checked_at=evening,reservations=(first,)),admission=a)
        self.assertEqual(d.prior_calls,1)
        second=self.row("19-preview",evening,"2027-01-02-19",source="nineteen")
        result=self.check(slot="2027-01-03-06",now=tomorrow,snapshot=replace(self.s,checked_at=tomorrow,reservations=(first,second)),admission=self.a)
        self.assertEqual((result.prior_calls,result.next_calls),(2,1))
    def test_no_actual_output_no_publication(self):
        decision=self.check()
        output=OutputReview("exams",self.a.source_id,decision.slot,self.a.transcript_sha256,"7"*64,"8"*64,"9"*64,VOICE,MODEL,False,True,True,False,True)
        with self.assertRaisesRegex(Held,"FINAL_ACTUAL_MEDIA_REVIEW"):require_output_review(decision=decision,admission=self.a,review=output)
        output=replace(output,actual_voice_listened=True)
        self.assertTrue(require_output_review(decision=decision,admission=self.a,review=output))
        with self.assertRaisesRegex(Held,"FINAL_COUNTDOWN"):require_output_review(decision=decision,admission=replace(self.a,mode="mcq"),review=output)
        self.assertIs(decision.publish_authorized,False)
if __name__=="__main__":unittest.main()
