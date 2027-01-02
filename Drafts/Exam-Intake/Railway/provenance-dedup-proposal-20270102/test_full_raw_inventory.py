import unittest,json,subprocess
from tempfile import TemporaryDirectory
from pathlib import Path
from raw_git_seal import SealError,git_oid
from full_raw_inventory import BatchRaw,parse_tree,mdrows,jsonrows,keyset,selected_pair_review_ok
class FullRawFixtures(unittest.TestCase):
    def test_binary_tree_names_modes_and_hashes(self):
        h='a'*40;b=b'100644 question.json\0'+bytes.fromhex(h)+b'40000 folder\0'+bytes.fromhex('b'*40)
        self.assertEqual(parse_tree(b),{'question.json':('100644',h),'folder':('40000','b'*40)})
    def test_malformed_duplicate_raw_tree_entries_block(self):
        b=b'100644 x.json\0'+bytes.fromhex('a'*40)
        for bad in (b+b,b[:-1],b'100644 ../x.json\0'+bytes.fromhex('b'*40),b'99999 x.json\0'+bytes.fromhex('c'*40)):
            with self.assertRaises(SealError):parse_tree(bad)
    def test_real_git_batch_raw_blob_and_object_type_binding(self):
        with TemporaryDirectory() as d:
            subprocess.check_call(['git','-C',d,'init','-q']);raw=b'fixture evidence\n';oid=subprocess.check_output(['git','-C',d,'hash-object','-w','--stdin'],input=raw).decode().strip();self.assertEqual(oid,git_oid('blob',raw))
            b=BatchRaw(d)
            try:self.assertEqual(b.read(oid,'blob'),raw);self.assertEqual(b.count['blob'],1)
            finally:b.close()
    def test_markdown_extractor_preserves_exact_stem_and_options(self):
        x='## Question 1. Which value?\nA. 12\nB. 24\nC. 36\nD. 48\n';r=list(mdrows(x));self.assertEqual(len(r),1);self.assertIn('Which value?',r[0]['text']);self.assertEqual(r[0]['options'],['12','24','36','48']);self.assertEqual(r[0]['locator'],'line:2')
    def test_json_records_keep_nested_parent_identity_and_locale(self):
        q={'id':'q1','mockId':'paper','text':'English prompt','options':['One','Two','Three','Four'],'translations':{'hi':{'text':'हिंदी प्रश्न','options':['एक','दो','तीन','चार']}}};r=list(jsonrows([q]));self.assertEqual([(x['id'],x['paper'],x['lang']) for x in r],[('q1','paper','en'),('q1','paper','hi')]);self.assertEqual(r[1]['parentRowSha256'],r[0]['rowSha256']);self.assertNotEqual(r[0]['locator'],r[1]['locator'])
    def test_json_embedded_locales_and_unknown_id_do_not_infer_lineage(self):
        q={'text':{'en':'English','hi':'हिंदी'},'options':{'en':['a','b'],'hi':['क','ख']}};r=list(jsonrows(q));self.assertEqual({x['lang'] for x in r},{'en','hi'});self.assertTrue(all(not x['id'] and not x['paper'] for x in r))
    def test_key_mask_and_option_order_check_remains_canonical(self):
        opts=['an extremely long option one','an extremely long option two','an extremely long option three','an extremely long option four'];x=dict(keyset('24 units?',opts));y=dict(keyset('42 units?',list(reversed(opts))));self.assertNotEqual(x['exact'],y['exact']);self.assertEqual(x['masked'],y['masked']);self.assertEqual(x['options'],y['options']);self.assertIsNone(dict(keyset('symbols',['●','○','□','▲']))['options'])
    def test_inherited_hindi_identity_does_not_change_canonical_option_fallback(self):
        opts=[{'en':'first','hi':'पहला'},{'en':'second','hi':'दूसरा'}];q={'id':'q','mockId':'p','text':'English','answer':1,'options':opts,'translations':{'hi':{'text':'हिंदी','options':opts}}};r=list(jsonrows(q));self.assertEqual(r[1]['lang'],'hi');self.assertEqual(r[1]['options'],['first','second']);self.assertEqual(r[1]['answer'],1)
        explicit={'text':{'en':'English','hi':'हिंदी'},'options':{'en':opts,'hi':opts}};r=list(jsonrows(explicit));self.assertEqual(r[1]['options'],['पहला','दूसरा'])
    def test_selected_option_pair_review_only_requires_exact_order_and_key(self):
        from raw_git_seal import digest
        h=digest(['first','second','third','fourth']);a={'kind':'options','candidateOrderedOptionsSha256':h,'sourceOrderedOptionsSha256':h,'candidateAnswer':1,'sourceAnswer':1};self.assertTrue(selected_pair_review_ok(a))
        for bad in [dict(a,kind='exact'),dict(a,sourceOrderedOptionsSha256=digest(['second','first','third','fourth'])),dict(a,sourceAnswer=2),dict(a,sourceAnswer=None),dict(a,sourceAnswer=True)]:self.assertFalse(selected_pair_review_ok(bad))
if __name__=='__main__':unittest.main()
