import unittest,json
from datetime import datetime,timezone
from dataclasses import replace
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding,PublicFormat
from raw_git_seal import digest,SealError
from registry_auth_fixture import verify_evidence_registry,signed_bytes,ROLES
class RegistryFixtures(unittest.TestCase):
    def setUp(self):
        self.keys={r:Ed25519PrivateKey.generate() for r in ROLES};self.pub={r:k.public_key().public_bytes(Encoding.Raw,PublicFormat.Raw) for r,k in self.keys.items()}
        self.context={'repository':'lazyinvestor1209/aiims-norcet-staff-nurse-resources','candidateHead':'a'*40,'snapshotSha256':'1'*64,'inventoryGraphSha256':'2'*64,'candidateManifestSha256':'3'*64,'rawReceiptSha256':'4'*64}
        p={'ref':'refs/heads/fixture','commit':'a'*40,'path':'fixture/rows.json','blob':'b'*40,'paper':'fixture-paper','id':'q01','lang':'en','status':'selected-review-only','rawBlobSha256':'5'*64,'fullRowSha256':'6'*64,'localeSha256':'7'*64}
        self.pins=[p,{**p,'lang':'hi','localeSha256':'8'*64}];self.pin_map={digest(x):x for x in self.pins}
        self.reg={**self.context,'schema':'justmockai-provenance-evidence-v1','purpose':'evidence-only','strictPolicy':'historical-same-language-only','optionalClauseEnabled':False,'admissionAuthorized':False,'issuedAt':'2027-01-01T00:00:00Z','expiresAt':'2027-01-02T00:00:00Z','nonce':'9'*64,'pins':self.pins};self.now=datetime(2027,1,1,12,tzinfo=timezone.utc)
    def signatures(self,reg):return {r:self.keys[r].sign(signed_bytes(reg,r)) for r in ROLES}
    def call(self,reg=None,sigs=None,pub=None,context=None,pins=None,now=None,consumed=None,raw=None):
        r=self.reg if reg is None else reg
        return verify_evidence_registry(json.dumps(r).encode() if raw is None else raw,self.signatures(r) if sigs is None else sigs,trusted_external_public_keys=self.pub if pub is None else pub,expected_context=self.context if context is None else context,expected_exact_pins=self.pin_map if pins is None else pins,expected_paper='fixture-paper',now_utc=self.now if now is None else now,already_consumed_nonces=set() if consumed is None else consumed)
    def test_two_fixture_roles_auth_evidence_not_admission(self):
        d=self.call();self.assertEqual(d['fixtureStatus'],'AUTHENTICATED_EVIDENCE_ONLY');self.assertFalse(d['releaseAuthorized']);self.assertFalse(d['optionalClauseEnabled']);self.assertEqual(d['historicalExemptionsAuthorized'],0)
    def test_owner_keys_missing_or_same_key_rejected(self):
        for pub in [{},{ROLES[0]:self.pub[ROLES[0]]},{r:self.pub[ROLES[0]] for r in ROLES}]:
            with self.assertRaises(SealError):self.call(pub=pub)
    def test_untrusted_replacement_key_rejected(self):
        k=Ed25519PrivateKey.generate();p={**self.pub,ROLES[0]:k.public_key().public_bytes(Encoding.Raw,PublicFormat.Raw)}
        with self.assertRaises(SealError):self.call(pub=p)
    def test_signature_tamper_and_role_swap(self):
        s=self.signatures(self.reg)
        for bad in [{**s,ROLES[0]:b'x'*64},{ROLES[0]:s[ROLES[1]],ROLES[1]:s[ROLES[0]]},{ROLES[0]:s[ROLES[0]]}]:
            with self.assertRaises(SealError):self.call(sigs=bad)
    def test_snapshot_context_change_even_resigned_rejected(self):
        for k in ['snapshotSha256','inventoryGraphSha256','candidateManifestSha256','rawReceiptSha256']:
            with self.assertRaises(SealError):self.call(reg={**self.reg,k:'f'*64})
    def test_candidate_head_change_rejected(self):
        with self.assertRaises(SealError):self.call(reg={**self.reg,'candidateHead':'c'*40})
    def test_optional_or_admission_policy_cannot_be_signed_in(self):
        for field in ['optionalClauseEnabled','admissionAuthorized']:
            with self.assertRaises(SealError):self.call(reg={**self.reg,field:True})
    def test_extra_missing_changed_pin_rejected(self):
        for pins in [[self.pins[0]],self.pins+[self.pins[0]],[{**self.pins[0],'path':'unknown/alias.json'},self.pins[1]],[{**self.pins[0],'status':'historical-review-only'},self.pins[1]]]:
            with self.assertRaises(SealError):self.call(reg={**self.reg,'pins':pins})
    def test_raw_full_locale_pair_required_even_if_external_inventory_incomplete(self):
        p=self.pins[0]
        with self.assertRaisesRegex(SealError,'bilingual'):self.call(reg={**self.reg,'pins':[p]},pins={digest(p):p})
    def test_distinct_paper_rejected_even_if_external_fixture_pin_present(self):
        ps=[{**p,'paper':'wrong-paper'} for p in self.pins]
        with self.assertRaises(SealError):self.call(reg={**self.reg,'pins':ps},pins={digest(p):p for p in ps})
    def test_duplicate_json_field_rejected(self):
        with self.assertRaises(SealError):self.call(raw=b'{"schema":"x","schema":"y"}')
    def test_expired_future_excess_duration_and_replayed_nonce(self):
        with self.assertRaises(SealError):self.call(now=datetime(2027,1,2,tzinfo=timezone.utc))
        with self.assertRaises(SealError):self.call(reg={**self.reg,'issuedAt':'2027-01-01T23:00:00Z'})
        with self.assertRaises(SealError):self.call(reg={**self.reg,'expiresAt':'2027-02-01T00:00:00Z'})
        with self.assertRaises(SealError):self.call(consumed={self.reg['nonce']})
    def test_missing_external_expected_inventory_blocked(self):
        with self.assertRaises(SealError):self.call(pins={})
if __name__=='__main__':unittest.main()
