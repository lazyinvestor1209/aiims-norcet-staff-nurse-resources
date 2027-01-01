import unittest
from dataclasses import replace
from prototype import Row,audit
class Fixtures(unittest.TestCase):
    def setUp(self):
        self.refs={'refs/heads/candidate':'c'*40,'refs/heads/archive':'a'*40,'refs/heads/other':'b'*40}
        self.opts=('a deliberately long first choice','a deliberately long second choice','a deliberately long third choice','a deliberately long fourth choice')
        self.en=Row('paper-02','stable-01','en','refs/heads/candidate','c'*40,'candidate/en.json','1'*40,'candidate','Which value is 24?',self.opts,1)
        self.hi=replace(self.en,lang='hi',path='candidate/hi.json',blob='2'*40,stem='कौन सा मान 24 है?')
        self.old=replace(self.en,ref='refs/heads/archive',commit='a'*40,path='archive/source.json',blob='3'*40,status='historical')
        self.oldhi=replace(self.old,lang='hi',stem=self.hi.stem)
        self.c=[self.en,self.hi];self.records=[self.old,self.oldhi]
        self.pins={r.location:r.fingerprint for r in self.c+self.records};self.manifest={self.en.logical:{'en','hi'}}
    def run_audit(self,records=None,pins=None,candidates=None,manifest=None,before=None,fetched=None,after=None,unreadable=()):
        return audit(self.c if candidates is None else candidates,self.records if records is None else records,self.pins if pins is None else pins,self.manifest if manifest is None else manifest,self.refs if before is None else before,self.refs if fetched is None else fetched,self.refs if after is None else after,unreadable)
    def test_known_self_and_locale(self):
        d=self.run_audit();self.assertTrue(d['ok']);self.assertGreater(len(d['same_lineage']),0)
    def test_unrelated_hit_hidden_behind_known_self(self):
        x=replace(self.old,paper='paper-03',qid='stable-99',path='other/other.json',blob='4'*40);d=self.run_audit(self.records+[x]);self.assertFalse(d['ok']);self.assertTrue(d['blocking'])
    def test_same_options_distinct_id(self):
        x=replace(self.old,qid='different',stem='An unrelated stem',path='other/any.json');d=self.run_audit(self.records+[x]);self.assertTrue(any(z[2]=='options' for z in d['blocking']))
    def test_masked_same_numbers_pattern(self):
        x=replace(self.old,qid='diff',stem='Which value is 26?',options=('a','b','c','d'));d=self.run_audit(self.records+[x]);self.assertTrue(any(z[2]=='masked' for z in d['blocking']))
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
if __name__=='__main__':unittest.main()
