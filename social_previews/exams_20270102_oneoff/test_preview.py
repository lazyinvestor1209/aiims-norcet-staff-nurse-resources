import datetime as dt
import unittest
from unittest.mock import patch
from social_previews.exams_20270102_oneoff import preview as p

class ExactOneoffExamTests(unittest.TestCase):
    def fixture(self):
        now=dt.datetime.combine(p.DAY,dt.time(7,5),tzinfo=p.TZ)
        env={"GITHUB_REPOSITORY":p.REPO,"GITHUB_REPOSITORY_ID":p.REPO_ID,"GITHUB_REF":"refs/heads/main",
             "GITHUB_WORKFLOW_REF":p.WORKFLOW,"GITHUB_RUN_ATTEMPT":"1","GITHUB_ACTOR_ID":p.OWNER_ID,
             "GITHUB_RUN_ID":"123","GITHUB_EVENT_NAME":"issue_comment"}
        stamp=now.astimezone(dt.timezone.utc).isoformat().replace("+00:00","Z")
        payload={"action":"created","sender":{"id":int(p.OWNER_ID)},"repository":{"id":int(p.REPO_ID),"full_name":p.REPO},
                 "issue":{"number":p.ISSUE,"id":p.ISSUE_ID,"state":"open","locked":True,"user":{"id":int(p.OWNER_ID)}},
                 "comment":{"id":321,"body":p.COMMAND,"user":{"id":int(p.OWNER_ID)},"author_association":"OWNER","created_at":stamp,"updated_at":stamp}}
        return now,env,payload
    def test_exact_original_source_new_concept(self):
        m=p.exact_concept()
        self.assertTrue(m["transcript"].startswith("नर्मदा पश्चिम की ओर क्यों बहती है?"))
        self.assertEqual(m["transcript_sha256"],p.TRANSCRIPT_SHA)
        old_hash=p.morning.TRANSCRIPT["exams"];old_words=p.morning.WORDS["exams"]
        with p.concept_timing():
            self.assertEqual(p.morning.TRANSCRIPT["exams"],p.TRANSCRIPT_SHA)
            self.assertEqual(p.morning.WORDS["exams"],p.WORDS)
        self.assertEqual(p.morning.TRANSCRIPT["exams"],old_hash);self.assertEqual(p.morning.WORDS["exams"],old_words)
    def test_owner_issue_exact_and_fresh(self):
        now,env,event=self.fixture()
        self.assertEqual(p.authorize(now,env,event),("123",321))
        for name,value in (("GITHUB_RUN_ATTEMPT","2"),("GITHUB_EVENT_NAME","schedule"),("GITHUB_ACTOR_ID","1"),("GITHUB_REF","refs/heads/topic")):
            with self.assertRaises(p.Held):p.authorize(now,{**env,name:value},event)
        for key,value in (("body","reel"),("updated_at","2027-01-02T01:36:00Z"),("author_association","MEMBER")):
            edited={**event,"comment":{**event["comment"],key:value}}
            with self.assertRaises(p.Held):p.authorize(now,env,edited)
        with self.assertRaises(p.Held):p.authorize(now+dt.timedelta(minutes=46),env,event)
        with self.assertRaises(p.Held):p.authorize(now,env,{**event,"issue":{**event["issue"],"locked":False}})
    def test_one_attempt_owner_evidence_no_claim_of_remaining(self):
        now,_,_=self.fixture()
        self.assertIs(p.OWNER_ONE_ATTEMPT_APPROVAL["remaining_verified"],False)
        self.assertTrue(p.proof(now))
        with patch.object(p,"OWNER_ONE_ATTEMPT_APPROVAL",None):
            with self.assertRaisesRegex(p.Held,"FREE_OWNER_APPROVAL_HELD"):p.proof(now)
        bad={**p.OWNER_ONE_ATTEMPT_APPROVAL,"remaining_verified":True}
        with self.assertRaises(p.Held):p.proof(now,bad)
        with self.assertRaises(p.Held):p.proof(dt.datetime.combine(p.DAY,dt.time(13,29),tzinfo=p.TZ))
        with self.assertRaises(p.Held):p.proof(dt.datetime.combine(p.DAY,dt.time(13,31),tzinfo=p.TZ))
    def test_existing_reservation_never_replayed(self):
        self.assertEqual(p.RESERVATION,"refs/heads/preview-voice-reservations/2027-01-02-06/exams")
        with patch.object(p.morning,"git",return_value="existing ref"):
            with self.assertRaisesRegex(p.Held,"ALREADY_RESERVED"):p.reservation_empty()
        with patch.object(p,"live_auth",return_value=("123",321,"head","proof")), patch.object(p.morning,"git",return_value="existing ref"):
            with self.assertRaises(p.Held):p.reserve(2,("123",321,"head","proof"))
    def test_actual_voice_interface_no_provider(self):
        from social_voice.narration import SpeechPhase,VoiceClient,MODEL,VOICE
        self.assertEqual((MODEL,VOICE),(p.MODEL,p.VOICE))
        m=p.exact_concept()
        phase=SpeechPhase(m["transcript"],(None,)*5,"hi",weights=p.WORDS)
        def rejected(n):self.fail("Provider reservation was unexpectedly invoked")
        class RejectOpener:
            def open(self,*args,**kwargs):raise AssertionError("No provider allowed")
        client=VoiceClient("synthetic-not-a-real-key",free_tier_confirmed=True,call_limit=1,reserve_calls=rejected,opener=RejectOpener())
        self.assertEqual(client.attempted,0);self.assertEqual(phase.transcript,m["transcript"])
if __name__=="__main__":unittest.main()
