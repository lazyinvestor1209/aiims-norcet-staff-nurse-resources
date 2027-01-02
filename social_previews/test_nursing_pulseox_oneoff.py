import datetime as dt
from hashlib import sha256
import unittest
from unittest.mock import patch
from social_previews import nursing_pulseox_oneoff as m

NOW=dt.datetime(2027,1,2,1,35,tzinfo=dt.timezone.utc)
def event():
    user={"id":m.OWNER_ID,"login":m.OWNER}
    return {"action":"created","repository":{"id":int(m.base.REPO_ID),"full_name":m.REPO,"default_branch":"main","owner":{"id":m.OWNER_ID}},
      "issue":{"number":m.ISSUE,"locked":True,"state":"open"},"sender":user,
      "comment":{"id":1234,"body":m.COMMAND,"user":user,"author_association":"OWNER","created_at":"2027-01-02T01:34:00Z","updated_at":"2027-01-02T01:34:00Z"}}
def env():
    return {"GITHUB_EVENT_NAME":"issue_comment","GITHUB_REF":"refs/heads/main","GITHUB_REPOSITORY":m.REPO,
       "GITHUB_REPOSITORY_ID":m.base.REPO_ID,"GITHUB_ACTOR_ID":str(m.OWNER_ID),"GITHUB_RUN_ATTEMPT":"1",
       "GITHUB_WORKFLOW_REF":f"{m.REPO}/.github/workflows/{m.WORKFLOW}@refs/heads/main","GITHUB_RUN_ID":"9876"}

class OneOffTests(unittest.TestCase):
    def test_owner_and_command(self):
        self.assertEqual(m.validate_event(event(),NOW,env()),(1234,"9876","2027-01-02T01:34:00Z"))
        for field,value in [("GITHUB_RUN_ATTEMPT","2"),("GITHUB_ACTOR_ID","0"),("GITHUB_REF","refs/heads/test"),("GITHUB_EVENT_NAME","schedule")]:
            e=env();e[field]=value
            with self.assertRaises(m.GateError):m.validate_event(event(),NOW,e)
        p=event();p["issue"]["locked"]=False
        with self.assertRaises(m.GateError):m.validate_event(p,NOW,env())
        p=event();p["comment"]["body"]="other"
        with self.assertRaises(m.GateError):m.validate_event(p,NOW,env())
    def test_day_boundary_and_expiry(self):
        for t in (dt.datetime(2027,1,2,0,0,tzinfo=dt.timezone.utc),dt.datetime(2027,1,2,7,58,tzinfo=dt.timezone.utc),dt.datetime(2027,1,2,8,1,tzinfo=dt.timezone.utc)):
            with self.assertRaises(m.GateError):m.check_date(t)
        with self.assertRaises(m.GateError):m.validate_event(event(),NOW+dt.timedelta(minutes=31),env())
    def test_free_confirmed_unknown_one_attempt(self):
        fake="x"*25+"TEST"
        digest=sha256(fake[-4:].encode()).hexdigest()
        proof=dict(m.FREE_PROOF,hint_hash=digest)
        with patch.object(m.base,"N_KEY_HINT_PIN",digest):
            self.assertEqual(m.check_proof(fake,proof,True,NOW),proof["project_sha256"])
            for bad in (dict(proof,free=False),dict(proof,owner_one_attempt_approved=False),dict(proof,remaining=5),dict(proof,provider_day="2027-01-02"),dict(proof,project_sha256="a"*64)):
                with self.assertRaises(m.GateError):m.check_proof(fake,bad,True,NOW)
            with self.assertRaises(m.GateError):m.check_proof(fake,proof,False,NOW)
            with self.assertRaises(m.GateError):m.check_proof(fake+"2",proof,True,NOW)
    def test_same_reservation_namespace(self):
        self.assertEqual(m.REF,"refs/heads/preview-voice-reservations/2027-01-02-06/nursing")
    def test_no_reserve_when_occupied(self):
        auth=((1234,"9876","stamp"),"a"*64,"b"*40)
        with patch.object(m,"live_auth",return_value=auth),patch.object(m.base,"git",return_value="already") as git:
            with self.assertRaises(m.GateError):m.reserve(1,auth)
            git.assert_called_once_with("ls-remote","--heads","origin",m.REF)
    def test_source_exact_manifest(self):
        manifest=m.base.exact_manifest("nursing")
        self.assertEqual(manifest["source_id"],"nursing-pulse-ox-fda-nih-original-v1")

if __name__=="__main__":unittest.main()
