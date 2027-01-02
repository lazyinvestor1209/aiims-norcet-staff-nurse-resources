"""Held raw-Git acquisition fixture, scoped diagnostic only; never admission."""
from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha1,sha256
import json,os,re,subprocess,unicodedata
from prototype import sha_ok,ref_ok,path_ok,keys,Row,norm

class SealError(ValueError):pass

def require(condition,message):
    if not condition:raise SealError(message)

def canonical(x):
    return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode('utf-8')

def digest(x):return sha256(canonical(x)).hexdigest()

def git_oid(kind,raw):return sha1(kind.encode()+b' '+str(len(raw)).encode()+b'\0'+raw).hexdigest()

def verify_object(kind,oid,raw):
    require(kind in ('commit','tree','blob') and sha_ok(oid),'malformed object identity')
    require(git_oid(kind,raw)==oid,'raw Git object hash mismatch')
    return sha256(raw).hexdigest()

def strict_json(raw):
    def pairs(v):
        d={}
        for k,x in v:
            require(k not in d,'duplicate JSON key');d[k]=x
        return d
    def constant(_):raise SealError('non-finite JSON number')
    try:return json.loads(raw.decode('utf-8','strict'),object_pairs_hook=pairs,parse_constant=constant)
    except (UnicodeError,json.JSONDecodeError) as e:raise SealError('malformed JSON bytes') from e

def snapshot_equal(before,fetched,after):
    require(isinstance(before,dict) and bool(before) and before==fetched==after,'ref drift or incomplete snapshot')
    require(all(ref_ok(r) and sha_ok(s) for r,s in before.items()),'malformed snapshot refs')
    return digest(before)

class GitObjects:
    def __init__(self,repo):self.repo=repo
    def cmd(self,*args):
        env=os.environ.copy();env['GIT_NO_REPLACE_OBJECTS']='1';env['GIT_TERMINAL_PROMPT']='0'
        return subprocess.check_output(['git','--literal-pathspecs','-C',self.repo,*args],env=env)
    @lru_cache(maxsize=4096)
    def raw(self,kind,oid):
        require(sha_ok(oid),'malformed oid')
        raw=self.cmd('cat-file',kind,oid);verify_object(kind,oid,raw);return raw
    @lru_cache(maxsize=4096)
    def root(self,commit):
        require(self.cmd('rev-parse','--show-object-format').strip()==b'sha1','unsupported object format')
        raw=self.raw('commit',commit);first=raw.split(b'\n',1)[0]
        require(re.fullmatch(rb'tree [0-9a-f]{40}',first) is not None,'malformed commit root');return first[5:].decode('ascii')
    @lru_cache(maxsize=4096)
    def tree(self,oid):
        raw=self.raw('tree',oid);p=0;rows={}
        while p<len(raw):
            space=raw.find(b' ',p);nul=raw.find(b'\0',space+1)
            require(space>p and nul>space and nul+21<=len(raw),'malformed raw tree')
            mode=raw[p:space].decode('ascii','strict');name=raw[space+1:nul].decode('utf-8','strict');child=raw[nul+1:nul+21].hex();p=nul+21
            require(name not in ('','.','..') and '/' not in name and '\\' not in name and all(ord(c)>=32 and ord(c)!=127 for c in name) and name not in rows,'ambiguous or malformed tree entry')
            require(mode in ('40000','100644','100755','120000','160000'),'unsupported tree entry mode');rows[name]=(mode,child)
        require(p==len(raw),'trailing tree bytes');return rows
    @lru_cache(maxsize=8192)
    def blob(self,commit,path,expected=None):
        require(path_ok(path),'invalid repository relative path');tree=self.root(commit);parts=path.split('/')
        for i,p in enumerate(parts):
            row=self.tree(tree).get(p);require(row is not None,'path missing from verified raw tree');mode,oid=row
            if i<len(parts)-1:require(mode=='40000','non-tree path component');tree=oid
            else:
                require(mode in ('100644','100755'),'not a regular file blob');require(expected is None or oid==expected,'unexpected path/blob identity')
                data=self.raw('blob',oid);return oid,data
        raise SealError('empty path')
    def remote_snapshot(self,expected_url):
        require(expected_url.startswith('https://github.com/') and self.cmd('remote','get-url','origin').decode().strip()==expected_url,'unexpected public repository origin')
        rows=self.cmd('ls-remote','--refs',expected_url,'refs/heads/*','refs/pull/*/head').decode('ascii','strict').splitlines();out={}
        for line in rows:
            oid,ref=line.split('\t');require(ref not in out and ref_ok(ref) and sha_ok(oid),'malformed or duplicate advertised ref');out[ref]=oid
        require(out,'empty remote refs');return out
    def local_snapshot(self):
        rows=self.cmd('for-each-ref','refs/remotes','--format=%(objectname)\t%(refname)').decode('ascii','strict').splitlines();out={}
        for line in rows:
            oid,local=line.split('\t')
            if local=='refs/remotes/origin/HEAD':continue
            if local.startswith('refs/remotes/origin/'):ref='refs/heads/'+local[len('refs/remotes/origin/'):]
            elif local.startswith('refs/remotes/pr/'):ref='refs/pull/'+local[len('refs/remotes/pr/'):]+'/head'
            else:raise SealError('unexpected fetched ref namespace')
            require(ref not in out and ref_ok(ref) and sha_ok(oid),'malformed or duplicate fetched ref');out[ref]=oid
        return out
    def scoped_occurrences(self,snapshot,paths):
        # Efficient enumeration is followed by raw tree/blob verification for every reported path.
        require(all(path_ok(p) for p in paths),'invalid scoped path');by_commit={}
        for ref,c in snapshot.items():by_commit.setdefault(c,[]).append(ref)
        rows=[]
        for commit,refs in sorted(by_commit.items()):
            out=self.cmd('ls-tree','-r','-z','--full-tree',commit,'--',*sorted(paths))
            for item in out.split(b'\0'):
                if not item:continue
                header,rawpath=item.split(b'\t',1);mode,kind,oid=header.decode('ascii').split();path=rawpath.decode('utf-8','strict')
                require(path in paths and mode in ('100644','100755') and kind=='blob' and sha_ok(oid),'malformed scoped occurrence')
                verified,raw=self.blob(commit,path,oid);require(verified==oid,'scoped tree/hash mismatch')
                for ref in sorted(refs):rows.append({'ref':ref,'commit':commit,'path':path,'blob':oid,'rawSha256':sha256(raw).hexdigest()})
        require(len({(x['ref'],x['commit'],x['path'],x['blob']) for x in rows})==len(rows),'duplicate scoped occurrence');return rows

def question_rows(raw,expected_paper):
    arr=strict_json(raw);require(isinstance(arr,list) and all(isinstance(q,dict) for q in arr),'question batch must be array')
    out=[];ids=set()
    for q in arr:
        qid=q.get('id');require(isinstance(qid,str) and qid and qid not in ids,'duplicate or invalid raw question id');ids.add(qid)
        require(q.get('mockId')==expected_paper,'raw row paper mismatch');require(type(q.get('reviewed')) is bool,'missing review status');require(q.get('section') in ('science','quant','reasoning','general-awareness'),'malformed section');require(q.get('purpose')=='mock' and isinstance(q.get('source'),dict) and q['source'].get('kind')=='original' and isinstance(q['source'].get('reference'),str) and bool(q['source']['reference'].strip()),'malformed original source metadata')
        full=digest(q);answer=q.get('answer');require(type(answer) is int and 0<=answer<4,'invalid answer')
        hi=q.get('translations',{}).get('hi');require(isinstance(hi,dict),'missing Hindi locale');require('answer' not in hi or type(hi['answer']) is int and hi['answer']==answer,'locale answer mismatch')
        for lang,x in [('en',q),('hi',hi)]:
            options=x.get('options');rationales=x.get('optionRationales');require(isinstance(x.get('text'),str) and bool(x['text'].strip()) and isinstance(options,list) and len(options)==4 and all(isinstance(y,str) and y.strip() for y in options) and len({' '.join(unicodedata.normalize('NFKC',v).split()) for v in options})==4 and isinstance(x.get('rationale'),str) and bool(x['rationale'].strip()) and isinstance(rationales,list) and len(rationales)==4 and all(isinstance(y,str) and y.strip() for y in rationales),'malformed question locale')
            # Full raw-question digest retains source, review flags and all rationale metadata.
            out.append({'paper':expected_paper,'id':qid,'lang':lang,'section':q['section'],'fullRowSha256':full,'localeSha256':digest({'fullRowSha256':full,'locale':lang,'row':x,'answer':answer}),'text':x['text'],'options':options,'answer':answer,'reviewed':q['reviewed']})
    return out

def section_rows(raw,expected_paper,section):
    rows=question_rows(raw,expected_paper)
    require(bool(rows) and all(r['section']==section for r in rows),'row section does not match exact batch filename')
    return rows

def seal_candidate(g,snapshot,commit,aliases,prefix,file_pins,paper):
    require(sha_ok(commit) and isinstance(aliases,list) and len(set(aliases))==len(aliases) and len(aliases)>=1,'invalid selected aliases')
    require(all(snapshot.get(r)==commit and ref_ok(r) for r in aliases),'selected alias does not resolve exact pinned commit')
    require(set(r for r,c in snapshot.items() if c==commit)==set(aliases),'unselected ref aliases at candidate commit')
    require(set(file_pins)=={'science.json','quant.json','reasoning.json','general-awareness.json','manifest.json','profile.json'},'candidate file pin inventory mismatch')
    out=[];qrows=[];count_by_section={}
    for name,oid in sorted(file_pins.items()):
        got,raw=g.blob(commit,prefix+name,oid);require(got==oid,'candidate raw blob differs');out.append({'path':prefix+name,'blob':oid,'rawSha256':sha256(raw).hexdigest(),'bytes':len(raw)})
        if name=='manifest.json':manifest=strict_json(raw)
        elif name=='profile.json':profile=strict_json(raw)
        else:
            rows=section_rows(raw,paper,name[:-5]);qrows+=rows;count_by_section[name[:-5]]=len(rows)//2
    require(isinstance(manifest,dict) and isinstance(profile,dict) and manifest.get('id')==paper and manifest.get('profileId')==profile.get('id'),'manifest/profile identity mismatch')
    require(manifest.get('questions')==100 and manifest.get('minutes')==90 and manifest.get('languages')==['en','hi'] and manifest.get('scoring')=={'correct':{'numerator':1,'denominator':1},'incorrect':{'numerator':-1,'denominator':3},'blank':{'numerator':0,'denominator':1}},'invalid selected examination contract')
    ids=manifest.get('questionIds');require(isinstance(ids,list) and len(ids)==100 and len(set(ids))==100,'incorrect manifest id inventory')
    require(len(qrows)==200 and {r['id'] for r in qrows}==set(ids) and len({(r['id'],r['lang']) for r in qrows})==200,'row/manifest inventory mismatch')
    require(count_by_section=={'science':25,'quant':25,'reasoning':30,'general-awareness':20},'section count mismatch')
    byid={r['id']:r['section'] for r in qrows};expected_sections=[('science',25),('quant',25),('reasoning',30),('general-awareness',20)];require(manifest.get('sectionCounts')==[{'id':s,'count':n} for s,n in expected_sections],'manifest section schema mismatch');require([byid[i] for i in ids]==[s for s,n in expected_sections for _ in range(n)],'manifest ordered section mismatch')
    return {'commit':commit,'paper':paper,'aliases':sorted(aliases),'files':out,'rowManifest':[{k:v for k,v in r.items() if k not in ('text','options')} for r in qrows],'rows':qrows}
