import unittest
from dataclasses import replace
from prototype import Row,audit
class Fixtures(unittest.TestCase):
    def setUp(self):
        self.refs={'refs/heads/candidate':'c'*40,'refs/heads/archive':'a'*40,'refs/heads/other':'b'*40}
        self.opts=('a deliberately long first choice','a deliberately long second choice','a deliberately long third choice','a deliberately long fourth choice')
        self.en=Row('paper-02','stable-01','en','refs/heads/candidate','c'*40,'candidate/en.json','1'*40,'candidate','Which value is 24?',self.opts,1)
        self.hi=replace(self.en,lang='hi',path='candidate/hi.json',blob='2'*40,stem='कौन सा मान 24 है?')
        self.old=replace(self.en,ref='refs/heads/archive',commit='a'*40,path='archive/source.json',blob='3'*40,status='historical',options=('historical A','historical B','historical C','historical D'))
        self.oldhi=replace(self.old,lang='hi',stem=self.hi.stem,options=('पुराना क','पुराना ख','पुराना ग','पुराना घ'))
        self.c=[self.en,self.hi];self.records=[self.old,self.oldhi]
        self.pins={r.location:r.fingerprint for r in self.c+self.records};self.manifest={self.en.logical:{'en','hi'}}
    def run_audit(self,records=None,pins=None,candidates=None,manifest=None,before=None,fetched=None,after=None,unreadable=()):
        return audit(self.c if candidates is None else candidates,self.records if records is None else records,self.pins if pins is None else pins,self.manifest if manifest is None else manifest,self.refs if before is None else before,self.refs if fetched is None else fetched,self.refs if after is None else after,unreadable)
    def test_known_self_and_locale(self):
        d=self.run_audit();self.assertTrue(d['ok']);self.assertGreater(len(d['same_lineage']),0)
    def test_unrelated_hit_hidden_behind_known_self(self):
        x=replace(self.old,paper='paper-03',qid='stable-99',path='other/other.json',blob='4'*40);d=self.run_audit(self.records+[x]);self.assertFalse(d['ok']);self.assertTrue(d['blocking'])
    def test_same_options_distinct_id(self):
        x=replace(self.old,qid='different',stem='An unrelated stem',path='other/any.json',options=self.opts);d=self.run_audit(self.records+[x]);self.assertTrue(any(z['kind']=='options' for z in d['blocking']))
    def test_masked_same_numbers_pattern(self):
        x=replace(self.old,qid='diff',stem='Which value is 26?',options=('a','b','c','d'));d=self.run_audit(self.records+[x]);self.assertTrue(any(z['kind']=='masked' for z in d['blocking']))
    def test_same_blob_copied_unpinned_path(self):
        x=replace(self.old,path='other/copy.json');self.assertFalse(self.run_audit(self.records+[x])['ok'])
    def test_unknown_blob(self):
        x=replace(self.old,blob='9'*40);self.assertFalse(self.run_audit(self.records+[x])['ok'])
    def test_unknown_commit(self):
        x=replace(self.old,commit='f'*40);self.assertFalse(self.run_audit(self.records+[x])['ok'])
    def test_pin_different_paper_or_id_never_exempts(self):
        for x in [replace(self.old,paper='paper-03'),replace(self.old,qid='stable-02')]:
            p={**self.pins,x.location:x.fingerprint};self.assertFalse(self.run_audit(self.records+[x],p)['ok'])
    def test_undeclared_locale_never_exempts(self):
        x=replace(self.old,lang='fr');p={**self.pins,x.location:x.fingerprint};self.assertFalse(self.run_audit(self.records+[x],p)['ok'])
    def test_active_bank_never_exempts(self):
        x=replace(self.old,status='active');p={**self.pins,x.location:x.fingerprint};self.assertFalse(self.run_audit(self.records+[x],p)['ok'])
    def test_same_id_changed_row_invalid_pin(self):
        x=replace(self.old,answer=2);self.assertFalse(self.run_audit(self.records+[x])['ok'])
    def test_missing_candidate_locale(self):self.assertFalse(self.run_audit(candidates=[self.en])['ok'])
    def test_duplicate_candidate_locale(self):self.assertFalse(self.run_audit(candidates=self.c+[self.en])['ok'])
    def test_malformed_manifest_cannot_drop_locale(self):self.assertFalse(self.run_audit(candidates=[self.en],manifest={self.en.logical:{'en'}})['ok'])
    def test_duplicate_source_record(self):self.assertFalse(self.run_audit(records=self.records+[self.old])['ok'])
    def test_unreadable(self):self.assertFalse(self.run_audit(unreadable=['bad.json'])['ok'])
    def test_ref_drift(self):
        self.assertFalse(self.run_audit(after={**self.refs,'refs/pull/99/head':'x'*40})['ok']); self.assertFalse(self.run_audit(fetched={'refs/heads/candidate':'c'*40})['ok'])
    def test_selected_exact_cross_locale_never_exempts(self):
        x=replace(self.hi,stem=self.en.stem);p={**self.pins,x.location:x.fingerprint};d=self.run_audit(candidates=[self.en,x],pins=p)
        self.assertTrue(any(z['kind']=='exact' for z in d['blocking']));self.assertFalse(d['ok'])
    def test_selected_masked_cross_locale_never_exempts(self):
        x=replace(self.hi,stem='Which value is 26?');p={**self.pins,x.location:x.fingerprint};d=self.run_audit(candidates=[self.en,x],pins=p)
        self.assertTrue(any(z['kind']=='masked' for z in d['blocking']));self.assertFalse(d['ok'])
    def test_historical_wrong_locale_exact_never_exempts(self):
        x=replace(self.old,lang='hi',path='archive/wrong-hi.json');p={**self.pins,x.location:x.fingerprint};d=self.run_audit(self.records+[x],p)
        self.assertTrue(any(z['kind']=='exact' and z['source']==x.location for z in d['blocking']))
    def test_historical_wrong_locale_masked_never_exempts(self):
        x=replace(self.old,lang='hi',path='archive/wrong-hi.json',stem='Which value is 26?');p={**self.pins,x.location:x.fingerprint};d=self.run_audit(self.records+[x],p)
        self.assertTrue(any(z['kind']=='masked' and z['source']==x.location for z in d['blocking']))
    def test_historical_wrong_locale_options_never_exempts(self):
        x=replace(self.old,lang='hi',path='archive/wrong-hi.json',stem='अलग ऐतिहासिक प्रश्न',options=self.opts);p={**self.pins,x.location:x.fingerprint};d=self.run_audit(self.records+[x],p)
        self.assertTrue(any(z['kind']=='options' and z['source']==x.location for z in d['blocking']))
    def test_pinned_unselected_candidate_alias_still_blocks(self):
        x=replace(self.en,path='candidate/copied-en.json',blob='b'*40);p={**self.pins,x.location:x.fingerprint};d=self.run_audit(self.records+[x],p)
        self.assertFalse(d['ok']);self.assertIn('unselected-candidate-alias',d['problems']);self.assertTrue(any(z['source']==x.location for z in d['blocking']))
    def test_pinned_unselected_nonmatching_candidate_alias_still_blocks(self):
        x=replace(self.en,path='candidate/alternate.json',blob='b'*40,stem='Totally distinct stem',options=('a','b','c','d'));p={**self.pins,x.location:x.fingerprint};d=self.run_audit(self.records+[x],p)
        self.assertFalse(d['ok']);self.assertIn('unselected-candidate-alias',d['problems'])
    def test_selected_same_location_wrong_fingerprint_does_not_exempt(self):
        x=replace(self.en,answer=3);d=self.run_audit(self.records+[x]);self.assertFalse(d['ok']);self.assertIn('unselected-candidate-alias',d['problems'])
    def test_paired_options_reorder_never_exempts(self):
        x=replace(self.hi,options=tuple(reversed(self.hi.options)));p={**self.pins,x.location:x.fingerprint};d=self.run_audit(candidates=[self.en,x],pins=p)
        self.assertTrue(any(z['kind']=='options' for z in d['blocking']));self.assertFalse(d['ok'])
    def test_paired_answer_diff_never_exempts(self):
        x=replace(self.hi,answer=3);p={**self.pins,x.location:x.fingerprint};d=self.run_audit(candidates=[self.en,x],pins=p)
        self.assertIn('paired-answer-order-mismatch',d['problems']);self.assertFalse(d['ok'])
    def test_all_match_receipt_records_self_corpus_and_pair(self):
        d=self.run_audit(self.records+[self.en]);self.assertTrue(d['ok']);self.assertEqual(len(d['occurrences']),len(d['same_lineage'])+len(d['blocking']))
        self.assertTrue(any(z['source_origin']=='corpus' and z['disposition']=='selected-self' for z in d['occurrences']))
        self.assertTrue(any(z['source_origin']=='selected' and z['disposition']=='selected-self' for z in d['occurrences']))
        self.assertTrue(any(z['disposition']=='selected-paired-options' and z['kind']=='options' for z in d['occurrences']))
        self.assertTrue(any(z['disposition']=='historical-same-language' for z in d['occurrences']))
    def test_malformed_ref_blob_path_status_fail_even_nonmatching(self):
        base=replace(self.old,status='active',stem='Totally other unrelated stem',options=('a','b','c','d'))
        for x in [replace(base,ref='refs/tags/unsafe'),replace(base,commit='x'*40),replace(base,blob='invalid'),replace(base,path='../unsafe.json'),replace(base,path='/absolute.json'),replace(base,path='bad\\path.json'),replace(base,path='bad//path.json'),replace(base,status='unknown')]:
            d=self.run_audit(self.records+[x]);self.assertFalse(d['ok']);self.assertIn('malformed-or-unverified-source-metadata',d['problems'])
    def test_malformed_but_equal_ref_snapshots_still_fail(self):
        for refs in [{**self.refs,'refs/heads/bad..name':'c'*40},{**self.refs,'refs/pull/00/head':'a'*40},{**self.refs,'refs/heads/other':'z'*40}]:
            d=self.run_audit(before=refs,fetched=refs,after=refs);self.assertFalse(d['ok']);self.assertIn('malformed-ref-snapshot',d['problems'])
    def test_unpinned_historical_nonmatching_alias_fails_closed(self):
        x=replace(self.old,path='archive/unpinned.json',stem='Unrelated',options=('a','b','c','d'));d=self.run_audit(self.records+[x]);self.assertFalse(d['ok']);self.assertIn('unknown-historical-alias',d['problems'])
    def test_nonmatching_active_same_logical_id_still_blocks(self):
        x=replace(self.old,status='active',path='active/same-id.json',stem='Unrelated',options=('a','b','c','d'));d=self.run_audit(self.records+[x]);self.assertFalse(d['ok']);self.assertIn('unapproved-active-logical-alias',d['problems'])
    def test_inventory_includes_nonmatching_active_other_id(self):
        x=replace(self.old,status='active',paper='other-paper',qid='other-id',path='active/other.json',stem='Unrelated',options=('a','b','c','d'));d=self.run_audit(self.records+[x]);self.assertTrue(d['ok']);self.assertEqual(len(d['source_inventory']),len(self.records)+len(self.c)+1);self.assertTrue(any(z['source']==x.location and not z['pinned'] for z in d['source_inventory']))
if __name__=='__main__':unittest.main()
