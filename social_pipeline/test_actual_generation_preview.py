import datetime as dt,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from social_pipeline import actual_generation_preview as r
class Tests(unittest.TestCase):
 def setUp(self):
    self.env={"GITHUB_REPOSITORY":r.REPO,"GITHUB_REPOSITORY_ID":"1471139370","GITHUB_REF":"refs/heads/main","GITHUB_WORKFLOW_REF":r.FLOW,"GITHUB_RUN_ATTEMPT":"1","GITHUB_ACTOR_ID":r.OWNER,"GITHUB_EVENT_NAME":"issue_comment","GITHUB_RUN_ID":"123","GITHUB_SHA":"f"*40}
    self.event={"action":"created","repository":{"id":1471139370,"full_name":r.REPO,"default_branch":"main","owner":{"id":int(r.OWNER)}},"issue":{"number":886,"locked":True,"state":"open"},"comment":{"id":99,"created_at":"2027-01-02T03:55:00Z","updated_at":"2027-01-02T03:55:00Z","body":r.COMMAND,"author_association":"OWNER","user":{"id":int(r.OWNER)}},"sender":{"id":int(r.OWNER)}}
    self.now=dt.datetime(2027,1,2,4,tzinfo=r.g.UTC)
 def test_empty_proof_stops_before_dependency_or_provider(self):
    with patch.object(r.gate,"ADMISSIONS",{}),patch.object(r.g,"source_preview") as source,patch.object(r,"VoiceClient") as voice,patch.object(r.gate,"_git") as git:
        with self.assertRaisesRegex(r.g.Held,"CURRENT_FREE_PROJECT_PROOFS_REQUIRED"):r.auth("exams",self.env,self.event,self.now)
        source.assert_not_called();voice.assert_not_called();git.assert_not_called()
 def test_owner_retry_and_scope_rejected(self):
    for e,account in [({**self.env,"GITHUB_RUN_ATTEMPT":"2"},"exams"),(self.env,"nursing"),({**self.env,"GITHUB_EVENT_NAME":"schedule"},"exams")]:
        with patch.object(r.gate,"_git") as git:
            with self.assertRaisesRegex(r.g.Held,"REAL_PREVIEW_OWNER_GATE"):r.auth(account,e,self.event,self.now)
            git.assert_not_called()
    self.event["comment"]["updated_at"]="2027-01-02T03:56:00Z"
    with self.assertRaisesRegex(r.g.Held,"REAL_PREVIEW_OWNER_GATE"):r.auth("exams",self.env,self.event,self.now)
 def test_existing_reservation_never_replayed(self):
    admission={"source_identity":"known"}
    with patch.object(r.gate,"authorize",return_value=admission),patch.object(r.gate,"validate_prep"),patch.object(r.gate,"live_owner"),patch.object(r.gate,"ledger_tip",return_value="a"*40),patch.object(r.gate,"_git",return_value="existing") as git:
        with self.assertRaisesRegex(r.gate.Hold,"VOICE_RESERVED_NO_RETRY"):r.gate.reserve("exams",self.env,self.event,{"ledger_commit":"a"*40},"synthetic",self.now)
        self.assertEqual(git.call_count,1)
 def test_normalized_full_key_commitment_and_same_suffix_collision(self):
    original="opaque.value!with-tail";different="other.value!with-tail"
    admission={"project_sha256":"a"*64,"mapping_hint_sha256":r.g.sha_bytes(b"tail")}
    k,d,c=r.bind_key("exams","  "+original+"\n",admission,self.env,self.event)
    self.assertEqual(k,original);self.assertEqual(d,r.g.sha_bytes(original.encode()))
    _,other,other_commit=r.bind_key("exams",different,admission,self.env,self.event)
    self.assertNotEqual(d,other);self.assertNotEqual(c,other_commit)
    now=self.now;m={"transcript":"synthetic"}
    proof=r.g.VoiceProof("exams","a"*64,d,True,1,now.astimezone(r.g.ZoneInfo("America/Los_Angeles")).date().isoformat(),now,"b"*64,"c"*64,r.g.sha_bytes(b"synthetic"),"exams:2027-01-02:0920:test","d"*64)
    self.assertEqual(r.validate_key(proof,original,admission,m,now,{"key_binding_sha256":c},self.env,self.event),original)
    with self.assertRaisesRegex(r.g.Held,"ACCOUNT_FULL_KEY_BINDING_MISMATCH"):
        r.validate_key(proof,different,admission,m,now,{"key_binding_sha256":c},self.env,self.event)
    with self.assertRaisesRegex(r.g.Held,"CONFIRMED_FREE_PROJECT_HINT_MISMATCH"):r.bind_key("exams","different-ending",admission,self.env,self.event)
    with self.assertRaisesRegex(r.g.Held,"VOICE_KEY_UNAVAILABLE"):r.normalize_key("a\nb")
 def test_semantics_ignore_only_incidental_source_bytes(self):
    s={"source":{"facts":["same truth"],"raw_html_sha256":"a","observed_at":"now","normalized_rows_sha256":"b","current_source_evidence":{"u":{"page_sha256":"old","reviewed_anchor_sha256":"same"}}},"source_attempts":[{"result":"source_unavailable","reason":"timeout"}]}
    import copy
    t=copy.deepcopy(s);t["source"]["raw_html_sha256"]="changed";t["source"]["current_source_evidence"]["u"]["page_sha256"]="new";t["source_attempts"][0]["reason"]="403"
    self.assertEqual(r.semantic_evidence(s),r.semantic_evidence(t));self.assertEqual(r.semantic_route(s),r.semantic_route(t))
    t["source"]["current_source_evidence"]["u"]["reviewed_anchor_sha256"]="different"
    self.assertNotEqual(r.semantic_evidence(s),r.semantic_evidence(t))
 def test_partial_measured_caption_render_technical_fixture(self):
    # Synthetic non-public waveform + fake measured status only for renderer
    # wiring. Not real ASR, real speech, source or publication evidence.
    import wave,array,math
    from PIL import Image
    with tempfile.TemporaryDirectory() as td:
        p=Path(td);wav=p/"fixture.wav"
        with wave.open(str(wav),"wb") as w:
            w.setnchannels(1);w.setsampwidth(2);w.setframerate(16000)
            w.writeframes(array.array("h",(int(1600*math.sin(i*.17)) for i in range(16000*10))).tobytes())
        m={"sections":[{"title":"synthetic opening","script":"fixture visual only"},{"title":"synthetic conclusion","script":"fixture ending"}]}
        def frame(i,t):return Image.new("RGB",(180,320),((i+1)*70,30,40+int(t*80)))
        asr={"actual_asr_executed":True,"audio_sha256":r.g.sha_file(wav),"alignment_passed":False,"speech_presence_verified":True,"verified_phrases":[]}
        receipt=r.g._render_aligned(frame,m,asr,p,wav,width=180)
        self.assertTrue(receipt["decoded_full"]);self.assertFalse(receipt["actual_asr_aligned"]);self.assertFalse(receipt["actual_captions_from_measured_phrases"])
        self.assertEqual(receipt["scene_timing_mode"],"approximate_script_weighted_visual_pacing")
        self.assertFalse(receipt["publish_authorized"]);self.assertFalse(receipt["actual_audio_listened"])
        self.assertTrue(receipt["sound_cues"])
        with self.assertRaisesRegex(r.g.Held,"ACTUAL_AUDIO_OR_FACT_HOLD"):
            r.g._render_aligned(frame,m,{**asr,"critical_fact_mismatch":True},p,wav,width=180)
 def test_exact_dated_admissions_executable_pins_no_provider(self):
    a=r.gate.ADMISSIONS
    self.assertEqual(set(a),{"nursing","exams"})
    self.assertNotEqual(a["nursing"]["project_sha256"],a["exams"]["project_sha256"])
    self.assertNotEqual(a["nursing"]["mapping_hint_sha256"],a["exams"]["mapping_hint_sha256"])
    for account,proof in a.items():
        self.assertTrue(proof["free_tier"]);self.assertEqual(proof["remaining"],"unknown")
        self.assertTrue(proof["owner_one_attempt_unknown_quota"])
        self.assertEqual(proof["provider_day"],"2027-01-01")
        self.assertEqual(proof["durable_slot"],f"{account}:2027-01-02:0920:test")
        self.assertEqual(set(proof["executable_sha256"]),r.gate.expected_files(account))
        for path,digest in proof["executable_sha256"].items():self.assertEqual(r.gate.sha_file(r.gate.ROOT/path),digest,path)
if __name__=="__main__":unittest.main()
