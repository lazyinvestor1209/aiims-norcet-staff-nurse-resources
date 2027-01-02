#!/usr/bin/env python3
"""Repository-wide duplicate gate for Railway questions.

Usage: dedup_gate.py FILE.json [...] [--own-ref REF ...] [--report OUT.json]

Fetch every ref first:
  git fetch --depth=1 origin '+refs/heads/*:refs/remotes/origin/*' '+refs/pull/*/head:refs/remotes/pr/*'

Exit 0: no match found. Exit 1: a match, or no candidate question. Exit 2: the scan was incomplete.
Derived from the nursing gate proposed in PR #1087. Changes: Hindi vowel signs and maths operators are
kept, a candidate's path is skipped only on --own-ref, and unreadable JSON fails the run.
Same-row locale representations and explicitly mapped Mock 02 and Mock 06 archival lineage are logged separately.
Exit 0 is NOT proof of uniqueness. Paraphrases, translations and questions held in JS/TS/Python/SQL
source are not detected.
"""
import argparse, hashlib, json, re, subprocess, sys, unicodedata
from collections import defaultdict

STEM_KEYS = ('stem', 'question', 'q', 'prompt', 'questionText', 'question_text', 'text')


def git(*a):
    return subprocess.run(['git', *a], capture_output=True, check=True).stdout.decode('utf8', 'replace')


def norm(s):
    s = unicodedata.normalize('NFKC', str(s)).lower().replace('\u2212', '-')
    s = re.sub(r'(?<=[^\W\d_])-(?=[^\W\d_])', ' ', s)  # word hyphen, not a minus sign
    out = []
    for ch in s:
        cat = unicodedata.category(ch)
        if cat[0] in 'LMN':
            out.append(ch)
        elif cat in ('Sm', 'Sc') or ch in '-/*^%:':
            out.append(f' {ch} ')
        else:
            out.append(' ')
    words = ' '.join(''.join(out).split())
    return re.sub(r' :$', '', words)


def mask(s):
    return re.sub(r'\d+', '#', norm(s))


def option_key(vals):
    keys = tuple(sorted(map(norm, vals)))
    return keys if len(keys) == 4 and sum(map(len, keys)) > 40 else None


OPT = re.compile(r'^\s*(?:[-*+]\s+)?(?:\*\*)?\(?([A-Da-d])[.):](?:\*\*)?\s+(.*)$')


def from_markdown(text):
    lines = text.split('\n')
    for i, line in enumerate(lines):
        m = OPT.match(line)
        if not (m and m[1] in 'Aa'):
            continue
        vals = [m[2]]
        for nxt in lines[i + 1:i + 14]:
            n = OPT.match(nxt)
            if len(vals) < 4 and n and n[1].upper() == 'ABCD'[len(vals)]:
                vals.append(n[2])
        stem = []
        for prev in reversed(lines[max(0, i - 25):i]):
            p = prev.strip()
            if p.startswith(('<details', '</details')):
                break
            if p and not p.startswith(('|', '---', '![')):
                stem.insert(0, p)
                if re.match(r'^(#|\*\*\s*Q|(Q\s*)?\d+[.)])', p):
                    break
        st = re.sub(r'^[#\s]*\**\s*(PYQ|Question|Q)?\s*\d+\s*[.):\-]*\**\s*', '', ' '.join(stem))
        if len(vals) == 4 and st:
            yield st, vals


def from_json_records(o, inherited=None, location=()):
    """Yield stem, options, identity, and physical row path.
    Identity is inherited ONLY through the explicit translations map.
    Generic source banks still get scanned even if they have no IDs.
    """
    if isinstance(o, dict):
        own = (o.get('id'), o.get('mockId'), o.get('section'))
        identity, row = inherited or (own, location)
        opts = o.get('options') or o.get('choices')
        st = next((o[k] for k in STEM_KEYS if o.get(k)), None)
        langs = [None]
        if isinstance(st, dict):
            langs = [k for k in st if isinstance(st[k], str)]
        for lang in langs:
            s = st.get(lang) if lang else st
            v = opts.get(lang, opts) if lang and isinstance(opts, dict) else opts
            v = list(v.values()) if isinstance(v, dict) else v
            if isinstance(s, str) and isinstance(v, list) and len(v) >= 2:
                yield s, [x.get('text', x.get(lang or 'en', '')) if isinstance(x, dict) else x for x in v], identity, row
        for k, v in o.items():
            if k == 'translations' and isinstance(v, dict):
                for lang, translation in v.items():
                    yield from from_json_records(translation, (identity, row), location + (k, lang))
            else:
                yield from from_json_records(v, None, location + (k,))
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from from_json_records(v, None, location + (i,))


def from_json(o):
    for st, vals, _, _ in from_json_records(o):
        yield st, vals


SECTION_CODES = {'science': 's', 'quant': 'q', 'reasoning': 'r', 'general-awareness': 'g'}
# Exact path/blob pairs from the audited reference snapshot dated 2027-01-02.
# No blanket bypass: a modified archive, copied blob at another path, another
# paper or differing logical ID is still a blocking match.
M02_ARCHIVE_BLOBS = {
    'Drafts/Exam-Intake/Railway/rrb-level1-cbt-m02-reviewed-candidate-20270102/general-awareness.json': 'eec62d7f0628e4aa642e70a3019011bb77bfb71e',
    'Drafts/Exam-Intake/Railway/rrb-level1-cbt-m02-reviewed-candidate-20270102/quant.json': '9d90ff474a640e72b60cfe8ca47a47cfb87f4401',
    'Drafts/Exam-Intake/Railway/rrb-level1-cbt-m02-reviewed-candidate-20270102/reasoning.json': '3c7f9ca969fe592b71caaa03c544512ccd290394',
    'Drafts/Exam-Intake/Railway/rrb-level1-cbt-m02-reviewed-candidate-20270102/science.json': 'db069991a8cfdff99beec68e52b7b599044baee0',
    'evidence/railway/2026-12-30/rrb-level1-cbt-m02-quant.json': 'abb2d310c304114e8de7b677ce4cb2bfd6a4c131',
    'evidence/railway/2026-12-30/rrb-level1-cbt-m02-reviewed/general-awareness.json': 'e636c3df6152b17bbb8f393981686563296f9902',
    'evidence/railway/2026-12-30/rrb-level1-cbt-m02-reviewed/quant.json': '64d912d31d0ebcf79eb162420af71bb39eacd658',
    'evidence/railway/2026-12-30/rrb-level1-cbt-m02-reviewed/reasoning.json': '5c3aaf6a2e64536782283b130875c216c0dd87c9',
    'evidence/railway/2026-12-30/rrb-level1-cbt-m02-reviewed/science.json': '93c443716c801820fa2a4f4aa7e9bdf2507c8325',
    'evidence/railway/2026-12-30/rrb-level1-cbt-mock02-general-awareness.json': '6a3242b7da8e71dd9cf769def845ac4868c9c48d',
    'evidence/railway/2026-12-30/rrb-level1-cbt-mock02-reasoning.json': '31c5727bc40d8d905849c02c3c4c1974d1020b62',
    'evidence/railway/2026-12-30/rrb-level1-cbt-mock02-science.json': 'eb6e1f847fa84522a956ec578b72f7aa8841e956',
}
MOCK02 = 'rrb-level1-cen09-2025-cbt-mock-02'


def same_archived_m02(candidate_path, candidate_identity, other_path, other_identity, blob):
    cid, mock, section = candidate_identity
    oid, omock, osection = other_identity
    if not isinstance(section, str) or section not in SECTION_CODES or section != osection or mock != MOCK02:
        return False
    if candidate_path != f'content/railway/mocks/{MOCK02}/{section}.json':
        return False
    prefix = f'rrb:level1-cbt-m02-{SECTION_CODES[section]}'
    if not isinstance(cid, str) or not re.fullmatch(re.escape(prefix) + r'[0-9]{2}', cid):
        return False
    return (M02_ARCHIVE_BLOBS.get(other_path) == blob and oid == cid and omock == MOCK02)



# Original held Mock 06 was archived before mockId and section were added.
# Only the exact old path, blob, and identical section-coded logical ID qualify.
# Distinct question IDs, active copies and any modified/reformatted archive fail closed.
MOCK06 = 'rrb-level1-cen09-2025-cbt-mock-06'
M06_ARCHIVE_BLOBS = {
    'Drafts/Exam-Intake/Railway/rrb-level1-cen09-2025-cbt-mock-06/science.json': 'cd1f404d0dbf8e294b3d886b6f530a1a2a9abe45',
    'Drafts/Exam-Intake/Railway/rrb-level1-cen09-2025-cbt-mock-06/quant.json': '38b89c9e2d9d9a831f01688d8d9045994c326217',
    'Drafts/Exam-Intake/Railway/rrb-level1-cen09-2025-cbt-mock-06/reasoning.json': 'c04edaa209dfd6a26ba2a94b4a8280d309fcd906',
    'Drafts/Exam-Intake/Railway/rrb-level1-cen09-2025-cbt-mock-06/general-awareness.json': 'd086f83a4ab1421657dc8cb4687aae46f26b3ea1',
}


def same_archived_m06(candidate_path, candidate_identity, other_path, other_identity, blob):
    cid, mock, section = candidate_identity
    oid, omock, osection = other_identity
    if not isinstance(section, str) or section not in SECTION_CODES or mock != MOCK06:
        return False
    if candidate_path != f'content/railway/mocks/{MOCK06}/{section}.json':
        return False
    if other_path != f'Drafts/Exam-Intake/Railway/{MOCK06}/{section}.json':
        return False
    prefix = f'rrb:level1-cbt-m06-{SECTION_CODES[section]}'
    return (isinstance(cid, str) and bool(re.fullmatch(re.escape(prefix) + r'[0-9]{2}', cid))
            and oid == cid and omock is None and osection is None
            and M06_ARCHIVE_BLOBS.get(other_path) == blob)


def same_paper_archive(candidate_path, candidate_identity, other_path, other_identity, blob):
    return (same_archived_m02(candidate_path, candidate_identity, other_path, other_identity, blob)
            or same_archived_m06(candidate_path, candidate_identity, other_path, other_identity, blob))


def remote_snapshot():
    return dict((ref, sha) for sha, ref in (l.split('\t') for l in git(
        'ls-remote', 'origin', 'refs/heads/*', 'refs/pull/*/head').splitlines()))


def local_name(w):
    return w.replace('refs/heads/', 'refs/remotes/origin/').replace('refs/pull/', 'refs/remotes/pr/').removesuffix('/head')


def missing_refs(have, want):
    return [w for w, sha in want.items() if have.get(local_name(w)) != sha] if want else ['no remote refs']


def row_keys(st, vals):
    return (norm(st), mask(st), option_key(vals))


KINDS = ('exact-stem', 'number-masked-stem', 'same-options')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('files', nargs='+')
    ap.add_argument('--own-ref', action='append', default=[], help='e.g. origin/my-branch, pr/12, origin/main')
    ap.add_argument('--report')
    args = ap.parse_args()
    refs = dict(line.split() for line in git('for-each-ref', 'refs/remotes',
        '--format=%(refname) %(objectname)').splitlines() if not line.split()[0].endswith('/HEAD'))
    want = remote_snapshot()
    missing = missing_refs(refs, want)
    if missing:
        print(f'FAIL CLOSED: {len(missing)} remote refs not fetched at advertised SHA, e.g. {missing[:3]}')
        return 2
    own_paths = {git('ls-files', '--full-name', '--', f).strip() or f for f in args.files}
    own_refs = {'refs/remotes/' + r for r in args.own_ref}
    # Store only matching candidate keys, but store EVERY matching location.
    # First-hit-only indexing can conceal unrelated duplicates when an archival
    # version of the same logical item happens to be encountered first.
    candidates, targets, hits, lineage, paired = [], [defaultdict(list) for _ in KINDS], [], [], []
    for f in args.files:
        path = git('ls-files', '--full-name', '--', f).strip() or f
        with open(f, encoding='utf-8-sig') as fh:
            for st, vals, identity, row in from_json_records(json.load(fh)):
                cid = f'{f}#{len(candidates)+1}'
                candidates.append((cid, path, identity, row))
                for kind, key, index in zip(KINDS, row_keys(st, vals), targets):
                    if not key:
                        continue
                    for prior in index[key]:
                        pcid, ppath, pidentity, prow = prior
                        record = {'candidate': cid, 'kind': kind, 'path': pcid, 'ref': 'this batch'}
                        if path == ppath and row == prow:
                            paired.append(record)
                        else:
                            hits.append(record)
                    index[key].append(candidates[-1])
    # Deduplicate file versions, not file locations. Identical bytes copied
    # into a different paper must remain visible to the gate.
    blobs = defaultdict(dict)
    for r, sha in refs.items():
        for line in git('ls-tree', '-r', '-z', '--full-tree', sha).split('\0'):
            if not line:
                continue
            meta, path = line.split('\t', 1)
            if re.search(r'\.(json|md|txt)$', path) and not (r in own_refs and path in own_paths):
                locs = blobs[meta.split()[2]]
                locs.setdefault(path, [r.removeprefix('refs/remotes/'), 0])[1] += 1
    proc = subprocess.Popen(['git', 'cat-file', '--batch'], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    unreadable, stems = [], set()
    for sha, locations in blobs.items():
        proc.stdin.write((sha + '\n').encode())
        proc.stdin.flush()
        size = int(proc.stdout.readline().split()[2])
        text = proc.stdout.read(size).decode('utf-8-sig', 'replace')
        proc.stdout.read(1)
        # A blob may occur at both a JSON and text path.
        for is_json in {path.endswith('.json') for path in locations}:
            paths = [(path, loc) for path, loc in locations.items() if path.endswith('.json') == is_json]
            try:
                found = (from_json_records(json.loads(text)) if is_json else
                         ((st, vals, (None, None, None), ()) for st, vals in from_markdown(text)))
                for st, vals, identity, row in found:
                    if not norm(st):
                        continue
                    stems.add(norm(st))
                    for kind, key, index in zip(KINDS, row_keys(st, vals), targets):
                        if not key or key not in index:
                            continue
                        for cid, cpath, cidentity, crow in index[key]:
                            for path, (ref, ref_count) in paths:
                                h = {'candidate': cid, 'kind': kind, 'path': path, 'ref': ref,
                                     'blob': sha, 'refCount': ref_count, 'existingId': identity[0],
                                     'candidateId': cidentity[0]}
                                if same_paper_archive(cpath, cidentity, path, identity, sha):
                                    lineage.append(h)
                                else:
                                    hits.append(h)
            except ValueError:
                unreadable.extend((path, loc[0]) for path, loc in paths)
    proc.stdin.close()
    proc.wait()
    total = len(candidates)
    snapshot_hash = hashlib.sha256(json.dumps(sorted(want.items()), separators=(',', ':')).encode()).hexdigest()
    report = {'refsScanned': len(refs), 'remoteSnapshotSha256': snapshot_hash,
              'fileVersionsScanned': len(blobs), 'fileLocationsScanned': sum(map(len, blobs.values())),
              'existingStems': len(stems), 'candidates': total, 'unreadableJson': unreadable,
              'hits': hits, 'samePaperArchiveMatches': lineage, 'sameRowLocaleMatches': paired}
    if args.report:
        with open(args.report, 'w', encoding='utf8') as fh:
            json.dump(report, fh, indent=1, ensure_ascii=False)
    print({k: (len(v) if isinstance(v, list) else v) for k, v in report.items()})
    for h in (hits + [{'kind': 'unreadable-json', 'path': p, 'ref': r} for p, r in unreadable])[:50]:
        print(h)
    if unreadable:
        return 2
    return 1 if hits or not total else 0


if __name__ == '__main__':
    sys.exit(main())

