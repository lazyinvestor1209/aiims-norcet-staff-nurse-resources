"""OPTIONAL, DISABLED, FIXTURE-ONLY policy proposal. No production imports or admission."""
from dataclasses import dataclass
from raw_git_seal import digest
from prototype import sha_ok,ref_ok,path_ok,norm
import re

@dataclass(frozen=True)
class LocalePin:
    ref:str;commit:str;path:str;blob:str;paper:str;qid:str;lang:str;status:str
    full_row:str;locale:str;options:tuple;answer:int
    @property
    def physical(self):return self.ref,self.commit,self.path,self.blob,self.paper,self.qid,self.status,self.full_row
    @property
    def key(self):return self.physical+(self.lang,self.locale)
    @property
    def logical(self):return self.paper,self.qid

def hash256(x):return isinstance(x,str) and re.fullmatch(r'[0-9a-f]{64}',x) is not None

def well_formed(r):
    return ref_ok(r.ref) and sha_ok(r.commit) and sha_ok(r.blob) and path_ok(r.path) and bool(r.paper) and bool(r.qid) and r.lang in ('en','hi') and r.status in ('selected','historical') and hash256(r.full_row) and hash256(r.locale) and type(r.answer) is int and 0<=r.answer<4 and len(r.options)==4 and all(isinstance(v,str) and v.strip() for v in r.options)

def pair_digest(a,b):
    # Exact order-independent locale identities. Source refs, commits and raw fingerprints are included.
    return digest(sorted([a.key,b.key],key=lambda x:x[-2]))

def review_key(candidate,candidate_pair,old,old_pair):return digest({'selectedPair':pair_digest(candidate,candidate_pair),'historicalPair':pair_digest(old,old_pair),'rule':'historical-opposite-locale-options-only-v1'})

def assess(candidate,candidate_pair,old,old_pair,kind,*,verified_raw_records,selected_manifest_pairs,declared_historical_pairs,independently_verified_receipts,policy_enabled=False):
    """Returns fixture diagnostics only. `independently_verified_receipts` is a TRUSTED caller boundary,
    NOT a Boolean from Git source; a future authenticated admission system must verify it externally.
    Strict default remains blocked; never called by the current gate or existing prototype.
    """
    def block(reason):return {'fixtureDecision':'BLOCK','reason':reason,'admissionAuthorized':False}
    if kind!='options':return block('non-option-match')
    rows=(candidate,candidate_pair,old,old_pair)
    if not all(well_formed(r) and verified_raw_records.get(r.key)==r for r in rows):return block('unverified-raw-pin')
    if candidate.status!='selected' or candidate_pair.status!='selected' or old.status!='historical' or old_pair.status!='historical':return block('wrong-version-status')
    if not all(r.logical==candidate.logical for r in rows):return block('different-logical-question')
    if not (candidate.lang!=old.lang and candidate_pair.lang==old.lang and old_pair.lang==candidate.lang):return block('not-exact-bilingual-counterparts')
    if candidate.physical!=candidate_pair.physical or old.physical!=old_pair.physical:return block('different-physical-source-version')
    if selected_manifest_pairs.get(candidate.logical)!=frozenset([candidate.key,candidate_pair.key]):return block('unselected-candidate-pair')
    if declared_historical_pairs.get(old.physical)!=frozenset([old.key,old_pair.key]):return block('undeclared-historical-pair')
    if len(set(map(norm,candidate.options)))!=4 or sum(len(norm(x)) for x in candidate.options)<=40 or not all(r.options==candidate.options and r.answer==candidate.answer for r in rows):return block('ordered-options-or-key-mismatch')
    rk=review_key(*rows)
    if policy_enabled is not True:return {'fixtureDecision':'BLOCK','reason':'disabled-strict-default','reviewKey':rk,'mechanicalShapeEligible':True,'admissionAuthorized':False}
    receipt=independently_verified_receipts.get(rk)
    if not hash256(receipt):return {'fixtureDecision':'BLOCK','reason':'independent-reviewed-admission-receipt-required','reviewKey':rk,'mechanicalShapeEligible':True,'admissionAuthorized':False}
    return {'fixtureDecision':'WOULD_ALLOW_ONLY_IN_HYPOTHETICAL_INTEGRATION','reviewKey':rk,'verifiedReceiptDigest':receipt,'admissionAuthorized':False}
