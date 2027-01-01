#!/usr/bin/env python3
"""Repository-wide duplicate gate for Railway questions.

Usage: dedup_gate.py FILE.json [...] [--own-ref REF ...] [--report OUT.json]

Fetch every ref first:
  git fetch --depth=1 origin '+refs/heads/*:refs/remotes/origin/*' '+refs/pull/*/head:refs/remotes/pr/*'

Exit 0: no match found. Exit 1: a match, or no candidate question. Exit 2: the scan was incomplete.
Derived from the nursing gate proposed in PR #1087. Changes: Hindi vowel signs and maths operators are
kept, a candidate's path is skipped only on --own-ref, and unreadable JSON fails the run.
Exit 0 is NOT proof of uniqueness. Paraphrases, translations and questions held in JS/TS/Python/SQL
source are not detected.
"""
import argparse, json, re, subprocess, sys, unicodedata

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


def from_json(o):
    if isinstance(o, dict):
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
                yield s, [x.get('text', x.get(lang or 'en', '')) if isinstance(x, dict) else x for x in v]
        for v in o.values():
            yield from from_json(v)
    elif isinstance(o, list):
        for v in o:
            yield from from_json(v)


def missing_refs(have):
    want = [l.split('\t')[1] for l in git('ls-remote', 'origin', 'refs/heads/*', 'refs/pull/*/head').splitlines()]
    local = lambda w: w.replace('refs/heads/', 'refs/remotes/origin/').replace('refs/pull/', 'refs/remotes/pr/').removesuffix('/head')
    return [w for w in want if local(w) not in have] if want else ['no remote refs']


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('files', nargs='+')
    ap.add_argument('--own-ref', action='append', default=[], help='e.g. origin/my-branch, pr/12, origin/main')
    ap.add_argument('--report')
    args = ap.parse_args()
    refs = [r for r in git('for-each-ref', 'refs/remotes', '--format=%(refname)').split() if not r.endswith('/HEAD')]
    missing = missing_refs(set(refs))
    if missing:
        print(f'FAIL CLOSED: {len(missing)} remote refs not fetched, e.g. {missing[:3]}')
        return 2
    own_paths = {git('ls-files', '--full-name', '--', f).strip() or f for f in args.files}
    own_refs = {'refs/remotes/' + r for r in args.own_ref}
    blobs = {}
    for r in refs:
        for line in git('ls-tree', '-r', '-z', '--full-tree', r).split('\0'):
            if not line:
                continue
            meta, path = line.split('\t', 1)
            if re.search(r'\.(json|md|txt)$', path) and not (r in own_refs and path in own_paths):
                blobs.setdefault(meta.split()[2], (path, r.removeprefix('refs/remotes/')))
    proc = subprocess.Popen(['git', 'cat-file', '--batch'], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    stems, masks, optsets, unreadable = {}, {}, {}, []
    for sha, loc in blobs.items():
        proc.stdin.write((sha + '\n').encode())
        proc.stdin.flush()
        size = int(proc.stdout.readline().split()[2])
        text = proc.stdout.read(size).decode('utf-8-sig', 'replace')
        proc.stdout.read(1)
        try:
            found = from_json(json.loads(text)) if loc[0].endswith('.json') else from_markdown(text)
            for st, vals in found:
                if not norm(st):
                    continue
                stems.setdefault(norm(st), loc)
                masks.setdefault(mask(st), loc)
                if option_key(vals):
                    optsets.setdefault(option_key(vals), loc)
        except ValueError:
            unreadable.append(loc)
    proc.stdin.close()
    proc.wait()
    hits, total, mine = [], 0, ({}, {}, {})
    for f in args.files:
        with open(f, encoding='utf-8-sig') as fh:
            for st, vals in from_json(json.load(fh)):
                total += 1
                cid = f'{f}#{total}'
                keys = (norm(st), mask(st), option_key(vals))
                for kind, key, index, batch in zip(('exact-stem', 'number-masked-stem', 'same-options'),
                                                   keys, (stems, masks, optsets), mine):
                    if key and (key in index or key in batch):
                        path, ref = index.get(key) or (batch[key], 'this batch')
                        hits.append({'candidate': cid, 'kind': kind, 'path': path, 'ref': ref})
                        break
                for key, batch in zip(keys, mine):
                    if key:
                        batch.setdefault(key, cid)
    report = {'refsScanned': len(refs), 'fileVersionsScanned': len(blobs), 'existingStems': len(stems),
              'candidates': total, 'unreadableJson': unreadable, 'hits': hits}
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
