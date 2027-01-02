"""Evidence-only exact multiset oracle against unmodified canonical parsers on sealed prior graph."""
import argparse,ast,json,gzip,re
from pathlib import Path
from hashlib import sha256
from collections import Counter,defaultdict
from raw_git_seal import GitObjects,strict_json,digest,require,seal_candidate,SealError
from full_raw_inventory import BatchRaw,jsonrows,mdrows,keyset,selected_pair_review_ok
from m02_raw_diagnostic import HEAD,PAPER,PREFIX,ALIASES,FILES

CANONICAL_PATH='deployment/railway/dedup_gate.py'

def oracle_functions(raw):
    # Compile only the two existing pure parser functions and their constants, not the canonical CLI or imports.
    source=ast.parse(raw.decode('utf8','strict'));selected=[];found=set()
    for n in source.body:
        if isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name) and n.targets[0].id in ('STEM_KEYS','OPT'):
            selected.append(n);found.add(n.targets[0].id)
        elif isinstance(n,ast.FunctionDef) and n.name in ('from_json','from_markdown'):
            selected.append(n);found.add(n.name)
    require(found=={'STEM_KEYS','OPT','from_json','from_markdown'},'canonical parser AST scope mismatch')
    ns={'re':re};exec(compile(ast.Module(body=selected,type_ignores=[]),'<verified-canonical-parser-functions>','exec'),ns)
    return ns['from_json'],ns['from_markdown']

def walk_path(graph,commit,path):
    tree=graph['commitRoots'][commit]['tree'];parts=path.split('/')
    for i,p in enumerate(parts):
        mode,oid=graph['rawTrees'][tree]['entries'][p]
        require(mode=='40000' if i<len(parts)-1 else mode in ('100644','100755'),'oracle raw graph path type mismatch');tree=oid
    return tree

def row_fp(st,opts):return digest({'stem':st,'orderedOptions':opts})

def run(repo,graph_path,receipt_path,output):
    graph_bytes=gzip.decompress(Path(graph_path).read_bytes());graph=strict_json(graph_bytes);prevbytes=Path(receipt_path).read_bytes();prev=strict_json(prevbytes);seal=prev.pop('receiptSha256');require(digest(prev)==seal and sha256(graph_bytes).hexdigest()==prev['inventoryGraphSha256'] and digest(graph['refMap'])==prev['snapshotSha256'],'prior graph/receipt/snapshot binding mismatch')
    require(prev['candidateHead']==HEAD,'unexpected candidate head');g=GitObjects(repo);selected=seal_candidate(g,graph['refMap'],HEAD,ALIASES,PREFIX,FILES,PAPER);crows=selected['rows'];ci=defaultdict(list)
    for c in crows:
        for k,v in keyset(c['text'],c['options']):
            if v:ci[k,v].append(c)
    main=graph['refMap']['refs/heads/main'];oid=walk_path(graph,main,CANONICAL_PATH);reader=BatchRaw(repo);raw=reader.read(oid,'blob');from_json,from_markdown=oracle_functions(raw)
    previous_unique={(a['sourceBlob'],a['ext'],a['sourceLocator'],a['sourceLang'],a['candidateId'],a['candidateLang'],a['kind']) for a in prev['allMatches']};old=Counter((b,e,c,l,k) for b,e,loc,sl,c,l,k in previous_unique);new=Counter();canonical_hits=Counter();parity_errors=[];counts=Counter();selected_checks={};prior_pairs={(a['sourceBlob'],a['ext'],a['sourceLocator'],a['sourceLang'],a['candidateId'],a['candidateLang'],a['kind']) for a in prev['allMatches'] if a['decision']=='selected_pair_options_REVIEW_ONLY'}
    for n,(b,meta) in enumerate(sorted(graph['scopeBlobs'].items())):
        data=reader.read(b,'blob');require(sha256(data).hexdigest()==meta['sha256'] and len(data)==meta['bytes'],'oracle raw blob fingerprint mismatch')
        for ext in meta['exts']:
            if ext=='.json':
                obj=strict_json(data);canonical=list(from_json(obj));rows=list(jsonrows(obj))
            else:
                t=data.decode('utf-8-sig','strict');canonical=list(from_markdown(t));rows=list(mdrows(t))
            a=Counter(row_fp(st,opts) for st,opts in canonical);z=Counter(row_fp(r['text'],r['options']) for r in rows);counts['blob_extension_pairs']+=1;counts['canonical_rows']+=len(canonical);counts['tagged_rows']+=len(rows)
            if a!=z:parity_errors.append({'blob':b,'ext':ext,'missingCanonical':sum((a-z).values()),'extraTagged':sum((z-a).values()),'missingFingerprints':dict(a-z),'extraFingerprints':dict(z-a)})
            for st,opts in canonical:
                for kind,key in keyset(st,opts):
                    if key:
                        for c in ci.get((kind,key),[]):canonical_hits[b,ext,c['id'],c['lang'],kind]+=1
            for r in rows:
                for kind,key in keyset(r['text'],r['options']):
                    if key:
                        for c in ci.get((kind,key),[]):
                            new[b,ext,c['id'],c['lang'],kind]+=1
                            identity=(b,ext,r['locator'],r['lang'],c['id'],c['lang'],kind)
                            if identity in prior_pairs:
                                selected_checks[identity]=selected_pair_review_ok({'kind':kind,'candidateOrderedOptionsSha256':digest(c['options']),'sourceOrderedOptionsSha256':digest(r['options']),'candidateAnswer':c['answer'],'sourceAnswer':r.get('answer')})
        if (n+1)%2000==0:print('oracle blobs',n+1,'canonical rows',counts['canonical_rows'],'parity errors',len(parity_errors),flush=True)
    reader.close();missing=canonical_hits-new;extra=new-canonical_hits;old_missing=old-new;old_extra=new-old;pair_pass=sum(selected_checks.values());pair_occurrences=sum(1 for m in prev['allMatches'] if m['decision']=='selected_pair_options_REVIEW_ONLY' and selected_checks.get((m['sourceBlob'],m['ext'],m['sourceLocator'],m['sourceLang'],m['candidateId'],m['candidateLang'],m['kind']),False))
    out={'status':'HELD_PRIOR_SNAPSHOT_CANONICAL_PARSER_ORACLE_NOT_RELEASE','priorSnapshotSha256':prev['snapshotSha256'],'priorInventoryGraphSha256':prev['inventoryGraphSha256'],'priorRawReceiptSha256':sha256(prevbytes).hexdigest(),'canonicalParserSourceCommit':main,'canonicalParserBlob':oid,'canonicalParserSha256':sha256(raw).hexdigest(),'counts':dict(counts),'parityErrors':parity_errors,'missingCanonicalMatchCounts':sum(missing.values()),'extraTaggedMatchCounts':sum(extra.values()),'canonicalMatchCounts':sum(canonical_hits.values()),'taggedMatchCounts':sum(new.values()),'previousReceiptUniqueMatchCounts':sum(old.values()),'priorMissingAfterCorrection':sum(old_missing.values()),'priorExtraAfterCorrection':sum(old_extra.values()),'selectedPriorPairUniqueChecks':len(selected_checks),'selectedPriorPairUniquePassed':pair_pass,'selectedPriorPairOccurrenceChecksPassed':pair_occurrences,'releaseAuthorized':False,'optionalClauseEnabled':False,'historicalExemptionsAuthorized':0,'freshRefClaim':False,'canonicalGateStatus':'RED; unchanged'};out['summarySha256']=digest(out);Path(output).write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(out)
    return 1 if not parity_errors and not missing and not extra and not old_missing and not old_extra and pair_pass==len(prior_pairs) and pair_occurrences==20 else 2

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--repo',required=True);p.add_argument('--graph',required=True);p.add_argument('--receipt',required=True);p.add_argument('--output',required=True);a=p.parse_args();raise SystemExit(run(a.repo,a.graph,a.receipt,a.output))
