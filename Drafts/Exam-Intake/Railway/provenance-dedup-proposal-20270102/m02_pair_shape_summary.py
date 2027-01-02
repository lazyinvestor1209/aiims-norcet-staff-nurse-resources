"""Summarise a sealed scoped diagnostic; inspect optional-clause shape with strict default disabled."""
import argparse,json
from hashlib import sha256
from pathlib import Path
from raw_git_seal import GitObjects,require,digest,question_rows,strict_json
from historical_pair_clause import LocalePin,assess
from m02_raw_diagnostic import FILES,HEAD,PAPER,PREFIX,ALIASES,HISTORICAL

def pin(source,row,status):
    return LocalePin(source['ref'],source['commit'],source['path'],source['blob'],row['paper'],row['id'],row['lang'],status,row['fullRowSha256'],row['localeSha256'],tuple(row['options']),row['answer'])

def parse_sealed_receipt(raw):
    r=strict_json(raw);require(isinstance(r,dict),'malformed diagnostic receipt');saved=r.pop('receiptSha256',None);require(isinstance(saved,str) and digest(r)==saved,'diagnostic receipt content seal mismatch');return r,saved

def summary(repo,receipt):
    raw=Path(receipt).read_bytes();r,saved=parse_sealed_receipt(raw);require(r['candidate']['commit']==HEAD and r['candidate']['aliases']==sorted(ALIASES),'unexpected candidate scope');require(r['snapshotSha256']==digest(r['refMap']),'snapshot digest mismatch')
    g=GitObjects(repo);selected={};hist={}
    for f in r['candidate']['files']:
        name=f['path'][len(PREFIX):];require(FILES.get(name)==f['blob'],'selected pinned blob mismatch');oid,blob=g.blob(HEAD,f['path'],f['blob']);require(sha256(blob).hexdigest()==f['rawSha256'],'selected raw digest mismatch')
        if name in ('science.json','quant.json','reasoning.json','general-awareness.json'):
            source={'ref':ALIASES[0],'commit':HEAD,'path':f['path'],'blob':oid}
            for row in question_rows(blob,PAPER):selected[row['id'],row['lang']]=pin(source,row,'selected')
    details=[]
    for b in r['blockers']:
        require(b.get('decision')=='blocked_distinct_or_cross_locale' and b.get('kind')=='options','unexpected blocker classification; do not summarise as pair')
        oldsrc={'ref':b['sourceRef'],'commit':b['sourceCommit'],'path':b['sourcePath'],'blob':b['sourceBlob']};require(HISTORICAL.get(oldsrc['path'])==(oldsrc['blob'],oldsrc['commit']),'historical source not exact proposed pin');require(r['refMap'].get(oldsrc['ref'])==oldsrc['commit'],'historical ref not in snapshot')
        hkey=tuple(oldsrc.values());
        if hkey not in hist:
            _,blob=g.blob(oldsrc['commit'],oldsrc['path'],oldsrc['blob']);hist[hkey]={(x['id'],x['lang']):pin(oldsrc,x,'historical') for x in question_rows(blob,PAPER)}
        c=selected[b['candidateId'],b['candidateLang']];cp=selected[b['candidateId'],b['sourceLang']];h=hist[hkey][b['sourceId'],b['sourceLang']];hp=hist[hkey][b['sourceId'],b['candidateLang']]
        require(c.locale==b['candidateLocaleSha256'] and h.locale==b['sourceLocaleSha256'],'receipt locale digest differs from verified raw row')
        # This declares a hypothetical pair only to evaluate shape. There is deliberately NO reviewed receipt, NO enable flag.
        records={x.key:x for x in (c,cp,h,hp)};d=assess(c,cp,h,hp,b['kind'],verified_raw_records=records,selected_manifest_pairs={c.logical:frozenset([c.key,cp.key])},declared_historical_pairs={h.physical:frozenset([h.key,hp.key])},independently_verified_receipts={},policy_enabled=False)
        require(d['fixtureDecision']=='BLOCK' and not d['admissionAuthorized'],'strict policy unexpectedly permitted case')
        details.append({**b,'selectedPairLocaleDigests':[c.locale,cp.locale],'historicalPairLocaleDigests':[h.locale,hp.locale],'selectedFullRowDigest':c.full_row,'historicalFullRowDigest':h.full_row,'mechanicallyEligibleIfIndependentlyApproved':bool(d.get('mechanicalShapeEligible')),'strictDefault':d['reason'],'hypotheticalReviewKey':d.get('reviewKey'),'independentAdmissionReceipt':None,'authorized':False})
    out={'status':'HELD_NOT_RELEASE','scope':r['scope'],'strictDefault':'all historical opposite-locale matches block; no optional policy enabled','snapshotSha256':r['snapshotSha256'],'refs':r['refs'],'rawDiagnosticContentSeal':saved,'rawReceiptFileSha256':sha256(raw).hexdigest(),'candidate':{'head':HEAD,'aliases':sorted(ALIASES),'files':r['candidate']['files'],'localeRows':len(r['candidate']['rowManifest']),'rowManifestSha256':digest(r['candidate']['rowManifest']),'heldLocaleRows':sum(not x['reviewed'] for x in r['candidate']['rowManifest'])},'historicalFiles':[{'path':f['path'],'blob':f['blob'],'commit':f['commit'],'rawSha256':f['rawSha256'],'localeRows':len(f['rowFingerprints']),'rowManifestSha256':digest(f['rowFingerprints'])} for f in r['historicalFiles']],'everyScopedOccurrence':r['occurrences'],'matchCounts':r['matchCounts'],'blockedOppositeLocaleOptions':details,'mechanicalShapeEligibleCount':sum(x['mechanicallyEligibleIfIndependentlyApproved'] for x in details),'independentAdmissionApprovedCount':0,'canonicalGateStatus':'RED (unchanged)','remainingGates':['Full public reference corpus raw authenticated acquisition and parser coverage; scoped path inventory does not prove no unscoped alias or distinct duplicate.','Owner-reviewed, independently authenticated immutable raw source/locale pair registry and optional policy decision; no receipt provided.','Canonical production integration with independent review; no release authorization.']};out['summarySha256']=digest(out);return out

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--repo',required=True);a.add_argument('--receipt',required=True);a.add_argument('--output',required=True);x=a.parse_args();s=summary(x.repo,x.receipt);Path(x.output).write_text(json.dumps(s,ensure_ascii=False,sort_keys=True,indent=2)+'\n');print('strict blocked',len(s['blockedOppositeLocaleOptions']),'mechanical shape',s['mechanicalShapeEligibleCount'],'authorized',s['independentAdmissionApprovedCount'],'summary',s['summarySha256'])
