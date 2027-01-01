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

def audit(candidates,corpus,pins,manifest,refs_before,refs_fetched,refs_after,unreadable):
    """Use immutable verified input records, not untrusted paths; fixture-only."""
    problems=[];hits=[];allowed=[]
    if not refs_before or refs_before!=refs_fetched or refs_before!=refs_after:problems.append('ref-drift-or-incomplete')
    if unreadable:problems.append('unreadable-source')
    if not candidates or not manifest:problems.append('missing-candidate-or-manifest')
    if any(langs!={'en','hi'} for langs in manifest.values()):problems.append('invalid-bilingual-manifest')
    seen=set(); observed=defaultdict(set)
    def pinned(r):
        return r.status in ('candidate','historical') and r.lang in ('en','hi') and r.paper and r.qid and refs_fetched.get(r.ref)==r.commit and pins.get(r.location)==r.fingerprint
    for r in candidates:
        loc=(r.logical,r.lang)
        if loc in seen:problems.append('duplicate-candidate-locale')
        seen.add(loc);observed[r.logical].add(r.lang)
        if not pinned(r) or r.status!='candidate' or not norm(r.stem) or len(r.options)!=4 or not 0<=r.answer<len(r.options):problems.append('invalid-candidate-pin')
    if dict(observed)!=manifest:problems.append('candidate-manifest-mismatch')
    index=defaultdict(list)
    # Retain every location occurrence. The same blob at an unrelated path is not a self-exception.
    corpus=list(corpus); source_seen=set()
    for r in corpus:
        if r.location in source_seen:problems.append('ambiguous-source-record')
        source_seen.add(r.location)
    for r in corpus+list(candidates):
        if refs_fetched.get(r.ref)!=r.commit:problems.append('record-ref-not-in-snapshot')
        for k,v in keys(r):
            if v:index[(k,v)].append(r)
    for c in candidates:
        for k,v in keys(c):
            if not v:continue
            for other in index[k,v]:
                if c.location==other.location and c.fingerprint==other.fingerprint:continue
                # Explicit candidate manifest declares each locale for the one scoring slot.
                lineage=(c.logical==other.logical and pinned(c) and pinned(other) and c.lang in manifest.get(c.logical,set()) and other.lang in manifest.get(c.logical,set()))
                item=(c.logical,c.lang,k,other.location)
                if lineage:allowed.append(item)
                else:hits.append(item)
    return {'ok':not problems and not hits,'problems':problems,'blocking':hits,'same_lineage':allowed}
