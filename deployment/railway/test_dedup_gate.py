import hashlib, json, os, shutil, subprocess, sys, tempfile, unittest
import dedup_gate as g

HERE = os.path.dirname(os.path.abspath(__file__))


def q(text, opts=('1', '2', '3', '4')):
    return {'text': text, 'options': list(opts)}


class Normalise(unittest.TestCase):
    def test_hindi_vowel_signs_kept(self):
        self.assertNotEqual(g.norm('कम'), g.norm('काम'))
        self.assertEqual(g.norm('किताब।'), 'किताब')

    def test_operators_kept(self):
        self.assertNotEqual(g.norm('37+64'), g.norm('37-64'))
        self.assertNotEqual(g.mask('Evaluate 3+4'), g.mask('Evaluate 3×4'))

    def test_number_swap_and_punctuation(self):
        self.assertEqual(g.mask('Find HCF of 18 and 54.'), g.mask('Find HCF of 24 and 72'))
        self.assertEqual(g.norm('A well-known fact?'), g.norm('a well known fact'))

    def test_m06_legacy_archive_exact_identity_only(self):
        archive = 'Drafts/Exam-Intake/Railway/' + g.MOCK06 + '/science.json'
        candidate = 'content/railway/mocks/' + g.MOCK06 + '/science.json'
        ident = ('rrb:level1-cbt-m06-s01', g.MOCK06, 'science')
        legacy = (ident[0], None, None)
        pin = g.M06_ARCHIVE_BLOBS[archive]
        self.assertTrue(g.same_paper_archive(candidate, ident, archive, legacy, pin))
        self.assertFalse(g.same_paper_archive(candidate, ident, archive, legacy, 'wrongblob'))
        self.assertFalse(g.same_paper_archive(candidate, ident, archive, ('rrb:level1-cbt-m06-s02', None, None), pin))
        self.assertFalse(g.same_paper_archive(candidate, ident, 'other.json', legacy, pin))
        self.assertFalse(g.same_paper_archive(candidate, ident, archive, (ident[0], g.MOCK06, 'science'), pin))
        self.assertFalse(g.same_paper_archive(candidate, (ident[0], 'other-mock', 'science'), archive, legacy, pin))
        self.assertFalse(g.same_paper_archive(candidate, (ident[0], g.MOCK06, 'quant'), archive, legacy, pin))

    def test_language_maps(self):
        rows = list(g.from_json({'question': {'en': 'One?', 'hi': 'एक?'}, 'options': {'en': ['a', 'b'], 'hi': ['क', 'ख']}}))
        self.assertEqual(rows, [('One?', ['a', 'b']), ('एक?', ['क', 'ख'])])


class EndToEnd(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.test_archive_pins = {}
        self.addCleanup(shutil.rmtree, self.tmp)
        self.origin, self.repo = os.path.join(self.tmp, 'o'), os.path.join(self.tmp, 'r')
        self.git(self.tmp, 'init', '-q', '-b', 'main', 'o')
        self.write(self.origin, 'bank.json', [q('Which gas do plants absorb?')])
        self.commit(self.origin)
        self.git(self.origin, 'checkout', '-q', '-b', 'draft')
        self.write(self.origin, 'draft.json', [q('Which metal is liquid at room temperature?')])
        self.commit(self.origin)
        self.git(self.origin, 'checkout', '-q', 'main')
        self.git(self.tmp, 'clone', '-q', 'o', 'r')

    def git(self, cwd, *a):
        subprocess.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@t', *a], cwd=cwd, check=True, capture_output=True)

    def commit(self, cwd):
        self.git(cwd, 'add', '-A')
        self.git(cwd, 'commit', '-qm', 'x')

    def write(self, root, name, data):
        os.makedirs(os.path.dirname(os.path.join(root, name)), exist_ok=True)
        with open(os.path.join(root, name), 'w', encoding='utf8') as fh:
            json.dump(data, fh)

    def gate(self, rows, name='new.json', extra=()):
        self.write(self.repo, name, rows)
        # Patch only the in-process test fixture's archive pins (no runtime flag).
        runner = ('import sys; sys.path.insert(0, '+repr(HERE)+'); import dedup_gate as g; '
                  'g.M02_ARCHIVE_BLOBS.update('+repr(self.test_archive_pins)+'); sys.exit(g.main())')
        return subprocess.run([sys.executable, '-c', runner, name, *extra], cwd=self.repo, capture_output=True).returncode

    def test_edited_file_is_skipped_only_on_own_refs(self):
        rows = [q('Which gas do plants absorb?')]
        self.assertEqual(self.gate(rows, 'bank.json'), 1)
        self.assertEqual(self.gate(rows, 'bank.json', ('--own-ref', 'origin/main', '--own-ref', 'origin/draft')), 0)

    def test_unique_passes(self):
        self.assertEqual(self.gate([q('What is the SI unit of force?')]), 0)

    def test_duplicate_on_main_and_draft_branch_fail(self):
        self.assertEqual(self.gate([q('Which gas do plants absorb')]), 1)
        self.assertEqual(self.gate([q('Which metal is liquid at room temperature?')]), 1)

    def test_within_batch_fails(self):
        self.assertEqual(self.gate([q('Find 5 plus 2'), q('Find 9 plus 7')]), 1)

    def m02(self, ordinal='01', text='Which package has the following long label?'):
        obj = q(text, ('first sufficiently long option', 'second sufficiently long option',
                       'third sufficiently long option', 'fourth sufficiently long option'))
        obj.update(id='rrb:level1-cbt-m02-s'+ordinal, mockId=g.MOCK02, section='science')
        obj['translations'] = {'hi': q('किस पैकेज पर यह लेबल है?', obj['options'])}
        return obj

    def archive_m02(self, row, path=None, pin=True):
        path = path or ('Drafts/Exam-Intake/Railway/rrb-level1-cbt-m02-reviewed-candidate-20270102/science.json')
        self.write(self.origin, path, [row])
        if pin:
            with open(os.path.join(self.origin, path), 'rb') as fh:
                data = fh.read()
            self.test_archive_pins[path] = hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
        self.commit(self.origin)
        self.git(self.repo, 'fetch', '-q', 'origin')

    def test_paired_locale_same_row_only(self):
        row = self.m02()
        name = f'content/railway/mocks/{g.MOCK02}/science.json'
        self.assertEqual(self.gate([row], name), 0)
        self.assertEqual(self.gate([row, self.m02('02')], name), 1)

    def test_same_paper_lineage_only(self):
        row = self.m02()
        self.archive_m02(row)
        name = f'content/railway/mocks/{g.MOCK02}/science.json'
        self.assertEqual(self.gate([row], name), 0)
        self.assertEqual(self.gate([self.m02('02')], name), 1)

    def test_different_legacy_id_is_not_exempt(self):
        row = self.m02()
        old = dict(row, id='rrb:level1-cbt-m02-science-01')
        del old['mockId']
        self.archive_m02(old, 'Drafts/Exam-Intake/Railway/rrb-level1-cen09-2025-cbt-mock-02/science.json')
        name = f'content/railway/mocks/{g.MOCK02}/science.json'
        self.assertEqual(self.gate([row], name), 1)

    def test_hidden_other_copy_cannot_pass(self):
        row = self.m02()
        self.archive_m02(row)
        # Same bytes as the allowed archive, copied to a different path.
        self.archive_m02(row, 'unrelated-mock.json', pin=False)
        name = f'content/railway/mocks/{g.MOCK02}/science.json'
        self.assertEqual(self.gate([row], name), 1)

    def test_real_active_copy_cannot_pass_as_archive(self):
        row = self.m02()
        self.archive_m02(row, 'content/railway/mocks/other-mock/science.json', pin=False)
        name = f'content/railway/mocks/{g.MOCK02}/science.json'
        self.assertEqual(self.gate([row], name), 1)

    def test_modified_archive_blob_fails_closed(self):
        row = self.m02()
        self.archive_m02(row)
        changed = dict(row, rationale='new bytes')
        self.archive_m02(changed, pin=False)
        name = f'content/railway/mocks/{g.MOCK02}/science.json'
        self.assertEqual(self.gate([row], name), 1)

    def test_stale_ref_fails_closed(self):
        self.git(self.origin, 'checkout', '-q', 'draft')
        self.write(self.origin, 'later.json', [q('New question?')])
        self.commit(self.origin)
        self.assertEqual(self.gate([q('What is the SI unit of force?')]), 2)

    def test_unfetched_branch_fails_closed(self):
        self.git(self.origin, 'branch', 'later')
        self.assertEqual(self.gate([q('What is the SI unit of force?')]), 2)

    def test_unreadable_json_fails_closed(self):
        with open(os.path.join(self.origin, 'broken.json'), 'w') as fh:
            fh.write('{')
        self.commit(self.origin)
        self.git(self.repo, 'fetch', '-q', 'origin')
        self.assertEqual(self.gate([q('What is the SI unit of force?')]), 2)


if __name__ == '__main__':
    unittest.main()

