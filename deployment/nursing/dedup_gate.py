#!/usr/bin/env python3
"""Duplicate gate for new NORCET questions. Usage: dedup_gate.py FILE.json [...] [--report OUT.json]

Fetch every ref first:
  git fetch --depth=1 origin '+refs/heads/*:refs/remotes/origin/*' '+refs/pull/*/head:refs/remotes/pr/*'

Fails (exit 1) on an exact, number-masked or identical-option-set match, and (exit 2) if refs are missing.
A pass is NOT proof of uniqueness: paraphrases, translations and questions held in JS/TS/Python/SQL
source are not detected. A person must review each item's nearest matches before admission.
"""
import argparse, collections, json, re, subprocess, sys, unicodedata

def git(*a):
    return subprocess.run(['git', *a], capture_output=True, check=True).stdout.decode('utf8', 'replace')

def norm(s):
    return ' '.join(re.findall(r'[^\W_]+', unicodedata.normalize('NFKC', str(s)).lower()))

def mask(s):
    return re.sub(r'\d+( \d+)*', '#', norm(s))

OPT = re.compile(r'^\s*(?:[-*+]\s+)?(?:\*\*)?\(?([A-Da-d])(?:[.):])(?:\*\*)?\s+(.*)$')
META = re.compile(r'^\s*(\**(chapter|difficulty|priority|topic|reported exam|source|exam|tags?|type)\b|\[|<|\||---|!\[)', re.I)

def from_markdown(text):
    lines, i = text.split('\n'), 0
    while i < len(lines):
        m = OPT.match(lines[i])
        if not (m and m[1] in 'Aa'):
            i += 1
            continue
        vals, j = [m[2]], i + 1
        while j < len(lines) and len(vals) < 4 and j < i + 14:
            n = OPT.match(lines[j])
            if n and n[1].upper() == 'ABCD'[len(vals)]:
                vals.append(n[2])
            j += 1
        stem, k = [], i - 1
        while len(vals) == 4 and k >= 0 and i - k < 25:
            s = lines[k].strip()
            if s.startswith(('</details', '<details')):
                break
            if s and not META.match(s):
                stem.insert(0, s)
                if re.match(r'^(#|\*\*\s*(Q|Question)|(Q\s*)?\d+[.)])', s):
                    break
            elif stem and re.match(r'^(#|\*\*Q|Q\d|\d+\.)', stem[0]):
                break
            k -= 1
        if len(vals) == 4:
            st = re.sub(r'^[#\s]*\**\s*(PYQ|Question|Q)?\s*\d+\s*[.):\-–—]*\**\s*', '', ' '.join(stem))
            yield st, vals
            i = j
        else:
            i += 1

def from_json(o):
    if isinstance(o, dict):
        opts = o.get('options') or o.get('choices')
        if isinstance(opts, dict) and 'en' in opts:
            opts = opts['en']
        st = next((o[k] for k in ('stem', 'question', 'q', 'prompt', 'questionText', 'question_text', 'text') if o.get(k)), None)
        if isinstance(st, dict):
            st = st.get('en')
        vals = list(opts.values()) if isinstance(opts, dict) else opts
        if isinstance(st, str) and isinstance(vals, list) and len(vals) >= 2:
            yield st, [v.get('text', v.get('en', '')) if isinstance(v, dict) else v for v in vals]
        for v in o.values():
            yield from from_json(v)
    elif isinstance(o, list):
        for v in o:
            yield from from_json(v)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('files', nargs='+')
    ap.add_argument('--report')
    args = ap.parse_args()
    refs = [r for r in git('for-each-ref', 'refs/remotes', '--format=%(refname)').split() if not r.endswith('/HEAD')]
    want = [l.split('\t')[1] for l in git('ls-remote', 'origin', 'refs/pull/*/head', 'refs/heads/*').splitlines()]
    have = set(refs)
    missing = [w for w in want if w.replace('refs/heads/', 'refs/remotes/origin/').replace('refs/pull/', 'refs/remotes/pr/').removesuffix('/head') not in have] if want else ['no remote refs']
    if missing:
        print(f'FAIL CLOSED: {len(missing)} remote refs not fetched, e.g. {missing[:3]}')
        return 2
    own = {git('ls-files', '--full-name', f).strip() or f for f in args.files}
    blobs = {}
    for r in refs:
        for line in git('ls-tree', '-r', '-z', r).split('\0'):
            if line:
                meta, path = line.split('\t', 1)
                if path not in own and re.search(r'\.(json|md|txt)$', path):
                    blobs.setdefault(meta.split()[2], (path, r.replace('refs/remotes/', '')))
    proc = subprocess.Popen(['git', 'cat-file', '--batch'], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    stems, masks, optsets, unreadable = {}, {}, {}, []
    for sha, loc in blobs.items():
        proc.stdin.write((sha + '\n').encode())
        proc.stdin.flush()
        size = int(proc.stdout.readline().split()[2])
        text = proc.stdout.read(size).decode('utf8', 'replace')
        proc.stdout.read(1)
        try:
            found = from_json(json.loads(text)) if loc[0].endswith('.json') else from_markdown(text)
            for st, vals in found:
                if not norm(st):
                    continue
                stems.setdefault(norm(st), loc)
                masks.setdefault(mask(st), loc)
                if len(vals) == 4 and sum(len(norm(v)) for v in vals) > 40:
                    optsets.setdefault(tuple(sorted(map(norm, vals))), loc)
        except ValueError:
            unreadable.append(loc)
    hits, seen = [], collections.defaultdict(list)
    total = 0
    for f in args.files:
        with open(f, encoding='utf8') as fh:
            for st, vals in from_json(json.load(fh)):
                total += 1
                cid = f'{f}#{total}'
                seen[mask(st)].append(cid)
                for kind, key, index in (('exact-stem', norm(st), stems), ('number-masked-stem', mask(st), masks),
                                         ('same-options', tuple(sorted(map(norm, vals))), optsets)):
                    if key in index:
                        hits.append({'candidate': cid, 'kind': kind, 'path': index[key][0], 'ref': index[key][1]})
                        break
    for ids in seen.values():
        hits += [{'candidate': c, 'kind': 'template-repeat-within-batch', 'path': ids[0]} for c in ids[1:]]
    report = {'refsScanned': len(refs), 'fileVersionsScanned': len(blobs), 'existingStems': len(stems),
              'candidates': total, 'unreadableJson': unreadable, 'hits': hits}
    if args.report:
        with open(args.report, 'w', encoding='utf8') as fh:
            json.dump(report, fh, indent=1)
    print({k: (len(v) if isinstance(v, list) else v) for k, v in report.items()})
    return 1 if hits or not total else 0

if __name__ == '__main__':
    sys.exit(main())
