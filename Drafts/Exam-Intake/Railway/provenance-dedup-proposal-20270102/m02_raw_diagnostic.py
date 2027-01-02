"""Exact public M02 selected/old-evidence raw proof. Scope is NOT the full comparator corpus."""
import argparse,json,subprocess
from collections import defaultdict,Counter
from pathlib import Path
from raw_git_seal import GitObjects,SealError,require,snapshot_equal,seal_candidate,question_rows,digest
from prototype import Row,keys

URL='https://github.com/lazyinvestor1209/aiims-norcet-staff-nurse-resources.git'
HEAD='3d5ead22c8aa4e13cf6e908aad86f06c3a8c9bfb'
PAPER='rrb-level1-cen09-2025-cbt-mock-02'
PREFIX='Drafts/Exam-Intake/Railway/rrb-level1-cbt-m02-reviewed-candidate-20270102/'
ALIASES=['refs/heads/railway/rrb-m02-reviewed-held-20270102','refs/pull/1140/head']
FILES={'science.json':'db069991a8cfdff99beec68e52b7b599044baee0','quant.json':'9d90ff474a640e72b60cfe8ca47a47cfb87f4401','reasoning.json':'3c7f9ca969fe592b71caaa03c544512ccd290394','general-awareness.json':'eec62d7f0628e4aa642e70a3019011bb77bfb71e','manifest.json':'cf8141816210673c6b5d8a0d57363a3c0a5dde7a','profile.json':'1a7d050c189c74c2b74d1ea00d3d4b71e9a808f3'}
HISTORICAL={ # exact proposed evidence identity; never an authorized production exemption
 'evidence/railway/2026-12-30/rrb-level1-cbt-mock02-general-awareness.json':('6a3242b7da8e71dd9cf769def845ac4868c9c48d','d01c387bfbc2f9342f2d1e43d81a574ef10fc673'),
 'evidence/railway/2026-12-30/rrb-level1-cbt-m02-quant.json':('abb2d310c304114e8de7b677ce4cb2bfd6a4c131','4a01eed97dc5693f87269e2d338d26265fbd39ac'),
 'evidence/railway/2026-12-30/rrb-level1-cbt-mock02-reasoning.json':('31c5727bc40d8d905849c02c3c4c1974d1020b62','15be06949bcd100aa0c591ccf5f64989d3a43084'),
 'evidence/railway/2026-12-30/rrb-level1-cbt-m02-reviewed/general-awareness.json':('e636c3df6152b17bbb8f393981686563296f9902','9211bc900e3e90a6bf8954713064fedca09746a8'),
 'evidence/railway/2026-12-30/rrb-level1-cbt-m02-reviewed/quant.json':('64d912d31d0ebcf79eb162420af71bb39eacd658','9211bc900e3e90a6bf8954713064fedca09746a8'),
 'evidence/railway/2026-12-30/rrb-level1-cbt-m02-reviewed/reasoning.json':('5c3aaf6a2e64536782283b130875c216c0dd87c9','9211bc900e3e90a6bf8954713064fedca09746a8'),
 'evidence/railway/2026-12-30/rrb-level1-cbt-m02-reviewed/science.json':('93c443716c801820fa2a4f4aa7e9bdf2507c8325','9211bc900e3e90a6bf8954713064fedca09746a8'),
 'evidence/railway/2026-12-30/rrb-level1-cbt-mock02-science.json':('eb6e1f847fa84522a956ec578b72f7aa8841e956','04035a8a4e0784540eaf8ccb441b042b9afee0c5')}

def row_keys(r):return keys(Row(r['paper'],r['id'],r['lang'],'','','','','',r['text'],tuple(r['options']),r['answer']))

def run(repo):
    g=GitObjects(repo);before=g.remote_snapshot(URL);fetched=g.local_snapshot();snapshot_equal(before,fetched,before)
    print('advertised exact refs',len(before),flush=True)
    candidate=seal_candidate(g,before,HEAD,ALIASES,PREFIX,FILES,PAPER);selected=candidate.pop('rows');print('verified selected locales',len(selected),flush=True)
    paths={PREFIX+n for n in FILES}|set(HISTORICAL);scope=g.scoped_occurrences(before,paths);print('verified scoped occurrences',len(scope),flush=True)
    blockers=[];historical_files=[];hist_rows={}
    for name,(oid,commit) in sorted(HISTORICAL.items()):
        matched=[x for x in scope if x['path']==name and x['blob']==oid and x['commit']==commit]
        require(matched,'pinned evidence commit/path/blob vanished from advertised refs')
        oid2,raw=g.blob(commit,name,oid);rows=question_rows(raw,PAPER);require(oid==oid2 and {r['id'] for r in rows}<={r['id'] for r in selected},'historical row differs from selected paper identity')
        hist_rows[name]=rows;historical_files.append({'path':name,'blob':oid,'commit':commit,'rawSha256':matched[0]['rawSha256'],'rowFingerprints':[{k:v for k,v in r.items() if k not in ('text','options')} for r in rows]})
    for x in scope:
        if x['path'].startswith(PREFIX):
            if not (x['ref'] in ALIASES and x['commit']==HEAD and x['blob']==FILES[x['path'][len(PREFIX):]]):blockers.append({'kind':'unselected_candidate_occurrence','source':x})
            x['status']='selected-exact-alias' if x['ref'] in ALIASES and x['commit']==HEAD and x['blob']==FILES[x['path'][len(PREFIX):]] else 'unselected-candidate'
        else:
            oid,commit=HISTORICAL[x['path']]
            # This only identifies review candidates. Additional refs/commits carrying the same old blob are not automatically authorized.
            x['status']='historical-exact-pin-review-candidate' if x['blob']==oid and x['commit']==commit else 'unapproved-historical-occurrence'
            if x['status']=='unapproved-historical-occurrence':blockers.append({'kind':'unapproved_historical_occurrence','source':x})
    index=defaultdict(list)
    for source in scope:
        if source['status']=='selected-exact-alias' and source['path'].split('/')[-1] in ('science.json','quant.json','reasoning.json','general-awareness.json'):
            _,raw=g.blob(source['commit'],source['path'],source['blob']);rr=question_rows(raw,PAPER)
        elif source['status']=='historical-exact-pin-review-candidate':rr=hist_rows[source['path']]
        else:continue
        for r in rr:
            for k,v in row_keys(r):
                if v:index[k,v].append((source,r))
    counts=Counter();match_receipts=[]
    for c in selected:
        for kind,key in row_keys(c):
            if not key:continue
            for source,other in index[kind,key]:
                same=c['id']==other['id'] and c['paper']==other['paper'];same_lang=c['lang']==other['lang']
                if source['status']=='selected-exact-alias' and same and same_lang and c['fullRowSha256']==other['fullRowSha256'] and c['localeSha256']==other['localeSha256']:decision='selected_exact_self_alias'
                elif source['status']=='selected-exact-alias' and same and not same_lang and kind=='options' and c['options']==other['options'] and c['answer']==other['answer']:decision='selected_paired_options_alias'
                elif source['status']=='historical-exact-pin-review-candidate' and same and same_lang:decision='historical_same_language_review_candidate_NOT_AUTHORIZED'
                else:decision='blocked_distinct_or_cross_locale'
                counts[decision]+=1;item={'candidateId':c['id'],'candidateLang':c['lang'],'candidateLocaleSha256':c['localeSha256'],'kind':kind,'sourceRef':source['ref'],'sourceCommit':source['commit'],'sourcePath':source['path'],'sourceBlob':source['blob'],'sourceId':other['id'],'sourceLang':other['lang'],'sourceLocaleSha256':other['localeSha256'],'decision':decision};match_receipts.append(item)
                if decision=='blocked_distinct_or_cross_locale':blockers.append(item)
    after=g.remote_snapshot(URL);snapshot_sha=snapshot_equal(before,g.local_snapshot(),after)
    # Preserve every scoped occurrence and match, including unapproved aliases. Seal snapshot and selection metadata.
    report={'status':'HELD_SCOPED_RAW_DIAGNOSTIC_NOT_RELEASE','scope':'All advertised ref SHAs before/after, raw authenticated selected M02 files and eight exact old evidence paths only; NOT full corpus enumeration or owner approval','snapshotSha256':snapshot_sha,'refs':len(before),'refMap':before,'candidate':candidate,'historicalFiles':historical_files,'occurrences':scope,'matchCounts':dict(counts),'matches':match_receipts,'blockers':blockers};report['receiptSha256']=digest(report);return report

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--repo',required=True);a.add_argument('--output',required=True);args=a.parse_args()
    try:
        r=run(args.repo);Path(args.output).write_text(json.dumps(r,ensure_ascii=False,sort_keys=True,indent=1)+'\n');print({k:r[k] for k in ['status','snapshotSha256','refs','matchCounts','receiptSha256']});print('blockers',len(r['blockers']),'scoped occurrences',len(r['occurrences']));print('NO RELEASE PASS')
    except (SealError,ValueError,UnicodeError,subprocess.SubprocessError) as e:
        print('FAIL CLOSED:',type(e).__name__,str(e));raise SystemExit(2)
