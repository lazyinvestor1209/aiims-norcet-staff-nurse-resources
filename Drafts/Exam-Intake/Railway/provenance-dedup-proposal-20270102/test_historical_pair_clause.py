import unittest
from dataclasses import replace
from historical_pair_clause import LocalePin,assess,review_key
class HistoricalPairFixtures(unittest.TestCase):
    def setUp(self):
        self.opts=('one sufficiently long choice','two sufficiently long choice','three sufficiently long choice','four sufficiently long choice')
        self.c=LocalePin('refs/heads/candidate','a'*40,'candidate/rows.json','b'*40,'paper','qid','en','selected','1'*64,'2'*64,self.opts,1)
        self.cp=replace(self.c,lang='hi',locale='3'*64)
        self.h=replace(self.cp,ref='refs/heads/evidence',commit='c'*40,path='evidence/rows.json',blob='d'*40,status='historical',full_row='4'*64,locale='5'*64)
        self.hp=replace(self.h,lang='en',locale='6'*64)
        self.rows=[self.c,self.cp,self.h,self.hp];self.raw={r.key:r for r in self.rows};self.selected={self.c.logical:frozenset([self.c.key,self.cp.key])};self.historical={self.h.physical:frozenset([self.h.key,self.hp.key])};self.review={review_key(*self.rows):'7'*64}
    def call(self,rows=None,kind='options',raw=None,selected=None,historical=None,review=None,enabled=False):
        return assess(*(self.rows if rows is None else rows),kind,verified_raw_records=self.raw if raw is None else raw,selected_manifest_pairs=self.selected if selected is None else selected,declared_historical_pairs=self.historical if historical is None else historical,independently_verified_receipts=self.review if review is None else review,policy_enabled=enabled)
    def test_default_always_blocks_even_with_fixture_review(self):
        d=self.call();self.assertEqual(d['reason'],'disabled-strict-default');self.assertFalse(d['admissionAuthorized']);self.assertTrue(d['mechanicalShapeEligible'])
    def test_no_review_receipt_blocks_enabled_fixture(self):self.assertEqual(self.call(review={},enabled=True)['reason'],'independent-reviewed-admission-receipt-required')
    def test_exact_reviewed_synthetic_only(self):
        d=self.call(enabled=True);self.assertEqual(d['fixtureDecision'],'WOULD_ALLOW_ONLY_IN_HYPOTHETICAL_INTEGRATION');self.assertFalse(d['admissionAuthorized'])
    def test_exact_or_masked_stems_always_block(self):
        for kind in ('exact','masked'):self.assertEqual(self.call(kind=kind,enabled=True)['reason'],'non-option-match')
    def test_unverified_other_locale_pin(self):self.assertEqual(self.call(raw={k:v for k,v in self.raw.items() if k!=self.hp.key},enabled=True)['reason'],'unverified-raw-pin')
    def test_distinct_id_blocks_even_with_explicit_pin(self):
        x=replace(self.h,qid='other');self.assertEqual(self.call(rows=[self.c,self.cp,x,self.hp],raw={**self.raw,x.key:x},enabled=True)['reason'],'different-logical-question')
    def test_other_commit_or_ref_or_blob_or_path_not_pair(self):
        for x in [replace(self.hp,commit='e'*40),replace(self.hp,ref='refs/pull/99/head'),replace(self.hp,blob='f'*40),replace(self.hp,path='other/copy.json')]:
            self.assertEqual(self.call(rows=[self.c,self.cp,self.h,x],raw={**self.raw,x.key:x},enabled=True)['reason'],'different-physical-source-version')
    def test_undeclared_historical_counterpart(self):self.assertEqual(self.call(historical={},enabled=True)['reason'],'undeclared-historical-pair')
    def test_unselected_candidate_counterpart(self):self.assertEqual(self.call(selected={},enabled=True)['reason'],'unselected-candidate-pair')
    def test_same_options_unordered_or_answer_changed_blocks(self):
        for x in [replace(self.h,options=tuple(reversed(self.opts))),replace(self.h,answer=2)]:
            self.assertEqual(self.call(rows=[self.c,self.cp,x,self.hp],raw={**self.raw,x.key:x},historical={x.physical:frozenset([x.key,self.hp.key])},enabled=True)['reason'],'ordered-options-or-key-mismatch')
    def test_active_row_never_historical(self):
        x=replace(self.h,status='active');self.assertEqual(self.call(rows=[self.c,self.cp,x,self.hp],raw={**self.raw,x.key:x},enabled=True)['reason'],'unverified-raw-pin')
    def test_wrong_full_row_or_locale_fingerprint(self):
        x=replace(self.hp,full_row='9'*64);self.assertEqual(self.call(rows=[self.c,self.cp,self.h,x],raw={**self.raw,x.key:x},enabled=True)['reason'],'different-physical-source-version')
        x=replace(self.hp,locale='9'*64);self.assertEqual(self.call(rows=[self.c,self.cp,self.h,x],enabled=True)['reason'],'unverified-raw-pin')
    def test_receipt_for_different_version_cannot_replay(self):
        hp=replace(self.hp,locale='9'*64);rows=[self.c,self.cp,self.h,hp];d=self.call(rows=rows,raw={**self.raw,hp.key:hp},historical={self.h.physical:frozenset([self.h.key,hp.key])},enabled=True)
        self.assertEqual(d['reason'],'independent-reviewed-admission-receipt-required')
    def test_mutated_options_with_same_pin_are_not_raw_verified(self):
        x=replace(self.h,options=tuple(reversed(self.opts)));self.assertEqual(self.call(rows=[self.c,self.cp,x,self.hp],enabled=True)['reason'],'unverified-raw-pin')
    def test_string_enable_never_activates_fixture(self):self.assertEqual(self.call(enabled='true')['reason'],'disabled-strict-default')
if __name__=='__main__':unittest.main()
