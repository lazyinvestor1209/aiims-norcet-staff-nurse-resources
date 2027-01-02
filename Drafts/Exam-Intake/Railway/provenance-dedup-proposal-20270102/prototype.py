"""Test-only conservative decision core. Not imported by any build/publication code."""
from dataclasses import dataclass
from hashlib import sha256
import json,re,unicodedata
from collections import defaultdict

@dataclass(frozen=True)
class Row:
    paper: str
    qid: str
    lang: str
    ref: str
    commit: str
    path: str
    blob: str
    status: str
    stem: str
    options: tuple
    answer: int
    @property
    def logical(self): return self.paper,self.qid
    @property
    def location(self): return self.ref,self.commit,self.path,self.blob,self.paper,self.qid,self.lang,self.status
    @property
    def fingerprint(self):
        return sha256(json.dumps([self.stem,self.options,self.answer],ensure_ascii=False,separators=(',',':')).encode()).hexdigest()

def norm(s):
    # Same logic as existing production gate; do not narrow normalization.
    s=unicodedata.normalize('NFKC',str(s)).lower().replace('\u2212','-')
    s=re.sub(r'(?<=[^\W\d_])-(?=[^\W\d_])',' ',s); out=[]
    for c in s:
        cat=unicodedata.category(c)
        if cat[0] in 'LMN':out.append(c)
        elif cat in ('Sm','Sc') or c in '-/*^%:':out.append(f' {c} ')
        else:out.append(' ')
    return re.sub(r' :$','',' '.join(''.join(out).split()))

def keys(r):
    s=norm(r.stem); opt=tuple(sorted(map(norm,r.options)))
    return [('exact',s),('masked',re.sub(r'\d+','#',s)),('options',opt if len(opt)==4 and sum(map(len,opt))>40 else None)]

def sha_ok(value):
    return isinstance(value,str) and re.fullmatch(r'[0-9a-f]{40}',value) is not None

def ref_ok(ref):
    if not isinstance(ref,str):return False
    if re.fullmatch(r'refs/pull/[1-9][0-9]*/head',ref):return True
    if not ref.startswith('refs/heads/'):return False
    name=ref[len('refs/heads/'):]
    if not name or any(c in name for c in '\\ ~^:?*[\x7f') or '@{' in name or '..' in name:return False
    return all(p and not p.startswith('.') and not p.endswith(('.', '.lock')) and all(ord(c)>32 for c in p) for p in name.split('/'))

def path_ok(path):
    return isinstance(path,str) and bool(path) and not path.startswith('/') and '\\' not in path and all(p not in ('','.','..') and all(ord(c)>=32 and ord(c)!=127 for c in p) for p in path.split('/')) and path.endswith(('.json','.md','.txt'))

def audit(candidates,corpus,pins,manifest,refs_before,refs_fetched,refs_after,unreadable):
    """Use immutable verified input records, not untrusted paths; fixture-only."""
    problems=[];hits=[];allowed=[];receipt=[];inventory=[]
    if not refs_before or refs_before!=refs_fetched or refs_before!=refs_after:problems.append('ref-drift-or-incomplete')
    if any(not ref_ok(ref) or not sha_ok(sha) for snapshot in (refs_before,refs_fetched,refs_after) for ref,sha in snapshot.items()):problems.append('malformed-ref-snapshot')
    if unreadable:problems.append('unreadable-source')
    if not candidates or not manifest:problems.append('missing-candidate-or-manifest')
    if any(langs!={'en','hi'} for langs in manifest.values()):problems.append('invalid-bilingual-manifest')
    seen=set(); observed=defaultdict(set); selected={}; by_locale={}
    def metadata_ok(r):
        return ref_ok(r.ref) and sha_ok(r.commit) and sha_ok(r.blob) and path_ok(r.path) and r.status in ('candidate','historical','active') and refs_fetched.get(r.ref)==r.commit
    def pinned(r):
        return metadata_ok(r) and r.status in ('candidate','historical') and r.lang in ('en','hi') and bool(r.paper) and bool(r.qid) and pins.get(r.location)==r.fingerprint
    for r in candidates:
        loc=(r.logical,r.lang)
        if loc in seen:problems.append('duplicate-candidate-locale')
        seen.add(loc);observed[r.logical].add(r.lang);by_locale[loc]=r
        selected[loc]=(r.location,r.fingerprint)
        if not pinned(r) or r.status!='candidate' or not norm(r.stem) or len(r.options)!=4 or not 0<=r.answer<len(r.options):problems.append('invalid-candidate-pin')
    if dict(observed)!=manifest:problems.append('candidate-manifest-mismatch')
    for logical in manifest:
        en=by_locale.get((logical,'en'));hi=by_locale.get((logical,'hi'))
        if en is not None and hi is not None and en.answer!=hi.answer:problems.append('paired-answer-order-mismatch')
    def is_selected(r):
        return r.status=='candidate' and pinned(r) and selected.get((r.logical,r.lang))==(r.location,r.fingerprint)
    index=defaultdict(list)
    # Retain each location occurrence; provenance records selected-vs-corpus origin explicitly.
    corpus=list(corpus); source_seen=set()
    for r in corpus:
        if r.location in source_seen:problems.append('ambiguous-source-record')
        source_seen.add(r.location)
        if r.status=='candidate' and not is_selected(r):problems.append('unselected-candidate-alias')
        if r.status=='historical' and not pinned(r):problems.append('unknown-historical-alias')
        if r.status=='active' and r.logical in manifest:problems.append('unapproved-active-logical-alias')
    for origin,rows in (('corpus',corpus),('selected',candidates)):
        for r in rows:
            if not metadata_ok(r):problems.append('malformed-or-unverified-source-metadata')
            inventory.append({'origin':origin,'source':r.location,'fingerprint':r.fingerprint,'metadata_valid':bool(metadata_ok(r)),'pinned':bool(pinned(r)),'selected':bool(is_selected(r))})
            for k,v in keys(r):
                if v:index[(k,v)].append((origin,r))
    for c in candidates:
        for k,v in keys(c):
            if not v:continue
            for origin,other in index[k,v]:
                exact_selected_self=is_selected(c) and is_selected(other) and c.location==other.location and c.fingerprint==other.fingerprint
                selected_pair=(is_selected(c) and is_selected(other) and c.logical==other.logical and c.lang!=other.lang and k=='options' and c.answer==other.answer and tuple(map(norm,c.options))==tuple(map(norm,other.options)))
                historical_same_language=(is_selected(c) and other.status=='historical' and pinned(other) and c.logical==other.logical and c.lang==other.lang)
                disposition='selected-self' if exact_selected_self else 'selected-paired-options' if selected_pair else 'historical-same-language' if historical_same_language else 'blocking'
                item={'candidate':c.location,'candidate_fingerprint':c.fingerprint,'kind':k,'source_origin':origin,'source':other.location,'source_fingerprint':other.fingerprint,'disposition':disposition}
                receipt.append(item)
                if disposition=='blocking':hits.append(item)
                else:allowed.append(item)
    return {'ok':not problems and not hits,'problems':problems,'blocking':hits,'same_lineage':allowed,'occurrences':receipt,'source_inventory':inventory}
