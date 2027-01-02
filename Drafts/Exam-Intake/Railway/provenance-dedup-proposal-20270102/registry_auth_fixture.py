"""Test-only detached two-reviewer signature protocol. No real keys, admission, or policy activation."""
from datetime import datetime,timezone,timedelta
from hashlib import sha256
import re
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from cryptography.exceptions import InvalidSignature
from raw_git_seal import strict_json,canonical,digest,require,SealError
from prototype import ref_ok,sha_ok,path_ok

DOMAIN=b'JustMockAI provenance evidence registry fixture v1\0'
ROLES=('source-reviewer','independent-governance-reviewer')
CONTEXT_FIELDS=('repository','candidateHead','snapshotSha256','inventoryGraphSha256','candidateManifestSha256','rawReceiptSha256')
PIN_FIELDS={'ref','commit','path','blob','paper','id','lang','status','rawBlobSha256','fullRowSha256','localeSha256'}

def h256(x):return isinstance(x,str) and re.fullmatch(r'[0-9a-f]{64}',x) is not None

def timestamp(x):
    require(isinstance(x,str) and re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ',x) is not None,'invalid UTC timestamp')
    try:return datetime.strptime(x,'%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=timezone.utc)
    except ValueError as e:raise SealError('invalid UTC timestamp') from e

def pin_valid(p):
    return isinstance(p,dict) and set(p)==PIN_FIELDS and ref_ok(p['ref']) and sha_ok(p['commit']) and path_ok(p['path']) and sha_ok(p['blob']) and isinstance(p['paper'],str) and bool(p['paper']) and isinstance(p['id'],str) and bool(p['id']) and p['lang'] in ('en','hi') and p['status'] in ('selected-review-only','historical-review-only') and all(h256(p[k]) for k in ('rawBlobSha256','fullRowSha256','localeSha256'))

def signed_bytes(registry,role):
    require(role in ROLES,'unknown signing role');return DOMAIN+role.encode('ascii')+b'\0'+canonical(registry)

def verify_evidence_registry(raw,detached_signatures,*,trusted_external_public_keys,expected_context,expected_exact_pins,expected_paper,now_utc,already_consumed_nonces):
    """Trusted caller inputs are deliberately external: key fingerprints, exact sealed snapshot+pins,
    clock and durable consumed nonce registry. Synthetic tests only. Success authenticates EVIDENCE,
    never an admission receipt, and cannot enable the optional historical clause.
    """
    registry=strict_json(raw);require(isinstance(registry,dict),'not an evidence registry object')
    allowed=set(CONTEXT_FIELDS)|{'schema','purpose','strictPolicy','optionalClauseEnabled','admissionAuthorized','issuedAt','expiresAt','nonce','pins'}
    require(set(registry)==allowed,'unexpected or missing registry field')
    require(registry['schema']=='justmockai-provenance-evidence-v1' and registry['purpose']=='evidence-only' and registry['strictPolicy']=='historical-same-language-only' and registry['optionalClauseEnabled'] is False and registry['admissionAuthorized'] is False,'registry must not change policy or authorize admission')
    require(set(expected_context)==set(CONTEXT_FIELDS) and all(registry[k]==expected_context[k] for k in CONTEXT_FIELDS),'external context mismatch')
    require(isinstance(registry['repository'],str) and registry['repository']=='lazyinvestor1209/aiims-norcet-staff-nurse-resources' and sha_ok(registry['candidateHead']) and all(h256(registry[k]) for k in CONTEXT_FIELDS if k.endswith('Sha256')),'malformed external context')
    require(isinstance(now_utc,datetime) and now_utc.tzinfo is not None and now_utc.utcoffset()==timedelta(0),'trusted UTC clock required')
    issued=timestamp(registry['issuedAt']);expiry=timestamp(registry['expiresAt']);require(issued<=now_utc<expiry and timedelta(0)<expiry-issued<=timedelta(days=7),'registry expired/future/excess lifetime')
    nonce=registry['nonce'];require(h256(nonce) and nonce not in already_consumed_nonces,'invalid/replayed registry nonce')
    pins=registry['pins'];require(isinstance(pins,list) and bool(pins) and isinstance(expected_exact_pins,dict) and bool(expected_exact_pins),'complete external pin inventory required')
    seen={};physical={}
    for pin in pins:
        require(pin_valid(pin) and pin['paper']==expected_paper,'malformed or wrong paper pin');pid=digest(pin);require(pid not in seen and expected_exact_pins.get(pid)==pin,'unregistered or duplicated exact pin');seen[pid]=pin
        loc=tuple(pin[k] for k in ['ref','commit','path','blob','paper','id','lang']);require(loc not in physical,'ambiguous physical pin');physical[loc]=pin
    require(seen==expected_exact_pins,'incomplete exact external pin inventory')
    # Each physical immutable source row has two declared locales; not inferred from path name or copied pin.
    pairs={}
    for pin in pins:
        base=tuple(pin[k] for k in ['ref','commit','path','blob','paper','id','status','rawBlobSha256','fullRowSha256']);pairs.setdefault(base,[]).append(pin['lang'])
    require(all(sorted(v)==['en','hi'] for v in pairs.values()),'incomplete or ambiguous bilingual raw pair')
    require(set(trusted_external_public_keys)==set(ROLES) and all(isinstance(v,bytes) and len(v)==32 for v in trusted_external_public_keys.values()) and len(set(trusted_external_public_keys.values()))==2,'two externally pinned distinct public keys required')
    require(isinstance(detached_signatures,dict) and set(detached_signatures)==set(ROLES),'missing detached role signatures')
    signer_fingerprints={}
    for role in ROLES:
        pub=trusted_external_public_keys[role];sig=detached_signatures[role];require(isinstance(sig,bytes) and len(sig)==64,'malformed detached signature')
        try:Ed25519PublicKey.from_public_bytes(pub).verify(sig,signed_bytes(registry,role))
        except (InvalidSignature,ValueError) as e:raise SealError('detached signature authentication failed') from e
        signer_fingerprints[role]=sha256(pub).hexdigest()
    # No registry or receipt is manufactured from these synthetic tests. A real system must atomically consume nonce separately.
    return {'fixtureStatus':'AUTHENTICATED_EVIDENCE_ONLY','registrySha256':digest(registry),'pins':len(pins),'signerFingerprints':signer_fingerprints,'nonceToAtomicallyConsumeExternally':nonce,'releaseAuthorized':False,'optionalClauseEnabled':False,'historicalExemptionsAuthorized':0}
