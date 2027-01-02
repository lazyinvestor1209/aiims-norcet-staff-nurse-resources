"""Held evidence-only raw Git comparator inventory, canonical .json/.md/.txt scope.
No production import, admission, or optional clause activation. Raw graph is sealed locally.
"""
import argparse,json,os,re,subprocess,gzip
from collections import defaultdict,Counter
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from raw_git_seal import GitObjects,SealError,require,verify_object,strict_json,digest,snapshot_equal,seal_candidate
from m02_raw_diagnostic import URL,HEAD,PAPER,PREFIX,ALIASES,FILES,HISTORICAL
from prototype import norm

EXT={'.json','.md','.txt'}
STEM_KEYS=('stem','question','q','prompt','questionText','question_text','text')
OPT=re.compile(r'^\s*(?:[-*+]\s+)?(?:\*\*)?\(?([A-Da-d])[.):](?:\*\*)?\s+(.*)$')

def keyset(st,opts):
    s=norm(st);o=tuple(sorted(map(norm,opts)))
    return [('exact',s),('masked',re.sub(r'\d+','#',s)),('options',o if len(o)==4 and sum(map(len,o))>40 else None)]

class BatchRaw:
    def __init__(self,repo):
        env=os.environ.copy();env['GIT_NO_REPLACE_OBJECTS']='1';env['GIT_TERMINAL_PROMPT']='0'
        self.proc=subprocess.Popen(['git','-C',repo,'cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,env=env)
        self.count=Counter();self.bytes=Counter()
    def read(self,oid,kind):
        self.proc.stdin.write((oid+'\n').encode('ascii'));self.proc.stdin.flush();h=self.proc.stdout.readline().split();require(len(h)==3 and h[0].decode()==oid and h[1].decode()==kind,'batch raw object header mismatch');size=int(h[2]);require(size>=0,'negative raw object bytes');raw=self.proc.stdout.read(size);require(len(raw)==size and self.proc.stdout.read(1)==b'\n','truncated raw object');verify_object(kind,oid,raw);self.count[kind]+=1;self.bytes[kind]+=size;return raw
    def close(self):
        self.proc.stdin.close();code=self.proc.wait();self.proc.stdout.close();require(code==0,'git batch process failed')

def parse_tree(raw):
    p=0;rows={}
    while p<len(raw):
        space=raw.find(b' ',p);nul=raw.find(b'\0',space+1);require(space>p and nul>space and nul+21<=len(raw),'malformed raw tree')
        mode=raw[p:space].decode('ascii','strict');name=raw[space+1:nul].decode('utf8','strict');child=raw[nul+1:nul+21].hex();p=nul+21
        require(name not in ('','.','..') and '/' not in name and '\\' not in name and all(ord(c)>=32 and ord(c)!=127 for c in name) and name not in rows,'malformed or duplicate raw tree entry');require(mode in ('40000','100644','100755','120000','160000'),'unknown tree mode');rows[name]=(mode,child)
    require(p==len(raw),'trailing raw tree bytes');return rows

def mdrows(text):
    # Same stem/options extraction contract as canonical railway dedup_gate.py. Record line index too.
    lines=text.split('\n')
    for i,line in enumerate(lines):
        m=OPT.match(line)
        if not (m and m[1] in 'Aa'):continue
        vals=[m[2]]
        for nxt in lines[i+1:i+14]:
            n=OPT.match(nxt)
            if len(vals)<4 and n and n[1].upper()=='ABCD'[len(vals)]:vals.append(n[2])
        stem=[]
        for prev in reversed(lines[max(0,i-25):i]):
            p=prev.strip()
            if p.startswith(('<details','</details')):break
            if p and not p.startswith(('|','---','![')):
                stem.insert(0,p)
                if re.match(r'^(#|\*\*\s*Q|(Q\s*)?\d+[.)])',p):break
        st=re.sub(r'^[#\s]*\**\s*(PYQ|Question|Q)?\s*\d+\s*[.):\-]*\**\s*','',' '.join(stem))
        if len(vals)==4 and st:yield {'id':'','paper':'','lang':'unknown','locator':'line:'+str(i+1),'text':st,'options':vals,'rowSha256':digest({'stem':st,'options':vals})}

def jsonrows(o,ident='',paper='',lang='unknown',loc='$',parent_row_digest=None,parent_answer=None):
    # Retain ancestry without claiming unknown source IDs are approved lineage.
    if isinstance(o,dict):
        i=o.get('id',o.get('questionId',ident));ident=i if isinstance(i,str) else '';p=o.get('mockId',o.get('paperId',paper));paper=p if isinstance(p,str) else ''
        opts=o.get('options') or o.get('choices');st=next((o[k] for k in STEM_KEYS if o.get(k)),None);answer=o.get('answer',parent_answer);answer=answer if type(answer) is int else None
        vals=[]
        if isinstance(st,dict):vals=[(l,s,opts.get(l,opts) if isinstance(opts,dict) else opts) for l,s in st.items() if isinstance(s,str)]
        elif isinstance(st,str):vals=[(lang,st,opts)]
        own_digest=None
        for l,s,v in vals:
            v=list(v.values()) if isinstance(v,dict) else v
            if isinstance(v,list) and len(v)>=2:
                # Canonical from_json has no explicit language when stem is a string, even under translations.hi.
                # Keep inherited provenance label separate from option extraction fallback.
                fallback=(l or 'en') if isinstance(st,dict) else 'en'
                v=[x.get('text',x.get(fallback,'')) if isinstance(x,dict) else x for x in v]
                if own_digest is None:own_digest=digest(o)
                # Candidate-style JSON rows are English at root and Hindi under translations.hi.
                label=l if l!='unknown' else ('en' if isinstance(o.get('translations'),dict) and 'hi' in o['translations'] else 'unknown')
                yield {'id':ident,'paper':paper,'lang':label,'locator':loc,'text':s,'options':v,'rowSha256':own_digest,'parentRowSha256':parent_row_digest,'answer':answer}
        inherited=own_digest or parent_row_digest
        for k,v in o.items():yield from jsonrows(v,ident,paper,k if k in ('en','hi') else lang,loc+'/'+str(k).replace('~','~0').replace('/','~1'),inherited,answer)
    elif isinstance(o,list):
        for n,v in enumerate(o):yield from jsonrows(v,ident,paper,lang,loc+'/'+str(n),parent_row_digest,parent_answer)

def selected_pair_review_ok(a):
    # Review-only category, never a release exemption. Literal ordered option strings and key must agree.
    return a.get('kind')=='options' and a.get('candidateOrderedOptionsSha256')==a.get('sourceOrderedOptionsSha256') and isinstance(a.get('candidateOrderedOptionsSha256'),str) and type(a.get('candidateAnswer')) is int and type(a.get('sourceAnswer')) is int and 0<=a['candidateAnswer']<4 and a['candidateAnswer']==a['sourceAnswer']

def run(repo,graph_path,receipt_path):
    g=GitObjects(repo);before=g.remote_snapshot(URL);snapshot_equal(before,g.local_snapshot(),before);require(g.cmd('rev-parse','--show-object-format').strip()==b'sha1','unsupported object format')
    selected=seal_candidate(g,before,HEAD,ALIASES,PREFIX,FILES,PAPER);crows=selected.pop('rows');ci=defaultdict(list)
    for q in crows:
        for kind,key in keyset(q['text'],q['options']):
            if key:ci[kind,key].append(q)
    print('exact ref snapshot',len(before),'candidate locales',len(crows),flush=True)
    reader=BatchRaw(repo);trees={};root_by_commit={};blob_exts=defaultdict(set);nonregular=[]
    def visit(oid):
        if oid in trees:return
        raw=reader.read(oid,'tree');entries=parse_tree(raw);trees[oid]={'rawSha256':sha256(raw).hexdigest(),'entries':entries}
        for name,(mode,child) in entries.items():
            if mode=='40000':visit(child)
            else:
                ext=Path(name).suffix
                if ext in EXT:
                    if mode not in ('100644','100755'):nonregular.append({'tree':oid,'name':name,'mode':mode,'oid':child})
                    else:blob_exts[child].add(ext)
    for commit in sorted(set(before.values())):
        raw=reader.read(commit,'commit');line=raw.split(b'\n',1)[0];require(re.fullmatch(rb'tree [0-9a-f]{40}',line) is not None,'bad raw commit root');root=line[5:].decode();root_by_commit[commit]={'tree':root,'rawSha256':sha256(raw).hexdigest()};visit(root)
    print('raw commit roots',len(root_by_commit),'raw trees',len(trees),'scope blob versions',len(blob_exts),'nonregular scope',len(nonregular),flush=True)
    @lru_cache(maxsize=None)
    def stats(oid):
        counts=Counter()
        for name,(mode,child) in trees[oid]['entries'].items():
            if mode=='40000':counts.update(stats(child))
            else:counts[Path(name).suffix if Path(name).suffix in EXT else 'out_of_scope']+=1
        return counts
    refcounts=Counter()
    for ref,c in before.items():refcounts.update(stats(root_by_commit[c]['tree']))
    byblob=defaultdict(list);blob_meta={};unreadable=[];parsercounts=Counter();records=0
    for n,(oid,exts) in enumerate(sorted(blob_exts.items())):
        raw=reader.read(oid,'blob');blob_meta[oid]={'sha256':sha256(raw).hexdigest(),'bytes':len(raw),'exts':sorted(exts)}
        for ext in sorted(exts):
            try:
                rows=jsonrows(strict_json(raw)) if ext=='.json' else mdrows(raw.decode('utf-8-sig','strict'))
                for a in rows:
                    records+=1;parsercounts[ext]+=1
                    for kind,key in keyset(a['text'],a['options']):
                        if not key:continue
                        for c in ci.get((kind,key),[]):byblob[oid].append({'candidateId':c['id'],'candidateLang':c['lang'],'candidateLocaleSha256':c['localeSha256'],'kind':kind,'sourceId':a['id'],'sourcePaper':a['paper'],'sourceLang':a['lang'],'sourceLocator':a['locator'],'sourceRowSha256':a['rowSha256'],'sourceParentRowSha256':a.get('parentRowSha256'),'candidateOrderedOptionsSha256':digest(c['options']),'sourceOrderedOptionsSha256':digest(a['options']),'candidateAnswer':c['answer'],'sourceAnswer':a.get('answer'),'ext':ext})
            except (ValueError,UnicodeError,TypeError,RecursionError) as e:unreadable.append({'blob':oid,'ext':ext,'error':type(e).__name__+': '+str(e)[:160]})
        if (n+1)%2000==0:print('blobs',n+1,'parsed records',records,'matching blobs',len(byblob),'unreadable',len(unreadable),flush=True)
    match_oids=set(byblob)|{x['blob'] for x in unreadable};matches=[];unreadable_locations=[]
    @lru_cache(maxsize=None)
    def relevant(oid):
        out=[]
        for name,(mode,child) in trees[oid]['entries'].items():
            if mode=='40000':out.extend((name+'/'+p,b) for p,b in relevant(child))
            elif child in match_oids and Path(name).suffix in EXT:out.append((name,child))
        return out
    seen=set();counts=Counter()
    for ref,cmt in sorted(before.items()):
        for path,oid in relevant(root_by_commit[cmt]['tree']):
            ext=Path(path).suffix
            for bad in unreadable:
                if bad['blob']==oid and bad['ext']==ext:unreadable_locations.append({**bad,'ref':ref,'commit':cmt,'path':path})
            for a in byblob.get(oid,[]):
                if a['ext']!=ext:continue
                key=(ref,cmt,path,oid,a['candidateId'],a['candidateLang'],a['sourceLocator'],a['sourceLang'],a['kind']);require(key not in seen,'duplicate raw match occurrence');seen.add(key)
                same=a['candidateId']==a['sourceId'] and a['sourcePaper']==PAPER;same_lang=a['candidateLang']==a['sourceLang']
                selected_identity=(path.startswith(PREFIX) and FILES.get(path[len(PREFIX):])==oid and cmt==HEAD and ref in ALIASES and same)
                historical_identity=(path in HISTORICAL and HISTORICAL[path]==(oid,cmt) and same)
                if selected_identity and same_lang:decision='selected_same_language_REVIEW_ONLY'
                elif selected_identity and not same_lang and selected_pair_review_ok(a):decision='selected_pair_options_REVIEW_ONLY'
                elif historical_identity and same_lang:decision='historical_same_language_NOT_AUTHORIZED'
                elif historical_identity:decision='historical_cross_locale_BLOCK'
                else:decision='unrelated_or_unresolved_BLOCK'
                counts[decision]+=1;matches.append({**a,'sourceRef':ref,'sourceCommit':cmt,'sourcePath':path,'sourceBlob':oid,'decision':decision})
    reader.close();after=g.remote_snapshot(URL);snapshot_sha=snapshot_equal(before,g.local_snapshot(),after)
    graph={'scope':'canonical .json/.md/.txt regular blobs, exact raw commit/tree/blob SHA-1 verified and SHA-256 fingerprinted; other suffixes are metadata only','refMap':before,'commitRoots':root_by_commit,'rawTrees':trees,'scopeBlobs':blob_meta}
    graph_sha=digest(graph);data=json.dumps(graph,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode();require(sha256(data).hexdigest()==graph_sha,'inventory graph canonical mismatch');Path(graph_path).write_bytes(gzip.compress(data,mtime=0))
    report={'status':'HELD_FULL_CANONICAL_SCOPE_RAW_INVENTORY_NOT_RELEASE','scope':graph['scope'],'snapshotSha256':snapshot_sha,'inventoryGraphSha256':graph_sha,'inventoryGraphGzipSha256':sha256(Path(graph_path).read_bytes()).hexdigest(),'refCount':len(before),'uniqueCommitCount':len(root_by_commit),'verifiedTreeCount':len(trees),'verifiedBlobCount':len(blob_meta),'rawObjects':dict(reader.count),'rawBytes':dict(reader.bytes),'perRefPathOccurrenceCounts':dict(refcounts),'parserRecords':records,'parserCounts':dict(parsercounts),'candidateHead':HEAD,'candidateLocaleRows':len(crows),'matchCounts':dict(counts),'allMatches':matches,'unreadable':unreadable,'unreadableLocations':unreadable_locations,'nonregularScopeEntries':nonregular,'independentRegistryAuthorized':0,'canonicalGateStatus':'RED; unchanged','releaseAuthorized':False,'limitations':'Canonical extension/parser scope only. No semantic uniqueness claim, no source identity approval, no optional policy enable. Raw graph keeps every path via verified tree DAG/ref map; non-scope code/assets not comparator parsed.'}
    report['receiptSha256']=digest(report);Path(receipt_path).write_text(json.dumps(report,ensure_ascii=False,sort_keys=True,indent=1)+'\n');print({k:report[k] for k in ['status','snapshotSha256','inventoryGraphSha256','refCount','uniqueCommitCount','verifiedTreeCount','verifiedBlobCount','parserRecords','matchCounts','receiptSha256']},flush=True);print('unreadable',len(unreadable),'nonregular',len(nonregular),'unrelated',counts['unrelated_or_unresolved_BLOCK'],'NO RELEASE PASS',flush=True)
    return 2 if unreadable or nonregular or counts['unrelated_or_unresolved_BLOCK'] else 1 # diagnostic complete but strict gate remains held

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--repo',required=True);a.add_argument('--graph',required=True);a.add_argument('--receipt',required=True);x=a.parse_args()
    try:raise SystemExit(run(x.repo,x.graph,x.receipt))
    except (SealError,ValueError,UnicodeError,subprocess.SubprocessError) as e:print('FAIL CLOSED:',type(e).__name__,str(e));raise SystemExit(2)
