import base64,hashlib,unittest
from unittest.mock import patch
from social_project_audit import full_key_binding as f
class Tests(unittest.TestCase):
 def test_no_provider_and_unknown_mapping(self):
    self.assertEqual(f.classify("bad",""),("N_KEY_SHAPE_HELD","E_KEY_MISSING","UNKNOWN"))
    n="OpaqueNewKey"+"a"*24+"ABCD";e="AIza"+"b"*31+"EFGH"
    with patch.object(f,"N_HINT",hashlib.sha256(b"ABCD").hexdigest()),patch.object(f,"E_HINT",hashlib.sha256(b"EFGH").hexdigest()):
        self.assertEqual(f.classify(n,e),("N_OWNER_SCREENSHOT_MATCH","E_REVIEWED_SCREENSHOT_CANDIDATE_MATCH","DISTINCT"))
        self.assertEqual(f.classify(n,n)[2],"SAME")
 def test_encryption_is_randomized_and_no_plaintext(self):
    key="AIza"+"a"*35
    env={"GITHUB_RUN_ID":"123","GITHUB_SHA":"f"*40};ev={"comment":{"id":444}}
    one=f.encrypted_receipt(key,"nursing","N_OWNER_SCREENSHOT_MATCH",ev,env)
    two=f.encrypted_receipt(key,"nursing","N_OWNER_SCREENSHOT_MATCH",ev,env)
    self.assertNotEqual(one,two);self.assertEqual(len(base64.b64decode(one)),384)
    self.assertNotIn(key,one);self.assertNotIn(hashlib.sha256(key.encode()).hexdigest(),one)
if __name__=="__main__":unittest.main()
