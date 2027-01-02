#!/usr/bin/env python3
"""Rank potential substantive duplicates across fetched repository heads.

This is a review aid, not a semantic-proof gate. Compare all ranked results
manually, including same-answer/same-concept candidates and numerical variants.
It covers the JSON and Markdown formats of dedup_gate and static Python literal
question dictionaries; dynamically generated/source-code banks require review.
"""
import argparse
import ast
from collections import Counter, defaultdict
import hashlib
import heapq
import json
import math
import re
import subprocess
import sys
import unicodedata
import dedup_gate as g


def words(s):
    return set(g.norm(s).split())


def grams(s):
    s = ' ' + g.mask(s) + ' '
    return {s[i:i+3] for i in range(len(s)-2) if s[i:i+3].strip()}


def getrow(root, loc):
    for item in loc:
        root = root[item]
    return root if isinstance(root, dict) else {}


def detail(row, vals, st):
    ans = row.get('answer', row.get('correctAnswer', row.get('correctOption', None)))
    if isinstance(ans, int) and not isinstance(ans, bool) and 0 <= ans < len(vals):
        ans = vals[ans]
    elif isinstance(ans, str) and ans in ('A','B','C','D') and len(vals) == 4:
        ans = vals['ABCD'.index(ans)]
    elif not isinstance(ans, str):
        ans = ''
    # Translation inherits the ID but must compare the corresponding answer text.
    if isinstance(row.get('answer'), int) and isinstance(row.get('translations'), dict):
        hi = row['translations'].get('hi', {})
        opts = hi.get('options', [])
        if list(vals) == opts and 0 <= row['answer'] < len(opts):
            ans = opts[row['answer']]
    objective = row.get('objective', '')
    return str(ans), objective if isinstance(objective, str) else ''


def records(root):
    for st, vals, identity, loc in g.from_json_records(root):
        row = getrow(root, loc)
        ans, objective = detail(row, vals, st)
        yield st, vals, identity, ans, objective


def python_records(data):
    tree = ast.parse(data)
    for node in ast.walk(tree):
        if not isinstance(node, ast.Dict):
            continue
        keys = {k.value for k in node.keys if isinstance(k, ast.Constant) and isinstance(k.value, str)}
        if not (keys.intersection(g.STEM_KEYS) and keys.intersection(('options','choices'))):
            continue
        try:
            row = ast.literal_eval(node)
        except (ValueError, TypeError, SyntaxError):
            continue
        yield from records(row)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('files', nargs='+')
    ap.add_argument('--own-ref', action='append', default=[])
    ap.add_argument('--report', required=True)
    ap.add_argument('--top', type=int, default=5)
    args = ap.parse_args()
    refs = dict(line.split() for line in g.git('for-each-ref','refs/remotes',
        '--format=%(refname) %(objectname)').splitlines() if not line.split()[0].endswith('/HEAD'))
    want = g.remote_snapshot()
    if g.missing_refs(refs, want):
        sys.exit('Incomplete reference snapshot; refetch and rerun.')
    own_paths = {g.git('ls-files','--full-name','--',p).strip() or p for p in args.files}
    own_refs = {'refs/remotes/'+r for r in args.own_ref}
    candidates = []
    postings = defaultdict(list)
    for path in sorted(own_paths):
        with open(path, encoding='utf-8-sig') as f:
            for st, vals, identity, ans, objective in records(json.load(f)):
                features = (grams(st), words(st), words(objective), words(ans))
                idx = len(candidates)
                candidates.append((path, identity, st, ans, objective, features))
                for kind, tokens in enumerate(features):
                    for tok in tokens:
                        postings[(kind,tok)].append(idx)
    if not candidates:
        sys.exit('No candidate records')
    blobs = defaultdict(dict)
    for ref, sha in refs.items():
        for line in g.git('ls-tree','-r','-z','--full-tree',sha).split('\0'):
            if not line:
                continue
            meta, path = line.split('\t',1)
            if re.search(r'\.(json|md|txt|py)$',path) and not (ref in own_refs and path in own_paths):
                blobs[meta.split()[2]].setdefault(path,ref)
    proc = subprocess.Popen(['git','cat-file','--batch'], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    # Deduplicate corpus records across copies to avoid filling the shortlist with
    # repeated historical versions. Keep all locations until lineage filtering.
    corpus = {}
    unsupported = []
    parsed = Counter()
    for sha, locations in blobs.items():
        proc.stdin.write((sha+'\n').encode())
        proc.stdin.flush()
        head = proc.stdout.readline().split()
        if len(head) != 3:
            sys.exit('Unexpected cat-file response for '+sha)
        decoded = proc.stdout.read(int(head[2])).decode('utf-8-sig','replace')
        proc.stdout.read(1)
        formats = defaultdict(dict)
        for path, ref in locations.items():
            ext = path.rsplit('.',1)[1]
            formats[ext if ext in ('json','py') else 'text'][path] = ref
        for fmt, paths in formats.items():
            try:
                if fmt == 'json':
                    found = records(json.loads(decoded))
                elif fmt == 'py':
                    found = python_records(decoded)
                else:
                    found = ((st, vals, (None,None,None), '', '') for st, vals in g.from_markdown(decoded))
                for st, vals, ident, ans, objective in found:
                    norm = g.norm(st)
                    if not norm:
                        continue
                    k = (norm, g.norm(ans), g.norm(objective))
                    row = corpus.setdefault(k, [st,ans,objective,[]])
                    row[3].extend((p,r,sha,ident) for p,r in paths.items())
                    parsed[fmt] += 1
            except (SyntaxError, ValueError, TypeError, KeyError, IndexError, RecursionError) as exc:
                unsupported.append({'format':fmt,'paths':list(paths),'reason':type(exc).__name__})
    proc.stdin.close()
    if proc.wait():
        sys.exit('cat-file failed')
    if any(x['format']=='json' for x in unsupported):
        sys.exit('Unparsed JSON: '+str([x for x in unsupported if x['format']=='json'][:10]))
    # Candidate-only inverted index. Rare answer/objective words can surface
    # different phrasings of the same fact; masked trigrams surface changed numbers.
    heaps = [[] for _ in candidates]
    for seq,(st,ans,obj,locs) in enumerate(corpus.values()):
        fs = (grams(st), words(st), words(obj), words(ans))
        shared = defaultdict(lambda:[0,0,0,0])
        for kind,tokens in enumerate(fs):
            for tok in tokens:
                for idx in postings.get((kind,tok),()):
                    shared[idx][kind] += 1
        for idx,counts in shared.items():
            path,identity,cst,cans,cobj,cf = candidates[idx]
            sim = [2*n/(len(a)+len(b)) if a or b else 0.0
                   for n,a,b in zip(counts,cf,fs)]
            # Rank on textual, objective and correct-answer similarity, but do
            # not treat a shared short answer as sufficient by itself.
            s = max(.7*sim[0]+.3*sim[1],
                    .45*sim[1]+.35*sim[2]+.20*sim[3],
                    .55*sim[1]+.45*sim[3] if sim[1]>=.2 else 0)
            if len(heaps[idx]) >= args.top and s <= heaps[idx][0][0]:
                continue
            external = next((loc for loc in locs if not g.same_paper_archive(path,identity,loc[0],loc[3],loc[2])),None)
            if not external:
                continue
            p,r,sha,ident = external
            item = {'score':round(s,4),'signals':[round(x,4) for x in sim],
                    'stem':st,'answer':ans,'objective':obj,'path':p,'ref':r,
                    'blob':sha,'existingId':ident[0]}
            entry = (s,seq,item)
            if len(heaps[idx]) < args.top:
                heapq.heappush(heaps[idx],entry)
            else:
                heapq.heapreplace(heaps[idx],entry)
    findings = []
    for i,(path,identity,st,ans,obj,features) in enumerate(candidates):
        item = {'id':identity[0],'stem':st,'answer':ans,'objective':obj,
                'nearest':[x[2] for x in sorted(heaps[i],reverse=True)]}
        findings.append(item)
    snap = hashlib.sha256(json.dumps(sorted(want.items()),separators=(',',':')).encode()).hexdigest()
    summary = {'refs':len(refs),'remoteSnapshotSha256':snap,'blobs':len(blobs),
               'uniqueCorpusRecords':len(corpus),'parsed':dict(parsed),
               'unparsedStaticSource':unsupported,'candidates':len(candidates),
               'limitation':'Ranking aid only; no automatic semantic clearance. Dynamic JS/TS/Python and cross-lingual paraphrases not exhaustively screened.'}
    with open(args.report,'w',encoding='utf8') as f:
        json.dump({'summary':summary,'findings':findings},f,ensure_ascii=False,indent=1)
    print('SEMANTIC_SUMMARY '+json.dumps({k:v for k,v in summary.items() if k!='unparsedStaticSource'},ensure_ascii=False))
    print('Unparsed static source versions:',len(unsupported))
    # Preserve candidate-wise results in readable logs as well as the artifact.
    for item in findings:
        print('SEMANTIC_ROW '+json.dumps(item,ensure_ascii=False))


if __name__=='__main__':
    main()
