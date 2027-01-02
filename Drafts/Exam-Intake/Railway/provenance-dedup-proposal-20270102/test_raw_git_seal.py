from pathlib import Path
from tempfile import TemporaryDirectory
import os,subprocess,unittest
from raw_git_seal import GitObjects,SealError,git_oid,verify_object,strict_json,snapshot_equal,question_rows,section_rows,seal_candidate,digest
class RawFixtures(unittest.TestCase):
    def setUp(self):
        self.temp=TemporaryDirectory();self.repo=Path(self.temp.name);self.run_git('init','-q');self.run_git('config','user.name','Fixture');self.run_git('config','user.email','fixture@example.invalid');(self.repo/'bank').mkdir();(self.repo/'bank'/'rows.json').write_text('[{"fixture":1}]\n');self.run_git('add','.');self.run_git('commit','-qm','fixture');self.commit=self.run_git('rev-parse','HEAD').decode().strip();self.g=GitObjects(str(self.repo));self.ref='refs/heads/fixture';self.snap={self.ref:self.commit}
    def tearDown(self):self.temp.cleanup()
    def run_git(self,*args):return subprocess.check_output(['git','-C',str(self.repo),*args])
    def test_real_raw_commit_tree_blob_roundtrip(self):
        oid,b=self.g.blob(self.commit,'bank/rows.json');self.assertEqual(oid,git_oid('blob',b));self.assertEqual(strict_json(b),[{'fixture':1}]);self.assertEqual(len(self.g.root(self.commit)),40)
    def test_tampered_raw_bytes_fail(self):
        with self.assertRaises(SealError):verify_object('blob',git_oid('blob',b'abc'),b'abd')
    def test_blob_wrong_pin_fail(self):
        with self.assertRaises(SealError):self.g.blob(self.commit,'bank/rows.json','a'*40)
    def test_symlink_rejected(self):
        os.symlink('rows.json',self.repo/'bank'/'link.json');self.run_git('add','.');self.run_git('commit','-qm','symlink');c=self.run_git('rev-parse','HEAD').decode().strip()
        with self.assertRaises(SealError):self.g.blob(c,'bank/link.json')
    def test_path_escape_and_missing_fail(self):
        for p in ['bank/../rows.json','/bank/rows.json','bank/missing.json']:
            with self.assertRaises(SealError):self.g.blob(self.commit,p)
    def test_snapshot_drift_and_invalid_fails(self):
        self.assertEqual(snapshot_equal(self.snap,self.snap,self.snap),digest(self.snap))
        for after in [{}, {self.ref:'a'*40},{**self.snap,'refs/pull/1/head':self.commit}]:
            with self.assertRaises(SealError):snapshot_equal(self.snap,self.snap,after)
        with self.assertRaises(SealError):snapshot_equal({'refs/tags/foo':self.commit},{'refs/tags/foo':self.commit},{'refs/tags/foo':self.commit})
    def test_all_same_commit_alias_occurrences_separately(self):
        snap={self.ref:self.commit,'refs/pull/1/head':self.commit};rows=self.g.scoped_occurrences(snap,{'bank/rows.json'});self.assertEqual(len(rows),2);self.assertEqual({r['ref'] for r in rows},set(snap));self.assertEqual(len({r['blob'] for r in rows}),1)
    def test_same_blob_unrelated_path_not_hidden(self):
        (self.repo/'bank'/'copy.json').write_bytes((self.repo/'bank'/'rows.json').read_bytes());self.run_git('add','.');self.run_git('commit','-qm','copy');c=self.run_git('rev-parse','HEAD').decode().strip();rows=self.g.scoped_occurrences({self.ref:c},{'bank/rows.json','bank/copy.json'});self.assertEqual(len(rows),2);self.assertEqual(len({x['blob'] for x in rows}),1)
    def test_strict_json_rejects_duplicate_nonfinite_invalid_utf8(self):
        for b in [b'{"x":1,"x":2}',b'{"x":NaN}',b'\xff',b'{']:
            with self.assertRaises(SealError):strict_json(b)
    def row(self):
        return {'id':'qid','mockId':'paper','reviewed':False,'answer':1,'section':'science','purpose':'mock','source':{'kind':'original','reference':'Fixture source'},'rationale':'Combined fixture rationale','text':'Fixture question','options':['A','B','C','D'],'optionRationales':['ra','rb','rc','rd'],'translations':{'hi':{'rationale':'Combined Hindi fixture rationale','text':'Hindi question','options':['A','B','C','D'],'optionRationales':['ha','hb','hc','hd']}}}
    def test_full_row_digest_changes_review_and_source_metadata(self):
        import json
        row=self.row();a=question_rows(json.dumps([row]).encode(),'paper');row['reviewed']=True;b=question_rows(json.dumps([row]).encode(),'paper');self.assertNotEqual(a[0]['fullRowSha256'],b[0]['fullRowSha256']);self.assertNotEqual(a[1]['localeSha256'],b[1]['localeSha256']);row['source']['reference']='Changed source reference';c=question_rows(json.dumps([row]).encode(),'paper');self.assertNotEqual(b[0]['fullRowSha256'],c[0]['fullRowSha256'])
    def test_malformed_row_fails_even_nonmatching(self):
        import json
        for bad in [dict(self.row(),reviewed='yes'),dict(self.row(),answer=True),dict(self.row(),translations={}),dict(self.row(),mockId='other'),dict(self.row(),options=['A']),dict(self.row(),options=['A','A','C','D']),dict(self.row(),section='unknown'),dict(self.row(),source={}),dict(self.row(),rationale='')]:
            with self.assertRaises(SealError):question_rows(json.dumps([bad]).encode(),'paper')
        with self.assertRaises(SealError):question_rows(json.dumps([self.row(),self.row()]).encode(),'paper')
    def test_unknown_selected_alias_even_same_commit_blocks(self):
        snap={self.ref:self.commit,'refs/pull/1/head':self.commit}
        with self.assertRaisesRegex(SealError,'unselected ref aliases'):seal_candidate(self.g,snap,self.commit,[self.ref],'bank/',{},'paper')
    def test_selected_ref_wrong_commit_blocks(self):
        with self.assertRaisesRegex(SealError,'selected alias'):seal_candidate(self.g,self.snap,'a'*40,[self.ref],'bank/',{},'paper')
    def test_scope_is_not_full_corpus(self):
        rows=self.g.scoped_occurrences(self.snap,{'bank/rows.json'});self.assertEqual(len(rows),1);self.assertEqual(rows[0]['path'],'bank/rows.json')
    def test_distinct_symbol_only_options_preserved(self):
        import json
        row=self.row();row['options']=row['translations']['hi']['options']=['● ○ ●','● ● ○','○ ● ●','○ ○ ●'];self.assertEqual(len(question_rows(json.dumps([row]).encode(),'paper')),2)
    def test_section_filename_swap_is_rejected_even_equal_count(self):
        import json
        raw=json.dumps([self.row()]).encode();self.assertEqual(len(section_rows(raw,'paper','science')),2)
        with self.assertRaisesRegex(SealError,'section does not match'):section_rows(raw,'paper','quant')
    def test_summary_receipt_strict_parser_rejects_duplicate_or_tampered(self):
        import json
        from m02_pair_shape_summary import parse_sealed_receipt
        body={'fixture':'value'};valid={**body,'receiptSha256':digest(body)};self.assertEqual(parse_sealed_receipt(json.dumps(valid).encode())[0],body)
        for raw in [b'{"fixture":"value","fixture":"other","receiptSha256":"x"}',json.dumps({**valid,'fixture':'changed'}).encode(),b'[]']:
            with self.assertRaises(SealError):parse_sealed_receipt(raw)
if __name__=='__main__':unittest.main()
